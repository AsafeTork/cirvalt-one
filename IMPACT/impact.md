# IMPACT · observação, relatórios e evidência

**ID do domínio:** `CV-P01-IMPACT-5c2ed32d-a682-46bd-8066-bc6f43a61567`

IMPACT ajuda equipe/admin a entender estado, qualidade de dados e resultado confirmado. Não comanda máquinas diretamente, não autoriza pessoas e não cria pontos. Ponto de ranking é propriedade PASS.

## Organização

- `modules/operations/`: projeções administrativas e leitura agregada de estado.
- `modules/evidence/`: origem, versão, timestamp e revisão de inferências/eventos. Os relatórios K6 históricos, com dados sintéticos, ficam em `modules/evidence/load-test/`; não são benchmark atual nem capacidade de produção.
- `modules/reports/`: relatórios derivados com limites e metodologia explícitos.
- `tests/`: apresentação e agregação conferidas com dados sintéticos separados dos reais.

## Regras

Toda medida declara origem, unidade, momento, versão e condição de validade. Dado ausente permanece ausente. Correlação não é causalidade. Demonstrações são marcadas como sintéticas. A UI administrativa distingue status observado de configuração, e nunca substitui confirmação física.
