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
## Regra de comentários identificados

Todo arquivo-fonte contém um cabeçalho `CIRVALT MODULE` com ID único, domínio e propósito. Cada módulo funcional dentro do arquivo recebe outro comentário identificado no formato `CIRVALT MODULE: CV-... | Responsabilidade: ...`. A explicação registra o que o módulo possui, seus limites e como conversa com outros módulos; comentário genérico ou que apenas narra a linha seguinte não cumpre a regra.

Separe módulos por responsabilidade e mantenha comentários junto do código que descrevem. Use português direto, termos do domínio, frases completas e IDs estáveis pesquisáveis com `rg`. Ao mover lógica, mova seu comentário e ID; ao criar responsabilidade nova, crie ID novo. Não reutilize IDs nem coloque credenciais ou dados pessoais em comentários. Testes de arquitetura verificam presença e unicidade dos IDs.
