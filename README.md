# CIRVALT ONE

Microsite e apps de demonstração do produto ONE / P01, separados do restante da CIRVALT.

## Conteúdo

- `index.html`: site público, fluxo visual de cadastro/código ONE, prévias do app/Admin e visualizador.
- `admin/index.html`: protótipo responsivo de aprovações e configurações notebook/MQTT.
- `visualizador/index.html`: visualizador R44 integrado ao sistema de marca CIRVALT.
- `android/`: aplicativo de câmera e variante do console Admin para Android.
- `apks/`: APKs debug compilados, com SHA-256 publicado junto.
- `assets/brand/ifpa-campus-braganca-horizontal.svg`: logo vetorial oficial, sem alterações; uso não significa endosso institucional.
- `site-one.sh`: túnel Quick Tunnel temporário para demonstrações locais; não é hospedagem permanente.

## Site oficial

Publicado no Cloudflare Pages: https://cirvalt-one.pages.dev

O workflow `.github/workflows/deploy-cloudflare-pages.yml` publica automaticamente as alterações do site enviadas para `main` (arquivos `index.html`, `admin/`, `visualizador/` e `assets/`). O deploy envia somente esses arquivos estáticos — não inclui código Android, APKs ou evidências. No GitHub, configure os secrets `CLOUDFLARE_ACCOUNT_ID` e `CLOUDFLARE_API_TOKEN` do projeto `cirvalt-one` (permissão Cloudflare Pages: Edit) para habilitar a publicação.

O cadastro e a validação do código ONE ainda são uma prévia sem backend; não inserir dados reais. O visualizador P01 abre publicamente sem conta.

## APKs

Os APKs de demonstração ficam nos [Releases](https://github.com/AsafeTork/cirvalt-one/releases). O script remoto `./android/build-apks.sh` compila as variantes ONE em Codespaces. O workflow GitHub Actions permanece configurado para automatizar builds quando a conta permitir execuções.

São APKs debug, não assinados para distribuição Play Store. O Admin não recebe permissão de câmera; agora pode assinar tópicos MQTT e testar o endpoint local do CORE. O painel Admin é de monitoramento operacional, sem aprovação manual de usuários; o encaminhamento do notebook à internet ainda exige configurar o endpoint remoto.

## Limites

Projeto de IoT escolar da Turma de Informática 2025, IFPA Campus Bragança. Não é endossado pelo IFPA. O site não processa cadastros nem armazena dados. O app mobile ONE mantém `unknown` sem modelo integrado; a demonstração móvel CIRVALT CORE é distribuída separadamente. Nenhuma UI ativa servo ou concede recompensa.
