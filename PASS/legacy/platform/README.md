# Plataforma local de participação — P01

Serve a apresentação CIRVALT existente, a página de participação e a API na
mesma origem. O PostgreSQL usa o esquema versionado em `PASS/modules/platform/migrations/`.

## Iniciar

    ./PASS/modules/platform/run-local.sh

O primeiro início cria `.env.local` com chaves aleatórias e permissões `0600`;
essa configuração é ignorada pelo Git. Docker mantém a base num volume local.
O site fica em `http://localhost:8765/` e a participação em
`http://localhost:8765/participar/`. A API escuta apenas em `127.0.0.1`.
Para abrir o painel administrativo em um celular na mesma rede, configure
`CIRVALT_APP_HOST=0.0.0.0`, `CIRVALT_ALLOW_LAN_ORIGINS=1` e use o IP local deste
computador com `/admin/`. Esta configuração é apenas para uma rede local
confiável; não encaminhe a porta para a internet.

### Acesso administrativo

Na primeira abertura de `/admin/`, use **Primeiro acesso? Criar administrador
local**. O cadastro inicial só funciona em `localhost`, só é aceito enquanto
não houver outro admin e exige senha de 12 caracteres ou mais. Ele cria uma
conta operacional sem adesão ao ranking. Depois, o link de configuração inicial
some e a entrada usa a conta autorizada. Não abra a porta do servidor para a
internet.

Para conceder a função a uma conta existente em outra instalação, use o
terminal do notebook:

```sh
set -a
. PASS/legacy/platform/.env.local
set +a
python PASS/modules/platform/grant_admin.py <e-mail-da-conta>
```

Sessões usam cookie HttpOnly, expiram em 12 horas e as operações administrativas validam CSRF.
O segredo do CORE permanece apenas no servidor. A página estática pública não
possui API administrativa; o acesso operacional funciona no endereço do
servidor local do P01.

Para ligar outra instalação Core, o segredo `CIRVALT_CORE_CLAIM_KEY_B64` precisa
ser instalado como `CIRVALT_CORE_PLATFORM_CLAIM_KEY` no
`/etc/cirvalt-core.conf` do notebook. A descoberta da estação usa o anúncio
Avahi `_cirvalt-core._tcp` e acompanha a mudança de IP dentro da rede local.

## Rotas

- `POST /v1/accounts`: cria conta e perfil; e-mail único cifrado; senha Argon2id.
- `POST /v1/login`, `POST /v1/logout`, `GET /v1/me`: sessão privada com cookie.
- `POST /v1/admin/login`, `GET /v1/admin/session`, `POST /v1/admin/logout`:
  sessão administrativa restrita à função `admin`.
- `PATCH /v1/me`: altera nome público e adesão revogável ao ranking.
- `GET /v1/ranking`, `GET /v1/profiles/{public_id}`: dados públicos permitidos.
- `POST /v1/participation/claim`: autentica a pessoa, assina sua identidade e
  encaminha o código ao Core para consumo atômico.
- `GET /v1/csrf`: inicia/recupera token CSRF para formulários same-origin.

Swagger/OpenAPI ficam desligados. As rotas autenticadas exigem origem permitida,
cookie `HttpOnly` e validação CSRF. A instância é de desenvolvimento local; não
use dados de participantes nem a publique sem TLS, aviso e procedimento de
privacidade completos.
