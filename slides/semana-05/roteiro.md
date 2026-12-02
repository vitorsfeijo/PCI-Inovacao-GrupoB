# Roteiro de fala — apresentação final (04/12)

São 23 slides para **20 minutos**, em cinco partes: **Contexto → Trajetória → Solução → Avaliação → Fechamento**. A apresentação conta o projeto desde o início do Ciclo 2, com o outro Grupo B, até o relatório final deste ciclo. Os números vêm do relatório técnico (`relatorio/main.tex`) e, para o Ciclo 2, do `PCI-Saude-GroupB/README.md`, do `docs/06-veredito-sobre-planning.md` e da apresentação final do Ciclo 2. As fontes e as ressalvas ficam aqui, e não na projeção.

A divisão entre os três é uma sugestão a combinar: cerca de 6 a 7 minutos para cada um, trocando de pessoa nas mudanças de parte.

| Slide | Duração | Acumulado | Quem (sugestão) |
| --- | --- | --- | --- |
| 1. Capa | 15 s | 0:15 | Pessoa 1 |
| 2. Um turno de visitas do ACS | 50 s | 1:05 | Pessoa 1 |
| 3. A lei já tem a forma de uma ação | 1 min | 2:05 | Pessoa 1 |
| 4. O problema | 45 s | 2:50 | Pessoa 1 |
| 5. A trajetória em dois ciclos | 1 min | 3:50 | Pessoa 1 |
| 6. Ciclo 2: quatro camadas | 50 s | 4:40 | Pessoa 1 |
| 7. Ciclo 2: a tese inicial caiu | 1 min | 5:40 | Pessoa 1 |
| 8. Semana 1: o pitch | 45 s | 6:25 | Pessoa 2 |
| 9. O gargalo: uma frase vira PDDL | 50 s | 7:15 | Pessoa 2 |
| 10. A solução: da regra ao roteiro | 50 s | 8:05 | Pessoa 2 |
| 11. Sete modelos fixos | 1 min | 9:05 | Pessoa 2 |
| 12. O que acontece por baixo | 1 min | 10:05 | Pessoa 2 |
| 13. A interface | 50 s | 10:55 | Pessoa 2 |
| 14. Extensões | 1 min | 11:55 | Pessoa 2 |
| 15. Hipóteses e desfecho | 50 s | 12:45 | Pessoa 3 |
| 16. H1 e H2 | 50 s | 13:35 | Pessoa 3 |
| 17. H3 | 40 s | 14:15 | Pessoa 3 |
| 18. H4 | 50 s | 15:05 | Pessoa 3 |
| 19. H5 | 50 s | 15:55 | Pessoa 3 |
| 20. Impacto e caminho até o uso | 50 s | 16:45 | Pessoa 3 |
| 21. O que mudou no caminho | 1 min | 17:45 | Pessoa 3 |
| 22. Limites e próximos passos | 45 s | 18:30 | Pessoa 3 |
| 23. Encerramento e créditos | 20 s | 18:50 | Pessoa 3 |

Sobra cerca de 1 minuto de folga. **Para encurtar**, os slides 6 e 8 podem virar uma frase cada, e o 17 pode ser dito junto com o 16. **Para uma demonstração ao vivo** (cerca de 2 min), use o slide 13 como deixa e abra a interface (`python acs.py web`, a partir de `projeto-inovacao-grupoB`), cortando os slides 6 e 17. Teste antes no computador da sala: a tradução precisa de internet e da chave no `.env`, e o mapa usa os ladrilhos do OpenStreetMap.

---

## Parte 1 — Contexto

### 1. Capa

“Somos o Grupo B do Ciclo 3. O título do trabalho é *Da Regra ao Roteiro*. Vamos contar a trajetória inteira do projeto: o problema, o que o grupo do ciclo anterior construiu e descobriu, o que mudamos neste ciclo e o que os experimentos mostraram.”

### 2. Um turno de visitas do ACS

“Na Atenção Primária do SUS, cada agente comunitário de saúde responde por uma microárea e visita as famílias em turnos de cerca de quatro horas. Ele leva insumos, como fitas de glicemia, que só são repostos na unidade. Antes de sair, precisa decidir três coisas: quem visitar e em que ordem, o que levar, e o que fazer em cada casa, e com quem.”

**Fonte:** PNAB (Portaria GM/MS 2.436/2017), citada no relatório. **Ressalva:** as “4 horas” são o orçamento de 240 minutos usado nos exemplos, não uma norma.

### 3. A lei já tem a forma de uma ação

