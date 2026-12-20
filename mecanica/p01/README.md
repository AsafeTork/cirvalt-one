# CIRVALT ONE · P01 — pesagem e liberação (3D)

**Estado:** pré-dimensionamento digital recuperado; não validado fisicamente e não liberado para fabricação, energização ou uso público. O conjunto é parte da etapa 03 (estrutura física do totem), não o projeto do totem inteiro.

## Visualizador

Baixe [dist/index.html](dist/index.html) e abra em Chrome ou Firefox, inclusive offline. O motor Babylon.js 9.40.0 integra o HTML e há renderização Canvas de compatibilidade. Não é um firmware, CAD de produção, FEA, sistema de controle ou simulação de resíduos. Permite girar e ampliar o conjunto, abrir/fechar as duas folhas, executar ciclos virtuais, examinar suportes/mancais/células e visualizar a montagem modular e os relatórios.

O arquivo original recuperado é a versão 4 de `CIRVALT-ONE-offline.html`, cujo conteúdo coincide byte a byte com `dist/index.html` da fonte de Site recuperada (commit original `ce457cf8da6a588e8751db68faccbf42f40fb89c`). SHA-256: `92e5780f2d864d6b7cf9452a075b3b48cc8714e9239d34ad487a504c2b121531`. O código geométrico foi mantido. A rotina de build deixou de gerar uma cópia redundante fora deste diretório; a saída permanece idêntica. O script de colisões foi ajustado para preservar os identificadores de linha da revisão histórica quando o HTML é empacotado, sem modificar a geometria ou os critérios de classificação.

## Componentes modelados

| Componente | Valor nominal do modelo |
|---|---|
| Base fixa soldada | 800 × 610 mm; perfil 40 × 40 mm |
| Células de carga | 4 × TAL220, 50 kg cada |
| Quadro flutuante | Mancais, folhas e torre solidários ao conjunto pesado; sem caminho parasita de carga |
| Folhas | 2 × 576 × 203 × 3 mm; 6 nervuras 25 × 25 × 2 mm por folha |
| Eixos | Ø35 × 805 mm, cubos removíveis |
| Mancais | 4 × UCFL207 |
| Atuador | VN1X 12 V, curso nominal 100 mm |
| Bielas | 2 pares, 300 mm |
| Descarga | Abertura nominal de 78°, passagem nominal 357 mm, folga fechada 4 mm |
| Hipóteses de cálculo | Resíduo 10 kg, fator dinâmico 2; tara ≤60 kg total / ≤18 kg por célula |

A folga fechada não retém necessariamente materiais finos. Os catálogos, encaixes, tolerâncias, soldas, proteções e intertravamentos ainda precisam de verificação profissional e ensaios físicos. O limite de 10 kg é uma hipótese do pré-dimensionamento, não autorização de uso.

## Estrutura e reprodução

- [engineering/viewer-shell.html](engineering/viewer-shell.html) — geometria, cinemática, controles, telas e relatórios incorporados.
- [engineering/renderer-babylon.js](engineering/renderer-babylon.js) e [engineering/renderer-fallback.js](engineering/renderer-fallback.js) — renderização.
- [engineering/montagem.md](engineering/montagem.md) e [engineering/suportes.md](engineering/suportes.md) — montagem e suportes ajustáveis, em caráter preliminar.
- [engineering/check.py](engineering/check.py) e [engineering/collision.js](engineering/collision.js) — cálculo elástico simplificado e verificação de volumes nominais discretizados.
- [dist/ensaios.json](dist/ensaios.json) e [dist/colisoes.json](dist/colisoes.json) — resultados da revisão recuperada. Os dados também aparecem no HTML.
- [licencas/](licencas/) — licenças e avisos dos componentes de terceiros utilizados no build.

Na pasta `mecanica/p01`:

```sh
cd engineering
npm ci
npm run build
cd ..
python3 engineering/check.py
node engineering/collision.js
```

O cálculo Python imprime JSON; o script de colisões escreve `dist/colisoes.json`. O HTML conserva os dados embutidos da revisão recuperada: caso o modelo ou os cálculos mudem, será necessário atualizar também as constantes de relatório em `viewer-shell.html` e recompilar, sem reutilizar relatórios de outra geometria. A classificação de contatos do script usa identificadores da revisão original; não é teste universal.

## Verificação na recuperação

- Build recompilado com Babylon.js 9.40.0/esbuild 0.25.12: SHA-256 igual ao HTML original.
- Cálculo estático reproduziu todos os 26 indicadores e o JSON original; são critérios analíticos preliminares, não ensaios de carga.
- O relatório de colisões voltou a ser idêntico ao original após o reparo dos IDs: 324 posições, 12.117.996 comparações, 57 pares próximos classificados e nenhum conflito **não classificado** dentro dos envelopes e posições amostrados. Isso não demonstra ausência de todas as interferências nem resistência física.
- A execução interativa em navegador não foi novamente testada nesta recuperação (o executável local estava indisponível).

## Próxima etapa — bloqueio de projeto

O mecanismo de transferência entre as folhas e o reservatório é **uma frente separada, não modelada**. Antes de construir seu 3D, definir o envelope dos resíduos, demonstrar a trajetória, avaliar travamentos e confirmar descarte físico. Consultar [TRANSFERENCIA.md](TRANSFERENCIA.md).

O requisito histórico de controle por servo/posições no [documento de requisitos](../../REQUISITOS.md) descreve o P01 anterior; o novo conceito mecânico usa um atuador linear e duas folhas. Não confundir esse modelo com hardware já implementado.
