# Onda 1 rev.04 — checkpoint G0/Q | 21/12/2026
**Resultado: planejamento integrado G0 entregue e conferido; Q PARCIAL para A01, A05, A13, A14, quatro provas no escopo didático aprovadas após reexecução independente. Onda 1 não é integralmente liberada; G1/G2 não iniciados.** Nenhum conceito, layout, mecanismo, material, número de motores, CAD ou fabricação decidido. Teto global R$3500, referência MEC R$1000, ambição R$500; não são valores cotados.

## Documentação
- [Plano integrado](coordenacao/PLANO.md) — contas, sequência, dados, critérios e V01–V12.
- [Auditoria independente](coordenacao/AUDITORIA-INDEPENDENTE.md) — nove achados.
- A01: [dossiê e ICD](A01/dossie.md), [matriz dos 49 IDs](A01/trace.csv), [prova](A01/benchmark.py), [saída](A01/output.txt).
- A05: [dossiê](A05/A05.md), [critérios prévios](A05/criterios.md), [prova](A05/A05.py), [saída](A05/A05-output.txt).
- A13: [dossiê](A13/A13.md), [prova corrigida](A13/A13.py), [saída](A13/A13-output.txt).
- A14: [dossiê](A14/A14.md), [prova corrigida](A14/A14.py), [contrato de escopo](A14/A14-scope.json), [saída](A14/A14-output.txt).

## Revisão independente e correções
Coordenador não autor dos quatro benchmarks reexecutou em Python 3.12.16, com resultados iguais aos publicados. Revisão de plano por quinto agente separado. A01: conferência CSV 48 R + 1 M (MEC-10); 49/49 IDs, 7 mutações, contagem combinatória 3^7=2187, 1 elegível/127 bloqueados/2059 rejeitados no exemplo, 3 entradas inválidas, 10/10 custo e 6/6 equilíbrio ideal, Pareto fictício. Correção: coluna tipo e teste de entrada booleana estrita. A05: 3/3 provas, cálculo independente do coordenador em Fraction e segundo revisor em Decimal; folga didática extrema -0,3672768 cm, seção residual EI 85,7375%, tensão +10,8033%, deformação plástica 0,001. Resultados não definem material/folgas do produto.
A13: primeira versão permitia movimento com zone_clear falso em fase ativa. Coordenador rejeitou e autor corrigiu permissivo e oráculo, acrescentou mutante; versão final 1.802.240 combinações abstratas, 0 violações no escopo, seis mutantes detectados e 22 estados de traço; reexecução idêntica, mais 40 perdas dirigidas de permissivos, evento antigo e mutação de ocupação. READY não libera acesso automaticamente; SERVICE autorizado externamente como hipótese, feedback falsamente seguro segue lacuna física. Não comprova segurança funcional nem retenção real.
A14: versão original aceitava BOM vazia como pronta e não detectava item ausente nem duplicação logística por pedido. Rejeitada e corrigida por contrato de escopo externo, validação de dados e pedido. Reexecução e conferência Decimal independente: R$ 3.203,60 / 3.274,70 / 3.642,74 (baixo/central/alto), 24 de 32 casos determinísticos dentro do teto (não probabilidade); 10 negativos estruturais e 7 metadados bloqueados. Vazio, ausência de item, frete repetido, cotação vencida verificados pelo coordenador. É exemplo de metodologia, não orçamento real. 
Auditoria R01–R09: estado corrente atualizado; Q de A15 antes de G2; matriz e interfaces anexadas; V05 ampliado e V09–V12 adicionados; BOM ampliada; gate de custo superior conservador; comparação por dominância e responsável decide conflito. Todos os nove achados de planejamento tratados documentalmente. Sem aprovação profissional nem declaração de leitura integral de cursos.

