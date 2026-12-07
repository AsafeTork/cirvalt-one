# CORE P01 — arquitetura-alvo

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

## API da plataforma local (implementada)

- `POST /v1/accounts` e `POST /v1/login`: criar conta/autenticar; e-mail exclusivo, rate limit, validação, Argon2id e sessões revogáveis.
- `GET/PATCH /v1/me`: dados privados e preferências; `PATCH` permite nome público e adesão/saída do ranking. Upload de foto ainda não está disponível.
- `GET /v1/ranking`: apenas perfis públicos e campos permitidos.
- `GET /v1/profiles/{public_id}`: somente perfil deliberadamente público; nunca buscar por e-mail/login privado.
- `POST /v1/participation/claim`: associa a conta autenticada ao código; a plataforma encaminha uma declaração HMAC ao CORE, que valida e consome o código uma vez.
- API autenticada de estação: criar/atualizar sessão, enviar resultados de avaliação e eventos físicos; controle de acesso distinto por papel e dispositivo.
- Admin API: pessoas, privacidade, registros, ranking, política de pontuação, eventos de estação e status de integrações, com autorização por função e auditoria.
- `POST /v1/stations/{id}/sync`: lote idempotente de eventos locais e resposta dos IDs aceitos/rejeitados para conciliação.

Esta implementação é local e de desenvolvimento. A API não está publicada; a
Admin API e sincronização de eventos continuam sendo contratos futuros.

## Persistência e execução offline

- Plataforma: PostgreSQL local em Docker, iniciado por `PASS/modules/platform/run-local.sh`; migrações são versionadas. Não colocar credenciais de banco no site nem no app. Não há serviço público/deploy configurado.
- CORE: serviço HTTP local instalado no notebook, com SQLite/WAL persistente em /var/lib/cirvalt-core, fila local de eventos e credenciais separadas. Backup criptografado e política de acesso físico ainda precisam ser definidos.
- O serviço escuta em todas as interfaces, sem depender de IP fixo. Avahi anuncia DNS-SD _cirvalt-core._tcp; cirvalt-p01.local é o nome mDNS pretendido. A descoberta depende de a rede local permitir multicast/mDNS.
- Sem internet, o serviço e a gravação local continuam ativos. Códigos de contingência podem ser provisionados localmente por operador autorizado e são de uso único. Não há criação de contas nem ranking sem a plataforma.
- Sem interface de rede ativa, o CORE continua acessível em 127.0.0.1 no notebook, mas outros dispositivos não se conectam. Câmera e ESP32 precisam de algum enlace local (Wi-Fi, cabo ou outro transporte); nenhuma conexão física sem rede foi configurada.
- A sincronização de eventos com a futura plataforma ainda não existe. Eventos permanecem na fila local e nenhum ponto é creditado pelo CORE.
- Ao voltar: sincronizar por event_id, conciliar estados e calcular pontuação no serviço autoritativo. Conflitos vão para Admin; nunca fabricar uma confirmação física ausente.

## Segurança e privacidade

HTTPS entre plataforma e clientes; rede local autenticada entre app/CORE/ESP32; tokens curtos e revogáveis, papéis separados, rotação de credenciais, rate limit, validação de payload, limites de arquivo, trilha de auditoria sem segredos, criptografia de backups e plano de incidentes. Não expor porta do notebook à internet nem usar o broker MQTT público para dados reais.

O CORE atualmente instalado usa HTTP com bearer tokens na rede local e ainda não tem TLS. Restrinja o uso a uma rede confiável, não encaminhe a porta 8088 no roteador e não envie dados de participantes até integrar TLS e os clientes previstos. DNS-SD com mDNS pode ser bloqueado por redes convidadas ou isolamento de clientes.

O identificador único será escolhido com minimização de dados: e-mail pode ser usado como login se necessário, mas não é público. Não exigir CPF/documento civil sem necessidade demonstrada. Foto de perfil, participação pública no ranking e armazenamento de imagens de item são opções separadas. Definir base legal, aviso de privacidade, retenção, atendimento de direitos e regras para menores antes do piloto. Isto é requisito de engenharia, não parecer jurídico.

## Limites da implementação presente

O CORE local já tem um painel HTTP em `/` que gera e exibe o código da estação,
e uma interface em `/participar` para a pessoa digitar esse código; ambas mostram
o ranking ao lado em telas largas. Também há endpoints para health, códigos,
sessões, avaliações reportadas, estado da estação e eventos idempotentes. O
ranking responde vazio enquanto não existir fonte de pontuação validada. O código fica em
CORE/modules/station/runtime/; instalação SliTaz em install-slitaz.sh. Ele registra dados e
estados informados, mas não comanda atuadores nem valida os sensores físicos.

A plataforma local de contas, login, perfil, adesão ao ranking, consulta pública,
associação autenticada de código e PostgreSQL está implementada em
`PASS/modules/platform/`. O e-mail fica cifrado no banco e a senha usa Argon2id. O
servidor local escuta apenas em `127.0.0.1`; portanto a página oficial hospedada
em GitHub Pages não consegue usar esta API. O ambiente não está pronto para
cadastro público: faltam verificação/recuperação de e-mail, política operacional
de retenção e direitos, serviço de hospedagem e revisão do fluxo de menores.
Não foi criada nenhuma conta real durante a implementação.

O ranking consulta apenas perfis com adesão explícita e continua vazio sem um
ledger confiável de pesagens validadas. Foto, Admin API, sincronização de eventos,
app da câmera, firmware ESP32 e classificador experimental do repositório
separado CIRVALT_CORE ainda não estão integrados. O CORE não comanda atuadores
nem certifica sensores. O conjunto funciona localmente para demonstrar o fluxo
de conta e associação do código, não como operação pública completa.
