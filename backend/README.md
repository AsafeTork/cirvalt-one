# CIRVALT ONE P01 — backend

Backend iniciado novamente a partir do fluxo consolidado em [`../docs/P01_ESPECIFICACAO.md`](../docs/P01_ESPECIFICACAO.md). A arquitetura e os contratos estão em [`../docs/ARQUITETURA_BACKEND.md`](../docs/ARQUITETURA_BACKEND.md).

## Componentes que serão construídos

- **Plataforma API:** cadastro/autenticação, perfis e ranking com adesão pública explícita, códigos de estação, sessões, Admin e pontuação auditável. Persiste em PostgreSQL quando a hospedagem escolhida existir.
- **CORE local:** coordenador offline no notebook, ligado ao app de câmera e ESP32, com fila persistente e sincronização idempotente. Não é servidor público.
- **Contratos/migrações:** `migrations/0001_platform.sql` inicia o esquema relacional; `core/` contém o esquema local. Eles não são um serviço pronto.

O receptor experimental que estava dentro deste repositório foi retirado do caminho ativo; o código fica ignorado localmente em `archive/`. O repositório separado `CIRVALT_CORE` tem seu próprio serviço local de transporte/revisão e um classificador experimental. A nova plataforma ainda não tem endpoints, integração com esse serviço, instância PostgreSQL, hospedagem ou credenciais. Não inserir dados reais.

## Ordem de implementação

1. Validar o identificador único mínimo, aviso de privacidade, adesão ao ranking e retenção.
2. Implementar repositório de contas e API da plataforma sobre PostgreSQL; definir políticas de senha, verificação, recuperação e limites antes de aceitar contas públicas.
3. Implementar CORE local e fila durável; validar retomada offline e sincronização sem duplicatas.
4. Revisar o app da câmera depois, conforme solicitado; integrar a interface de inferência em desenvolvimento sem supor execução no Android.
5. Integrar Admin, firmware e sensores; confirmar que ACK de coleta só existe após evidência física real.
6. Definir e validar coeficientes de pontos por material e massa. Até haver política aprovada e pesagem calibrada, não creditar pontos operacionais.

O schema usa `login_key` como campo genérico: não define CPF ou outro documento civil. O valor deve ser normalizado e protegido pela camada de aplicação; nunca pode ser retornado no perfil público. A plataforma não expõe foto, apelido ou pontuação sem participação pública explícita e campos autorizados.
