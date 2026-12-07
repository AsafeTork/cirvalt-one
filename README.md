# CIRVALT ONE P01

Projeto acadêmico de uma estação para descarte comum e triagem assistida. O produto ONE reúne quatro capacidades coerentes: CORE, PASS, NETWORK e IMPACT.

## Começar

- [`INDEX.md`](INDEX.md): mapa de arquitetura, dependências e IDs de diagnóstico.
- [`CORE/core.md`](CORE/core.md): operação da estação offline, ciclo local e limites do ESP32.
- [`PASS/pass.md`](PASS/pass.md): contas, sessão, associação ao código e ranking.
- [`NETWORK/network.md`](NETWORK/network.md): MQTT, clientes Android, descoberta e API.
- [`IMPACT/impact.md`](IMPACT/impact.md): observação, evidência e relatórios auditáveis.

## Especificação e decisões globais

- [`docs/P01_ESPECIFICACAO.md`](docs/P01_ESPECIFICACAO.md) é a fonte do fluxo de uso, requisitos, ranking, privacidade e limites. Esta refatoração não altera sua intenção nem a geometria.
- [`docs/ARQUITETURA_BACKEND.md`](docs/ARQUITETURA_BACKEND.md) descreve fronteiras entre CORE offline e plataforma PASS.
- O CORE local é dono do estado de operação e da fila offline; a plataforma PASS é dona de contas e ledger; NETWORK transporta dados; IMPACT apresenta medidas com proveniência.
- Estado sem telemetria não significa pronto. Inferência não significa aceitação. Massa não calibrada não gera pontos. Eventos repetidos precisam ser idempotentes.
- Falhas devem apontar domínio, `CIRVALT-ID`, caso de regressão, caminho e linha da asserção. `rg '<ID>'` localiza a unidade que precisa ser investigada.
- Mudança estrutural e mudança de comportamento são revisadas separadamente. Contratos alterados exigem revisão dos consumidores e regressão.
- Especificações, geometria e visualizador 3D são protegidos nesta refatoração. O visualizador permanece sem exibição em interfaces públicas.

## Rodar a plataforma local

No Linux com Python, Docker e o repo corporativo irmão disponível:

```bash
./backend/platform/run-local.sh
```

O comando mantém configuração privada em `backend/platform/.env.local`; não a copie para Git ou mensagens. A API e PostgreSQL local são ambiente de desenvolvimento, não cadastro público. Os caminhos antigos em `backend/core/` e `backend/platform/` são lançadores de compatibilidade; implementação nova está nos quatro domínios.

## Verificação

```bash
python -m py_compile CORE/modules/station/runtime/*.py NETWORK/modules/transports/mqtt/*.py PASS/modules/platform/*.py PASS/modules/platform/k6/*.py
```

A integração contra PostgreSQL exige o banco de fixture K6 preparado; não conecta à estação física. A simulação Wokwi não substitui firmware/hardware real. Para o plano de testes e limites veja as páginas de domínio e a especificação.

## Estado real

O fluxo local de conta/perfil/ranking tem implementação PostgreSQL e o serviço CORE possui armazenamento SQLite/WAL e código temporário. Isso não certifica publicação pública, integração da câmera, inferência validada, comando completo do ESP32 nem ciclo mecânico físico. O projeto permanece acadêmico; não apresentar mock ou simulação como operação comprovada.
