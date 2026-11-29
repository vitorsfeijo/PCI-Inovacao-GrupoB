# Resultados da tradução por modelo de linguagem (hipótese H5)

Gerado por `python acs.py traducao` em 2026-11-29 10:52, Python 3.15.2. Provedor `gemini`, modelo `gemini-3.5-flash-lite`. 12 casos, 3 chamadas por caso.

Correta: a regra sugerida passou na validação e coincide com o gabarito, desconsiderando nomes e textos. Diferente: passou na validação, mas difere do gabarito. Inválida: não passou na validação. Esclarecimento: o modelo pediu mais dados. Não suportada: o modelo disse que o catálogo não representa a regra.

| Caso | Corretas | Diferentes | Inválidas | Esclarecimento | Não suportada | Tempo médio (s) |
|---|---|---|---|---|---|---|
| t1 | 3/3 | 0 | 0 | 0 | 0 | 1.1 |
| t2 | 2/3 | 0 | 1 | 0 | 0 | 1.2 |
| t3 | 0/3 | 2 | 1 | 0 | 0 | 1.2 |
| r1 | 3/3 | 0 | 0 | 0 | 0 | 1.0 |
| r2 | 0/3 | 0 | 3 | 0 | 0 | 1.1 |
| r3 | 2/3 | 1 | 0 | 0 | 0 | 1.0 |
| r4 | 3/3 | 0 | 0 | 0 | 0 | 1.2 |
| r5 | 3/3 | 0 | 0 | 0 | 0 | 1.3 |
| r6 | 0/3 | 0 | 3 | 0 | 0 | 1.2 |
| r7 | 3/3 | 0 | 0 | 0 | 0 | 1.0 |
| f | 3/3 | 0 | 0 | 0 | 0 | 1.2 |
| g | 3/3 | 0 | 0 | 0 | 0 | 0.9 |

**Total:** 25 de 36 chamadas corretas (69%); 28 de 36 passaram na validação (78%); 7 de 12 casos corretos em todas as chamadas.

## Diferenças encontradas

- **t2 #1** (invalida): recurso "lenco-umedecido": o campo 'id' não existe neste modelo. Os campos de recurso são: nome, capacidade, custo_reposicao, acao_reposicao, texto; preparo "limpar-manguito": o campo 'id' não existe neste modelo. Os campos de preparo são: nome, estado, custo, consome, desfeito_ao_sair, exigido_antes_de, texto
- **t3 #1** (invalida): exigência "ferida-exposta": o campo 'custo' só vale para exigências no início da visita (sem 'antes_de'); antes de um procedimento não há conferência na porta; exigência "ferida-exposta": o campo 'texto' só vale para exigências no início da visita (sem 'antes_de'); antes de um procedimento não há conferência na porta
- **t3 #2** (diferente): preparo: exigido antes de: esperado [], escrito ['antropometria']; exigencia: preparo → exigido antes de: esperado [], escrito ['antropometria']
- **t3 #3** (diferente): preparo: exigido antes de: esperado [], escrito ['antropometria']; exigencia: preparo → exigido antes de: esperado [], escrito ['antropometria']
- **r2 #1** (invalida): recurso "sache-de-alcool-70": o campo 'id' não existe neste modelo. Os campos de recurso são: nome, capacidade, custo_reposicao, acao_reposicao, texto; preparo "desinfetar-termometro": o campo 'id' não existe neste modelo. Os campos de preparo são: nome, estado, custo, consome, desfeito_ao_sair, exigido_antes_de, texto
- **r2 #2** (invalida): recurso "sache-de-alcool-70": o campo 'id' não existe neste modelo. Os campos de recurso são: nome, capacidade, custo_reposicao, acao_reposicao, texto; preparo "desinfetar-termometro": o campo 'id' não existe neste modelo. Os campos de preparo são: nome, estado, custo, consome, desfeito_ao_sair, exigido_antes_de, texto
- **r2 #3** (invalida): recurso "sache-de-alcool-70": o campo 'id' não existe neste modelo. Os campos de recurso são: nome, capacidade, custo_reposicao, acao_reposicao, texto; preparo "desinfetar-termometro": o campo 'id' não existe neste modelo. Os campos de preparo são: nome, estado, custo, consome, desfeito_ao_sair, exigido_antes_de, texto
- **r3 #2** (diferente): preparo: desfeito ao sair: esperado False, escrito True
- **r6 #1** (invalida): preparo "calcamento-obrigatorio-de-luvas": o nome "luvas-calcadas" já é usado pelo preparo "calcamento-de-luvas"
- **r6 #2** (invalida): exigência "luvas-em-gestantes": o campo 'custo' só vale para exigências no início da visita (sem 'antes_de'); antes de um procedimento não há conferência na porta; exigência "luvas-em-gestantes": o campo 'texto' só vale para exigências no início da visita (sem 'antes_de'); antes de um procedimento não há conferência na porta
- **r6 #3** (invalida): exigência "luvas-para-gestantes": o campo 'custo' só vale para exigências no início da visita (sem 'antes_de'); antes de um procedimento não há conferência na porta; exigência "luvas-para-gestantes": o campo 'texto' só vale para exigências no início da visita (sem 'antes_de'); antes de um procedimento não há conferência na porta
