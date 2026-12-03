# CIRVALT ONE

Página autônoma do produto CIRVALT ONE (P01), separada dos módulos CORE, PASS, NETWORK e IMPACT.

## Hospedagem temporária pelo script

Requer `python3` e `cloudflared` no computador. Execute:

```sh
./site-one.sh
```

O Cloudflare Quick Tunnel gera uma URL HTTPS aleatória e temporária. Ela só funciona enquanto o terminal, o computador e a conexão estiverem ativos; ao parar o script, o endereço deixa de funcionar. É para demonstração, não hospedagem permanente. O script não usa nem grava credenciais.

## Prévia pelo repositório

O `index.html` pode ser visualizado como HTML público por serviço de preview de terceiros. O conteúdo do repositório é público. Nenhum dado de usuário ou segredo está incluído.

## Limites

Protótipo escolar. O site não coleta dados e não controla hardware. Classificação, sensores, balança e validação física ainda não estão integrados.
