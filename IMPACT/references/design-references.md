# Referências de design e interface — CIRVALT ONE

Coletadas em 2026-12-03 para esta revisão. Direção nomeada: **Ledger**, adaptada à identidade já definida da CIRVALT: azul-marinho `#102746`, azul de ação `#2359B5`, superfície `#F5F7FA`, Inter/sistema sem dependência de fonte remota; espaçamento em múltiplos de 8, borda fina, raio-base de 6 px e mono só para valores técnicos. Por que Ledger: o fluxo pede console administrativo, configurações de conexão e leitura auditável; Terracota/Ácido-Noir desviariam da marca aprovada e não favorecem uma ferramenta institucional/operacional.

Abusos evitados: transformar cada seção em cartões idênticos com sombras; aplicar azul em todo rótulo/estado. O azul forte fica reservado a ações e seleção; cartões usam contorno e hierarquia tipográfica.

- **B — Marca de origem:** [ASCOM IFPA Campus Bragança](https://braganca.ifpa.edu.br/ascom). A marca acadêmica precisa permanecer separada do lockup CIRVALT e sem sugerir endosso.
- **R — Câmera móvel:** [CameraX architecture](https://developer.android.com/media/camera/camerax/architecture). Preview e análise têm papéis explícitos; a prévia do site diz que a câmera não está conectada.
- **R — Enquadramento:** [CameraX configuration](https://developer.android.com/media/camera/camerax/configuration). Rotação e recorte consistentes; manter guias sem encobrir a imagem útil.
- **R — Navegação admin:** [Material Navigation Rail](https://github.com/material-components/material-components-android/blob/master/CORE/specifications/components/NavigationRail.md). Navegação lateral em telas largas e lista de seções compacta no mobile.
- **R — Revisão de pedidos:** [Material data tables](https://m1.material.io/components/data-tables.html). Estados e ações ficam associados à mesma solicitação; dados demo precisam ficar rotulados como ilustrativos.
- **C — Visualização 3D:** [model-viewer camera controls](https://modelviewer.dev/CORE/specifications/). Gestos e controle de enquadramento precisam ser descobertos e permitir voltar à vista inicial.

Capturas das referências serão guardadas em `evidence/refs/`; fontes consultadas ao vivo, URLs acima. Não se usaram imagens promocionais ou retratos de pessoas.
