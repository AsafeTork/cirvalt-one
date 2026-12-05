# CIRVALT ONE P01

Projeto acadêmico de uma estação física para descarte comum e triagem de materiais recicláveis. O app Android de câmera, o CORE local, o firmware ESP32 e o modelo 3D são componentes do mesmo produto; não são quatro serviços independentes.

## Fonte de verdade

- [`docs/P01_ESPECIFICACAO.md`](docs/P01_ESPECIFICACAO.md): produto, fluxo de uso, ranking, privacidade e limites.
- [`docs/ARQUITETURA_BACKEND.md`](docs/ARQUITETURA_BACKEND.md): responsabilidades e contratos do backend, plataforma e CORE offline.
- [`docs/NOTEBOOK_SSH.md`](docs/NOTEBOOK_SSH.md): preparação para acesso remoto autorizado ao notebook do projeto.
- [`docs/ESP32_SIMULACAO_WOKWI.md`](docs/ESP32_SIMULACAO_WOKWI.md): leitura da representação isolada do ESP32 no Wokwi.
- Modelo 3D de referência: `site/CIRVALT_P01_Visualizador_R47.html` no repositório corporativo irmão `AsafeTork/cirvalt`.

## Componentes

- `android/`: app da câmera e app Admin para gerenciamento e acompanhamento.
- `backend/`: novo contrato e esquema inicial da plataforma; ainda não é uma API executável.
- `CIRVALT_CORE` (repositório separado): CORE/classificador experimental, com transporte local e revisão; esse trabalho foi preservado.
- `firmware/esp32/`: base de conectividade e telemetria; ainda não executa o ciclo mecânico completo.
- O modelo 3D de referência é mantido no repositório corporativo; as páginas web que o publicavam foram retiradas do P01.

As antigas páginas estáticas de demonstração, o painel web de LEDs e o site de apresentação foram retirados do conjunto publicável. O app de câmera permanece para avaliação e integração posterior.

## Estado real

O app da câmera ainda precisa ser revisto antes de integrar a nova API. O classificador está em desenvolvimento experimental no repositório separado `CIRVALT_CORE`; não se afirma que rode no telefone nem que esteja pronto para decidir depósitos. API/plataforma, CORE, Admin, firmware e estação física ainda precisam ser integrados segundo os contratos documentados. O modelo 3D é a referência testada do que se pretende alcançar; não é certificação de fabricação nem substitui ensaios físicos.

O endereço antigo `https://cirvalt-one.pages.dev` e a página corporativa `https://asafetork.github.io/cirvalt-site/p01/` foram identificados para retirada. A conta Cloudflare do proprietário está bloqueada por cobrança e o Pages corporativo é publicado por um repositório espelho; a retirada precisa ser confirmada após publicar as alterações nesses destinos. Não há cadastro, ranking ou coleta reais disponíveis hoje.

## Execução local

O novo CORE deverá rodar no notebook, persistir dados localmente e continuar o ciclo da estação sem internet. A API pública de contas e ranking é uma responsabilidade separada e não deve transformar o notebook em hospedagem pública. Consulte [`docs/ARQUITETURA_BACKEND.md`](docs/ARQUITETURA_BACKEND.md) antes de implementar uma conexão ou publicar serviço.

## Segurança e privacidade

Não use dados pessoais reais, credenciais, tokens ou imagens de participantes em demonstrações. A foto de perfil é opcional. Nenhum dado pessoal será público por padrão: perfil e foto no ranking dependem de escolha explícita, com campos públicos limitados ao necessário. O projeto precisa definir finalidade, base legal, retenção, canal de direitos e medidas de segurança antes de operar com participantes. Este documento descreve requisitos do produto; não é parecer jurídico nem declaração de conformidade à LGPD.