## Portão Q e encaminhamento
Q_PARCIAL_BENCHMARK_APROVADO nos quatro papéis; faltam cobertura integral relevante documentada e evidências adicionais de domínio conforme dossiês. A01: ampliar estudo de interfaces com dados de resíduos e ciclo e restantes conteúdos relevantes; A05: fadiga, fratura, fluência e ambiente/ferramentas; A13: arquitetura de proteção/diagnósticos, energia residual, autorização, normas aplicáveis e feedback inseguro; A14: cotações reais completas, disponibilidade local/frete e custos de fabricação. A02/A03/A04/A06/A11/A12/A15/A16 devem ser qualificados antes das tarefas de G1/G2; demais antes de G3/G4. O plano estabelece responsáveis, entradas e provas. Não iniciar Onda 2 automaticamente. Não medir cota de uso sem medidor verificável.

## Verificação de publicação
Cada um dos 17 arquivos abaixo foi relido em main e comparado byte a byte com a fonte local textual (todos iguais).
| Arquivo | Commit de criação | Blob |
|---|---|---|
| coordenacao/PLANO.md | 47baccff4493852004ca9e8d0619de3507a6615e | 540b7f50001357e1eca6695a87c321091e8fce68 |
| coordenacao/AUDITORIA-INDEPENDENTE.md | 731f09c7a9e1e3e8e080b1efcb559eaf130054e5 | 031e356bf4d7f225d11d3b5cde45757650823794 |
| A01/dossie.md | 6891d3bf5dff95b5a0d93df413e6d05bb4c694e2 | 81b03b2a45831ec6fd725e2aa4d579e4f8c043e2 |
| A01/trace.csv | 9f8fd83b01d49b3ab6ba94e18123ad0c62520a10 | a6aef2ceb06bd158a8ea8d649f0b9ac8ffb5874b |
| A01/benchmark.py | 5131fc4b689dbe639df46e668efac17806001487 | c58a538d0035fd283b9b589e871418799fe1ca65 |
| A01/output.txt | 90608eca54bd5c069141a8e3277e14ff13955e88 | 3996649e9693476c38e0214d3d3a3cb3347ddd84 |
| A05/A05.md | 03d350fc83857903b5b9e4d62fa47571178e557c | cf9f001a0e9a90dad2fe0249e62bfeab72e836d9 |
| A05/criterios.md | bf37900ddf0e882bf9fc9253f7aebf120f7c7102 | 1726aa1f50f2fb24f456014685251e1924325e62 |
| A05/A05.py | 0da5f91394ec7fa4d4cd776970650b36b5c13007 | bb64187db234d2b819191cc5e709a41eabc7f124 |
| A05/A05-output.txt | e67e6ff3ca08486a226ae7993653655cfdb9a75d | 22b9a5d6fa0efebc001777d7c638c790091a803e |
| A13/A13.md | 0b49d5bce97f9c319402662a7b7915f8871104cb | 737643fe067daa004f8fd4ef499d4882407407e1 |
| A13/A13.py | 6d95ed328f6d3596d6acaa9364b8fc2207af1422 | 2bdacf4d94340eb51679d536b8c72e729ad29b83 |
| A13/A13-output.txt | 5e025f3c968d7d61f1e5d111c32a85e5f8ca36cc | 2a34f4f6bc24f17aa29e8a5cc568b23136de82fb |
| A14/A14.md | 4ce288af1472e4b8e6f1c5a83d75d7d7e40feb36 | 0bfcf082ef280095bca9fcd44cd12127a91a8ca8 |
| A14/A14.py | 4be1c1c29e0cb2dfc5debeac9c1f315bcb40c9f8 | f9f17f65a9b84750c456e5f3c0de9f4f0310d76a |
| A14/A14-scope.json | e7f9bfc928634e460c1c23af4ced08a59e2786bd | 5ad23acd43b673eaf8f5df3ca1ec1715e5f95208 |
| A14/A14-output.txt | 1b6dbd5b0285fa4dce935a7d5fc067c30c76c048 | 475f3fda238fbf233f1749472dca805f7c0f8871 |