“Esta é a Lei 11.350, na redação de 2018. Ela diz que o ACS só afere a pressão se tiver curso técnico, equipamento e supervisão de um profissional de nível superior, e que depois deve encaminhar o paciente. ‘Só se A, B e C, e executar obriga Y’ é exatamente uma ação de planejamento automatizado. À direita está a mesma regra em PDDL, como o grupo anterior a escreveu. Essa foi a escolha de paradigma do projeto.”

**Fonte:** citação usada na apresentação final do Ciclo 2; o trecho PDDL foi reduzido do `dominio-legal.pddl` (parâmetros e custo omitidos). **Ressalva:** o encaminhamento é condicional na lei (“quando necessário”); o domínio o trata como pendência.

### 4. O problema

“Três fontes de restrição se somam: a lei, os materiais finitos, em que uma decisão na terceira visita pode inviabilizar a sétima, e as regras próprias de cada equipe, como higienizar as mãos ou usar N95 com suspeita de tuberculose. Um roteirizador comum resolve bem o percurso. A pergunta que ele não responde é se aquela sequência de atendimentos é executável sem violar a norma.”

**Ressalva:** pacientes e regras da equipe são sintéticos; só as coordenadas são reais.

## Parte 2 — Trajetória

### 5. A trajetória em dois ciclos

“O projeto tem dois ciclos. Em cinza, o Ciclo 2, de outro grupo: começou em setembro, teve o protótipo que junta rota e PDDL, uma rodada de experimentos feita para tentar derrubar a própria tese, e a apresentação final em 9 de outubro. Em azul, o nosso: herdamos o planejador e fizemos o pitch em 5 de novembro, construímos o compilador de regras e a interface na semana seguinte, apresentamos a inovação na semana 2, escrevemos o relatório, acrescentamos as extensões na pré-apresentação e fechamos o experimento da tradução e o relatório final no dia 29.”

**Fonte:** datas dos commits (`git log`) e do `lab-notebook.md`. Na semana 3 não houve apresentação.

### 6. Ciclo 2: quatro camadas

“O sistema herdado tem quatro camadas. A seleção escolhe quem entra no turno, por prioridade clínica e atraso. O roteamento decide a ordem das casas. O planejamento, em PDDL, decide o que fazer em cada parada. E a saída gera o roteiro. O ponto central do desenho é que o planejamento nunca muda a ordem: trocar o roteirizador não muda uma linha do domínio.”

**Fonte:** `PCI-Saude-GroupB/README.md`, “As quatro camadas”. O algoritmo genético e as distâncias pelas ruas (OSRM) são opcionais; neste ciclo usamos o vizinho mais próximo com 2-opt.

### 7. Ciclo 2: a tese inicial caiu

“O grupo anterior fez algo que vale destacar: experimentos feitos para derrubar a própria tese. A tese inicial era que o planejamento acharia planos que um programa comum não acha. Caiu: uma correção de poucas linhas leva o executor procedural de 22% de falsos negativos a zero. O planejador está correto: concordou com um planejador externo em 13 de 13 instâncias. E a busca ótima não escala para turnos grandes; a busca rápida sai, em média, 3,5% mais cara. O que sobreviveu foi outra coisa: quando as regras mudam, o planejador se adapta sem mudar código, e a correção manual feita para as regras antigas deixa de valer. É daí que partimos.”

**Fonte:** apresentação final do Ciclo 2 (slide de resultados) e `docs/06-veredito-sobre-planning.md`. O pyperplan é do mesmo grupo do Fast Downward. **Ressalva:** os percentuais de falso negativo do Ciclo 2 dependem de parâmetros de escassez escolhidos para que os recursos restringissem; não são taxas esperadas em operação.

### 8. Semana 1: o pitch

“Na semana 1 fizemos o fork e o pitch. Ele teve duas versões: a primeira, de 9 slides, foi reorganizada em 11, em problema, solução e exemplos, porque o retorno foi deixar problema e solução claros. No pitch, perguntamos quais regras da rotina estavam faltando. A conclusão foi que cada equipe tem regras próprias, e elas mudam. Daí veio a inovação: a própria equipe escreve as regras, sem programar.”

**Fonte:** `slides/semana-01/roteiro.md` e `versao-anterior/`. **Condução:** se lembrarem de algum comentário específico dos professores ou da turma, troquem a segunda coluna por ele.

### 9. O gargalo: uma frase vira PDDL espalhado

“Um exemplo do gargalo. A regra cabe numa frase: higienizar as mãos antes dos procedimentos, gastando álcool reposto na UBS. Em PDDL, ela exige uma ação nova, à esquerda, e mexe em sete ações que já existiam; à direita, a aferição da pressão ganha a linha destacada. Mais uma ação de reposição, três predicados e fatos no problema. Quem escreve isso à mão precisa conhecer o domínio inteiro.”

