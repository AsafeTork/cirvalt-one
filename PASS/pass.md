# PASS · participante e plataforma

**ID do domínio:** `CV-P01-PASS-4da4e760-813d-4ee2-a172-601973519905`

PASS possui cadastro, autenticação, perfil, escolha pública, associação da conta ao código e ranking. Conta e ranking pertencem à plataforma; a estação pode continuar uma sessão já autorizada offline.

## Organização

- `modules/participants/`: modelo, validação, consentimento e políticas de ranking.
- `modules/platform/`: API FastAPI, acesso PostgreSQL, migrações e comando de operação local.
- `modules/platform/tests/`: integração com banco real e contratos API.
- `PASS/legacy/platform/`: caminho compatível para configuração local e volume de desenvolvimento; wrappers encaminham às ferramentas em PASS.

## Invariantes

Login único não é automaticamente dado público. Opt-in de ranking é desligado por padrão e revogável. Código é consumido atomicamente, pontos surgem apenas de evento físico confirmado e ledger é idempotente. Senhas usam Argon2id e sessões podem ser revogadas. Incerteza de identidade, política ou pesagem não vira aprovação automática.
## Regra de comentários identificados

Todo arquivo-fonte contém um cabeçalho `CIRVALT MODULE` com ID único, domínio e propósito. Cada módulo funcional dentro do arquivo recebe outro comentário identificado no formato `CIRVALT MODULE: CV-... | Responsabilidade: ...`. A explicação registra o que o módulo possui, seus limites e como conversa com outros módulos; comentário genérico ou que apenas narra a linha seguinte não cumpre a regra.

Separe módulos por responsabilidade e mantenha comentários junto do código que descrevem. Use português direto, termos do domínio, frases completas e IDs estáveis pesquisáveis com `rg`. Ao mover lógica, mova seu comentário e ID; ao criar responsabilidade nova, crie ID novo. Não reutilize IDs nem coloque credenciais ou dados pessoais em comentários. Testes de arquitetura verificam presença e unicidade dos IDs.
