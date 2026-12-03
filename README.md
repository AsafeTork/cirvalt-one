# CIRVALT ONE

Página autônoma do produto CIRVALT ONE (P01), separada dos módulos CORE, PASS, NETWORK e IMPACT.

## Abrir o site

Prévia pública: https://raw.githack.com/AsafeTork/cirvalt-one/main/index.html

A página e seus arquivos públicos são servidos pelo CDN de terceiros Raw.GitHack a partir deste repositório. É uma opção gratuita de demonstração; não é um SLA de produção e pode aplicar cache. O código publicado é somente o microsite do ONE.

## Hospedagem temporária pelo script

Requer `python3` e `cloudflared`. Execute `./site-one.sh`. O script pede uma URL temporária Cloudflare Quick Tunnel; ela só funciona enquanto o processo e este computador permanecerem ativos. A tentativa mais recente foi limitada pelo serviço (HTTP 429); o link Raw.GitHack acima continua sendo a prévia pública.

## Limites

Protótipo escolar. O site não coleta dados e não controla hardware. Classificação, sensores, balança e validação física ainda não estão integrados.
