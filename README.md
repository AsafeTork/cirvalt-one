# CIRVALT ONE

Microsite e apps de demonstração do produto ONE / P01, separados do restante da CIRVALT.

## Conteúdo

- `index.html`: apresentação institucional, prévia navegável do app mobile e console administrativo.
- `admin/index.html`: protótipo responsivo de aprovações e configurações notebook/MQTT.
- `visualizador/index.html`: visualizador R44 integrado ao sistema de marca CIRVALT.
- `android/`: aplicativo de câmera e variante do console Admin para Android.
- `apks/`: APKs debug compilados no GitHub Codespaces, quando disponíveis.
- `assets/brand/ifpa-campus-braganca-horizontal.svg`: logo vetorial oficial, sem alterações; uso não significa endosso institucional.
- `site-one.sh`: túnel Quick Tunnel temporário para demonstrações locais; não é hospedagem permanente.

## Abrir o site

Prévia pública atual: https://raw.githack.com/AsafeTork/cirvalt-one/main/index.html

## APKs no GitHub Codespaces

Abra este repositório em Codespaces e execute `./android/build-apks.sh`. O script compila `mobileDebug` e `adminDebug`, copia os dois APKs a `apks/` e gera `SHA256SUMS`. Para APKs já compilados, veja o diretório `apks/`.

Os APKs são debug, não têm assinatura de distribuição. A variante Admin não recebe permissão de câmera nem internet; aprovação e formulários só demonstram a interface no aparelho.

## Limites

Projeto de IoT escolar da Turma de Informática 2025, IFPA Campus Bragança. Não é endossado pelo IFPA. A câmera, o modelo ONNX, usuários, autenticação, notebook, broker e ESP32 não estão integrados neste microsite. Não contém dados pessoais ou segredos. O app mobile conserva `unknown` sem um modelo validado; os dados cenográficos da tela Admin não são cadastros reais. Nenhuma UI ativa servo ou concede recompensa.
