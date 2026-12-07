# CIRVALT ONE P01 · índice

Projeto acadêmico de uma estação de descarte comum e triagem assistida. O produto ONE reúne CORE, PASS, NETWORK e IMPACT; esses domínios não são serviços independentes por padrão.

## Navegação

| Domínio | Responsabilidade | Norma | Código |
|---|---|---|---|
| CORE | Coordenação local offline, ciclo da estação e firmware/sensores | [`CORE/core.md`](CORE/core.md) | `CORE/modules/station/`, `CORE/modules/camera/` |
| PASS | Contas, sessões, perfis públicos, associação de código e ranking | [`PASS/pass.md`](PASS/pass.md) | `PASS/modules/participants/`, `PASS/modules/platform/` |
| NETWORK | MQTT, HTTP, descoberta, clientes e sincronização | [`NETWORK/network.md`](NETWORK/network.md) | `NETWORK/modules/transports/`, `NETWORK/adapters/` |
| IMPACT | Admin de observação, relatórios, evidências e indicadores auditáveis | [`IMPACT/impact.md`](IMPACT/impact.md) | `IMPACT/modules/operations/`, `IMPACT/modules/evidence/load-test/` |

## Caminho principal

```mermaid
sequenceDiagram
    participant Pessoa
    participant App as Cliente móvel
    participant Core as CORE local
    participant ESP as ESP32
    participant Pass as Plataforma PASS
    Pessoa->>Pass: conta e consentimento
    Pessoa->>Core: código da estação
    App->>Core: imagem associada à sessão
    Core->>ESP: comando limitado e autenticado
    ESP-->>Core: sensores/ACK físico
    Core->>Pass: evento idempotente quando a rede volta
    Pass-->>Pessoa: pontos somente após evento validado
```

Resumo: PASS reconhece participante; CORE coordena estado físico/offline; NETWORK transporta contratos; IMPACT mostra evidência, status e análises com origem declarada.

## Identificação do código

Código de produção e módulos funcionais recebem `CIRVALT-ID: CV-...` exclusivo no comentário inicial da seção. Casos de teste têm `TEST-ID: TEST-P01-...`. IDs são persistentes durante movimentos, não reutilizados. Ao mover/mesclar uma seção, preserve o ID da responsabilidade que continua; se duas responsabilidades mudarem, atualize os marcadores em um commit estrutural. Pesquise com `rg 'CV-...'` ou `rg 'TEST-P01-...'`.

A falha de teste informa caso, domínio, caminho e linha de asserção. Para localizar a origem: `rg '<ID indicado>'`. Linha indica o arquivo da revisão testada e não promete que a causa raiz esteja na própria asserção.

## Arquitetura e dependências

- Direção: interfaces/aplicativos → contratos de NETWORK → regras de PASS ou CORE → persistência/adaptadores. Dependências externas só entram na borda.
- Cada estado tem um dono. CORE possui estado instantâneo de estação e fila offline; PASS possui conta, consentimento e ledger; NETWORK não decide aceitação/pontos; IMPACT é leitura/apresentação.
- Contratos entre módulos explicitam tipos, erro estável, auth, tamanho, timeout, idempotência, sequência, compatibilidade e recuperação após queda.
- Começar com módulos no mesmo processo. Não criar microsserviços, abstrações, filas ou padrões sem uma variação real que justifique seu custo.
- Regressões preservam especificação. Mudanças de comportamento ficam fora de commits puramente mecânicos.

## Estado e restrições

O modelo 3D e documentos de especificação/engenharia são artefatos protegidos por esta refatoração. O visualizador deve permanecer inalterado e sem exibição em páginas, mockups ou navegação. Simulação não valida sensor, motor, segurança, massa ou fabricação. Nenhum ponto, desempenho de IA ou impacto ambiental pode ser fabricado.
