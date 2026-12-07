# CIRVALT ONE · P01

Projeto acadêmico de uma estação de descarte comum e triagem assistida. O ONE integra quatro domínios de código dentro de um produto: CORE, PASS, NETWORK e IMPACT.

## Arquitetura e regras

O mapa detalhado, decisões, dependências e diagnóstico estão em [`CORE/CORE/specifications/INDEX.md`](CORE/CORE/specifications/INDEX.md). Cada domínio tem uma norma canônica: [`CORE/core.md`](CORE/core.md), [`PASS/pass.md`](PASS/pass.md), [`NETWORK/network.md`](NETWORK/network.md) e [`IMPACT/impact.md`](IMPACT/impact.md).

- **CORE** possui o estado local da estação, ciclo físico, firmware e cliente de câmera.
- **PASS** possui contas, consentimento, perfis, códigos, ranking e plataforma.
- **NETWORK** possui transporte, adaptadores e configurações de comunicação.
- **IMPACT** possui interfaces de operação, evidências, apresentação e arquivos de publicação.

Integrações atravessam contratos versionados, com timeout, idempotência, erros explícitos e testes de fronteira. A refatoração preserva comportamento e especificações; mudanças de comportamento devem ser isoladas e documentadas.

## Limites do projeto

A especificação fica em [`CORE/CORE/specifications/P01_ESPECIFICACAO.md`](CORE/CORE/specifications/P01_ESPECIFICACAO.md). O firmware atual e a [simulação Wokwi](https://wokwi.com/projects/482506912506317825) não certificam hardware real. O visualizador é preservado em `CORE/visualizador/` como artefato de engenharia e não é exibido na experiência pública. Evidências de testes sintéticos ficam em `IMPACT/evidence/` e nunca representam participantes ou resultados físicos.

## Execução local

A configuração local privada fica em `PASS/legacy/platform/.env.local`; não a versionar nem copiar para mensagens. O CORE e PostgreSQL local são ambiente de desenvolvimento, não cadastro público. Consulte os guias de cada domínio antes de operar.