**Fonte:** trechos reais do domínio gerado por `python acs.py compilar exemplos/higienizacao.toml`, só com as linhas quebradas (o mesmo do slide 4 da semana 2).

## Parte 3 — Solução

### 10. A solução: da regra ao roteiro

“A solução tem quatro passos. A equipe descreve a regra num formulário da interface web. Isso vira um arquivo de regras legível, o `regras.toml`. O compilador transforma o arquivo em PDDL. E o planejador monta o roteiro. Dois pontos: o compilador não usa IA, então a mesma regra gera sempre o mesmo PDDL; e a lei fica travada, porque as regras só acrescentam exigências por cima do domínio legal.”

**Fonte:** figura `../semana-02/figs/01-compilador.pdf`; a garantia está em `compilador/dominio.py`, que recusa nomes que já existem no domínio.

### 11. Sete modelos fixos

“As regras são escritas em sete modelos fixos. Os cinco azuis vieram na semana 2: recurso, preparo, pré-requisito, consumo e exigência por paciente. Os dois verdes vieram na semana 4: a alternativa, em que um de dois preparos basta, e o período, em que pacientes com uma marca só são visitados de manhã ou à tarde, o que levou o planejador a montar um dia com dois turnos. É pouco expressivo de propósito: o que não cabe nos modelos fica de fora, em vez de virar um PDDL que ninguém confere.”

**Fonte:** tabela de modelos do `projeto-inovacao-grupoB/README.md`. As extensões são do commit `2e518e9`.

### 12. O que acontece por baixo

“O pipeline tem seis etapas; em verde, o que este ciclo acrescentou ou refez. Três pontos técnicos. A instanciação com poda descarta uma combinação assim que uma precondição fixa falha: com sete regras, 4,7 bilhões de combinações viram 9.449 ações. Na busca, usamos o Fast Downward com LM-cut e, quando há muitas regras, janelas: o ótimo nas próximas três visitas, avançando uma por vez. E a limpeza remove ações redundantes sem nunca aumentar o custo.”

**Fonte:** seção 3 do relatório e Figura 1. O Fast Downward é opcional; sem ele, o sistema usa o planejador em Python do Ciclo 2. **Se perguntarem:** o planejamento STRIPS é PSPACE-completo (Bylander), por isso as janelas: custo linear no número de visitas e exponencial só em $k$.

### 13. A interface

“É assim que a equipe usa. À esquerda, em cima, o formulário de uma regra: cada campo é conferido enquanto se digita, e o erro vem explicado com a correção. Embaixo, o roteiro que o ACS recebe, com o horário e as tarefas de cada visita; a higienização já aparece como tarefa. À direita, a rota, com a passagem pela UBS para repor material tracejada.”

**Fonte:** capturas da semana 2 (`../semana-02/figs/capturas/`). **Ressalva:** as linhas do mapa são retas, como as distâncias que o planejador usa.

### 14. Extensões: “ou”, manhã e tarde, e tradução

“Em cima, as duas regras novas como se escrevem: a conferência do aparelho vale com um de dois preparos antes da pressão, e gestantes só de manhã. Embaixo, a tradução, que é opcional: a pessoa descreve a regra em português, um modelo de linguagem propõe a regra nos modelos fixos, o compilador confere e a regra vai para o rascunho, para a equipe revisar no formulário. O modelo recebe só a descrição, nunca dados de pacientes.”

**Fonte:** `exemplos/alternativa-e-turnos.toml` e Figura do apêndice do relatório (`interface-traducao.png`, recortada). O código usa o Gemini ou qualquer servidor compatível com Chat Completions, inclusive local.

## Parte 4 — Avaliação

### 15. Hipóteses, métricas e desfecho

“Formulamos cinco hipóteses. H1, adaptação: reproduz com as nossas regras a conclusão que sobreviveu no Ciclo 2. H2, correção do compilador. H3, esforço. H4, viabilidade. E H5, a tradução. As quatro primeiras foram confirmadas; a quinta, refutada.”

**Ressalva:** a numeração mudou desde a pré-apresentação: lá eram H1 a H4 (correção, esforço, viabilidade e extensões). No relatório final, a adaptação virou H1 e a tradução virou H5. Se alguém comparar, é a mesma avaliação, renumerada.

### 16. H1 e H2: adapta-se e está correto

