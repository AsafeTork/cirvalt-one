# Backend P01 — arquitetura-alvo

## Separação obrigatória

P01 tem dois planos de software:

1. **Plataforma**: API acessível pelo site de participação e Admin. Mantém contas, autenticação, perfis públicos autorizados, ranking, códigos de acesso e cópia consolidada dos eventos.
2. **CORE de estação**: serviço de borda no notebook, ligado ao app de câmera e ao ESP32. Guarda a sessão e os eventos localmente, coordena a avaliação e continua o ciclo autorizado sem internet. Não hospeda o site nem fica exposto diretamente à internet.

O contrato de dados deve ser comum aos dois. A estação atribui IDs globais idempotentes; a sincronização posterior faz upsert por ID, preserva sequência e horário de origem e não concede pontos novamente. Uma queda de internet não autoriza uma sessão nova sem credencial local válida, não interrompe um ciclo mecânico inseguro e não perde eventos já gravados.

```text
Site de participação ──HTTPS── Plataforma API ──PostgreSQL
                                      │ fila autenticada de eventos
Admin ────────────────────────────────┤
                                      ▼
App de câmera ──rede local── CORE no notebook ──rede local/MQTT── ESP32
                                      │
                                SQLite/WAL local
                                      │ sensores + atuadores autorizados
                                      ▼
                               Estação ONE P01
```

## Ordem de uma sessão

1. Plataforma autentica conta; a pessoa fornece o código de uso único exibido pela estação. A estação valida/consome o código e reserva a sessão de forma atômica.
2. CORE recebe imagens do app, associa-as à sessão e chama uma interface versionada de classificador. Resultado: classe, confiança, versão, estado de inferência e referência às evidências. Existe trabalho experimental no repositório separado `CIRVALT_CORE`; a nova API/plataforma P01 ainda não o integra nem o promove a decisão operacional.
3. Política do CORE combina avaliação e estado local da máquina. Se aceitar, envia ao controlador uma intenção com ID único; o controlador verifica intertravamentos e executa a rota separada. Se rejeitar, abre o acesso para retirada e envia estado/notificação ao app quando o canal estiver disponível.
4. Na rejeição, o sensor confirma a remoção antes de desbloquear a próxima operação. Na aceitação, sensores e pesagem válida confirmam a passagem. CORE grava o evento antes de sincronizar.
5. A plataforma calcula pontos com a política versionada e credita uma única vez por `event_id`. Ranking público só consulta perfis com participação pública habilitada.

O descarte comum é uma entrada mecânica independente para a lixeira sob a estação; não compartilha o caminho de coleta reciclável nem pontuação.

## Entidades mínimas

- `users`: ID interno aleatório; identificador de login único e protegido; hash de senha; status; datas. O identificador real não aparece em APIs públicas.
- `profiles`: apelido público, avatar opcional, `ranking_opt_in`, campos publicados e timestamp da escolha. Publicação desligada por padrão.
- `consent_records` / `privacy_requests`: versão do aviso, escolhas e solicitações com trilha de atendimento.
- `stations`: ID, versão de firmware/configuração, capabilities e estado reportado.
- `access_codes`: hash do código, estação, expiração, estado e uso. O valor claro existe somente durante exibição/validação; nunca vai a logs.
- `sessions`: usuário, estação, código consumido, estado e horários.
- `evaluations`: classe sugerida, confiança, versão/estado do modelo, revisão humana e decisão da política.
- `physical_events`: `event_id` único, sensores, rota, massa ou motivo de massa inválida, confirmação, horários de origem/recepção e versão de política.
- `score_policies` / `score_ledger`: coeficientes por material, unidade, validade, versão; lançamentos imutáveis e deduplicados por evento.
- `sync_outbox` local e `sync_inbox` da plataforma: IDs idempotentes, sequência por estação e estado de sincronização.

Fotos de perfil e amostras de materiais são objetos diferentes, com permissões e retenções distintas. Evitar guardar imagem de item se metadados forem suficientes para a finalidade de análise.

## API conceitual

- `POST /v1/accounts` e `/v1/sessions`: criar conta/autenticar; identificador exclusivo, rate limit, validação, hash de senha moderno e sessões revogáveis.
- `GET/PATCH /v1/me`: dados privados e preferências; `PATCH` permite nome público, foto opcional e adesão/saída do ranking.
- `GET /v1/ranking`: apenas perfis públicos e campos permitidos.
- `GET /v1/profiles/{public_id}`: somente perfil deliberadamente público; nunca buscar por e-mail/login privado.
- `POST /v1/stations/{id}/codes/claim`: validar e consumir código uma vez, reserva atômica.
- API autenticada de estação: criar/atualizar sessão, enviar resultados de avaliação e eventos físicos; controle de acesso distinto por papel e dispositivo.
- Admin API: pessoas, privacidade, registros, ranking, política de pontuação, eventos de estação e status de integrações, com autorização por função e auditoria.
- `POST /v1/stations/{id}/sync`: lote idempotente de eventos locais e resposta dos IDs aceitos/rejeitados para conciliação.

Os caminhos são um contrato a implementar, não endpoints já disponíveis.

## Persistência e execução offline

- Plataforma: PostgreSQL quando a infraestrutura de hospedagem for escolhida. Migrações são versionadas; não colocar credenciais de banco no site nem no app.
- CORE: armazenamento local transacional (SQLite/WAL é adequado para o notebook inicialmente), fila de saída durável e retenção limitada. Backup criptografado e política de acesso físico precisam ser definidos.
- Ao perder internet: concluir somente sessão já reservada e autorizada; exigir sinal de segurança local; salvar avaliação, eventos, massa e confirmação na fila. Não permitir novo usuário/código se não há uma credencial offline válida e não conceder ranking/pontos na estação local.
- Ao voltar: sincronizar por `event_id`, conciliar estados e calcular pontuação no serviço autoritativo. Conflitos vão para Admin; nunca fabricar uma confirmação física ausente.

## Segurança e privacidade

HTTPS entre plataforma e clientes; rede local autenticada entre app/CORE/ESP32; tokens curtos e revogáveis, papéis separados, rotação de credenciais, rate limit, validação de payload, limites de arquivo, trilha de auditoria sem segredos, criptografia de backups e plano de incidentes. Não expor porta do notebook à internet nem usar o broker MQTT público para dados reais.

O identificador único será escolhido com minimização de dados: e-mail pode ser usado como login se necessário, mas não é público. Não exigir CPF/documento civil sem necessidade demonstrada. Foto de perfil, participação pública no ranking e armazenamento de imagens de item são opções separadas. Definir base legal, aviso de privacidade, retenção, atendimento de direitos e regras para menores antes do piloto. Isto é requisito de engenharia, não parecer jurídico.

## Limites da implementação presente

O receptor experimental que estava dentro deste repositório foi retirado do caminho ativo; o código fica ignorado localmente em `backend/archive/`. O repositório separado `CIRVALT_CORE` mantém seu serviço local de transporte/revisão e o classificador experimental. A nova plataforma ainda não tem endpoints, integração com esse serviço, instância PostgreSQL, hospedagem ou credenciais. O notebook P01 correto ainda não foi identificado nem conectado; não usar o terminal local de desenvolvimento como se fosse esse notebook.
