# CIRVALT ONE P01 — CORE

Há dois serviços com responsabilidades distintas:

- **Plataforma de participação**: cadastro, login, perfil, ranking e associação
  da conta autenticada ao código da estação. Implementada para execução local
  com FastAPI e PostgreSQL; não está publicada na internet.
- **CORE da estação**: serviço HTTP no notebook, SQLite/WAL e operação local.
  Coordena os códigos e as sessões; não hospeda a conta nem o ranking.

## Estado funcional

- A página principal oficial explica o P01 e liga à participação em
  `site/participar/`.
- A plataforma cria e autentica contas, guarda perfis e a escolha revogável do
  ranking, mantém sessões com cookie `HttpOnly` e expõe perfis públicos por ID.
- A conta usa e-mail privado como identificador único. O e-mail é cifrado no
  PostgreSQL; a senha usa Argon2id. O ranking só publica perfis que optaram por
  participar.
- Depois de entrar, a pessoa pode enviar o código. A plataforma assina a
  identidade da conta e o CORE verifica a assinatura antes de consumir o código.
- O ranking não inventa pontos. Sem ledger de pesagem validada, permanece vazio.

## Abrir no ambiente local

Na raiz deste repositório:

    ./PASS/modules/platform/run-local.sh

O comando cria uma configuração privada em `PASS/legacy/platform/.env.local`, sobe
PostgreSQL num volume Docker local, aplica as migrações e serve o mesmo site
corporativo em `http://localhost:8765/`. A participação fica em
`http://localhost:8765/participar/`. A aplicação escuta somente em loopback.
Não abra a porta na rede nem use este ambiente para cadastro público.

O Core local é encontrado pelo anúncio Avahi `_cirvalt-core._tcp`. A chave
compartilhada de associação ao código fica em `.env.local` e em
`/etc/cirvalt-core.conf` no notebook; não a copie para Git ou mensagens.

## Limites atuais

- O banco e a API da plataforma existem apenas neste ambiente local; não há
  deploy público, TLS, envio/verificação de e-mail ou recuperação de senha.
- Foto de perfil, Admin web, sincronização de eventos e integração ao ledger
  ainda não estão implementados.
- Antes do piloto público, definir e publicar controlador, bases legais,
  retenção e canal privado para solicitações de titulares. O aviso atual informa
  que a instância é local e não autoriza operação pública.
- O Core continua sem app de câmera, classificador validado e ciclo físico
  integrado. Nenhum ponto é concedido até a pesagem e a política serem validadas.

Consulte [`core/README.md`](core/README.md),
[`../specifications/ARQUITETURA_CORE.md`](../specifications/ARQUITETURA_CORE.md) e
[`../specifications/P01_ESPECIFICACAO.md`](../specifications/P01_ESPECIFICACAO.md).