“H1: com três recursos novos escassos, o executor procedural ajustado às regras antigas errou em 29 de 42 instâncias, dizendo que o turno era impossível quando não era; o planejador não precisou de mudança alguma. H2: reescrevemos as três regras do Ciclo 2 como modelos e comparamos com o domínio que o outro grupo escreveu à mão: mesma estrutura e mesmo custo ótimo em 24 de 24 instâncias, e as oito alterações propositais foram acusadas. A alternativa e o período também passaram nos seus testes.”

**Fonte:** seção 5 do relatório. **Ressalva:** a comparação de comportamento só revela uma alteração quando a instância exercita aquela regra; por isso há também a comparação estrutural.

### 17. H3: regras mais curtas que o PDDL

“Para cada regra, azul é o TOML escrito e laranja, o PDDL alterado: de 7 a 18 linhas contra 13 a 60. Em média, cada linha escrita evita cerca de três de PDDL. Na alternativa, 14 contra 41. O período não mexe no domínio, porque age antes da busca.”

**Fonte:** Tabela 1 do relatório. Linhas sem comentários.

### 18. H4: o roteiro sai, mas o ótimo não escala

“Cada regra sozinha soma de 1 a 9 minutos a um turno ótimo de 386. O primeiro plano do Fast Downward sai em até meio segundo. Com as sete regras e 10 pacientes, as janelas dão 430 minutos em 16 segundos. O limite: provar o ótimo leva 31 segundos com quatro regras e passa de 120 a partir de cinco. O planejador do Ciclo 2 sozinho não termina com sete.”

**Fonte:** Tabelas 1 e 2 do relatório. **Ressalva:** os 430 min estão, por estimativa, cerca de 5% acima do ótimo, que é desconhecido. O resumo do relatório fala em “cerca de 30 segundos” até o roteiro; isso inclui as etapas além da busca. Os 149 s incluem a alternativa.

### 19. H5: a tradução exige revisão humana

“Enviamos 12 descrições, três vezes cada, ao Gemini. Em azul, as chamadas corretas: 25 de 36, ou 69%. Em cinza, 8 erradas que a validação recusou. Em vermelho, 3 erradas que passaram, todas mais exigentes que o pedido, nunca mais frouxas. Como é saúde, a meta era 100%, aceitando 90% só se as falhas fossem recusadas. Não chegamos lá: a tradução fica como sugestão, sempre revisada.”

**Fonte:** Figura 2 do relatório. **Ressalva:** o resultado varia com o modelo e a data; o modelo foi o `gemini-3.5-flash-lite`.

## Parte 5 — Fechamento

### 20. Impacto e caminho até o uso

“O impacto social é a equipe manter as próprias regras sem depender de quem programa. O econômico é que cada regra mostra seu custo em minutos antes de ser adotada; o ganho frente ao planejamento manual não foi medido. Quanto à LGPD, os dados são fictícios, tudo roda localmente e a tradução só recebe o texto da regra. Os parceiros naturais são as secretarias municipais e o e-SUS Território, que registra visitas mas não planeja nem confere normas. O protótipo está entre os níveis 3 e 4 de maturidade.”

**Fonte:** seção 6 do relatório.

### 21. O que mudou no caminho

“O que não funcionou, e o que ficou no lugar. A tese do Ciclo 2 caiu, e a tese do custo de manutenção motivou o compilador. A instanciação sem poda não terminava com sete regras; a poda resolveu. A heurística padrão dava turnos até 35% mais longos, e o planejamento só por janelas podia esgotar a supervisão; ficaram o Fast Downward e as janelas ajustadas. E o tradutor não atingiu a meta, então ficou como sugestão. Uma lição extra: reproduzir o guia num computador limpo mostrou que o Fast Downward nunca rodava no Windows, e corrigimos.”

**Fonte:** seção 7 do relatório, “O que funcionou vs. o que não funcionou”.

### 22. Limites e próximos passos

“Limites: o ótimo com muitas regras é desconhecido; a rota é escolhida só pela distância, sem considerar as regras; e os dados são sintéticos, sem teste em campo. Próximos passos: detectar regras em conflito, replanejar durante o turno quando um paciente não está ou falta material, e um estudo com dados reais e usuários, com uma UBS parceira e aprovação ética.”

**Fonte:** seção 7 do relatório. O material do teste com usuários está pronto em `exemplos/avaliacao/teste-usuario/`.

### 23. Encerramento e créditos

“Em uma frase: a equipe escreve a regra; o planejador cumpre a lei e entrega o roteiro. O planejador original é do Grupo B do Ciclo 2; o compilador, a interface e as extensões são deste ciclo. Obrigado.”
