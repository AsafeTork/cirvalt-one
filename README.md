# CIRVALT ONE · P01

Projeto acadêmico de uma estação de descarte e triagem assistida.

- [Requisitos do protótipo](REQUISITOS.md): fluxo previsto, regras e o que não foi validado.
- **[Reprojeto — requisitos mecânicos](mecanica/reprojeto/REQUISITOS-MECANICOS.md):** nova base de 25 kg, simulação física digital, fabricação e manutenção; não é desenho executivo.
- [Reprojeto — requisitos estruturais](mecanica/reprojeto/REQUISITOS-ESTRUTURAIS.md): totem e depósito traseiro expansível, capacidade condicionada ao orçamento e à viabilidade.
- [Workflow multiagente](mecanica/reprojeto/WORKFLOW.md) · [Estado da execução](mecanica/reprojeto/ESTADO.md): qualificação de especialistas, fontes, evidências e gates. O trabalho técnico do novo modelo ainda não foi iniciado.
- [Site de referência](site/p01/index.html): a interface existente do P01, incluindo portal, perfil, telão, painel e privacidade. Não é uma estação conectada.
- [Mecânica P01 — visualizador 3D](mecanica/p01/README.md): código-fonte recuperado, visualizador autônomo, montagem e pré-dimensionamento do conjunto de pesagem/liberação.
- [Transferência de resíduos — estudo pendente](mecanica/p01/TRANSFERENCIA.md): hipóteses, limitações e plano de ensaios antes de modelar a ligação com o reservatório.

Para consultar o site no computador, rode `python3 -m http.server --bind 127.0.0.1 --directory site 8080` na raiz do repositório e abra `http://127.0.0.1:8080/p01/`. O serviço é apenas local e não fornece API, autenticação, dados reais ou controle de hardware. Não informe credenciais nessa cópia.

O visualizador mecânico é independente: baixe e abra `mecanica/p01/dist/index.html` em um navegador com JavaScript. Não controla hardware e não constitui desenho executivo. A passagem ao reservatório não integra o 3D atual e ainda não foi validada.

O repositório não contém firmware, app, backend ou rotinas de publicação. O histórico do Git foi mantido.
