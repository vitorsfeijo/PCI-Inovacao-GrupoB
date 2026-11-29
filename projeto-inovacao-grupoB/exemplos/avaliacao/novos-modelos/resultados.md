# Medições dos modelos de alternativa e de período

Gerado por `python acs.py novos-modelos` em 2026-11-29 13:13, Python 3.15.2, Windows 11, Fast Downward instalado. Regras em `exemplos/avaliacao/novos-modelos/`, todas sintéticas.

## A. Esforço de cada regra

Linhas de TOML (sem comentários) contra linhas do domínio PDDL que o compilador altera, medidas como na Tabela A de `exemplos/avaliacao/resultados.md`. Toda regra troca o nome do domínio (2 linhas); no período, é só isso: ele não muda ações nem predicados, porque atua na distribuição dos pacientes entre os turnos.

| Regra | Modelo | TOML (linhas) | PDDL alterado (linhas) |
|---|---|---|---|
| f1-aparelho-ou-kit | alternativa | 14 | 41 |
| f2-maos-ou-luvas | alternativa | 26 | 84 |
| g1-gestante-manha | período | 4 | 2 |
| g2-avental-tarde | período | 4 | 2 |

## B. Correção da alternativa (turno ótimo, em minutos)

F1 confere quando "aparelho ou kit" custa o mesmo que "só aparelho" e não mais que "só kit" (o kit é sempre pior). F2 confere quando "mãos ou luvas" não custa mais que exigir só um dos dois. Busca ótima: Fast Downward com LM-cut, limite de 120 s; "—" quando a busca não terminou.

| Instância | F1: ou | só aparelho | só kit | F1 confere | F2: ou | só mãos | só luvas | F2 confere |
|---|---|---|---|---|---|---|---|---|
| planilha de avaliação (10) | 393 | 393 | 400 | sim | 391 | 394 | 397 | sim |
| sintética n=5 s=1 | 187 | 187 | 192 | sim | 182 | 182 | 182 | sim |
| sintética n=5 s=2 | 163 | 163 | 166 | sim | 161 | 161 | 161 | sim |
| sintética n=5 s=3 | 202 | 202 | 206 | sim | 201 | 201 | 204 | sim |
| sintética n=5 s=4 | 223 | 223 | 225 | sim | 225 | 228 | 228 | sim |
| sintética n=5 s=5 | 177 | 177 | 180 | sim | 175 | 175 | 175 | sim |

**12 de 12 comparações conferem.**

## C. Correção do período

Dia com dois turnos (08:00 e 13:00, 240 min cada), planilha de avaliação. G1 restringe a gestante (p3) à manhã; G2, os acamados (p6 e p8) à tarde.

| Caso | Restrição respeitada | Detalhe |
|---|---|---|
| G1 + G2, dia (manhã e tarde) | sim | manhã: p1, p10, p3, p4, p7; tarde: p2, p5, p6, p8, p9 |
| R1–R7 + G1 + G2, dia | sim | manhã: p1, p10, p3, p4, p7; tarde: p2, p5, p6, p8, p9 |
| Controle negativo: gestante de manhã e à tarde | recusado | paciente "p3": regras de período incompatíveis (gestantes-pela-manha, gestantes-a-tarde) |

## D. Viabilidade

Planilha de avaliação, 10 pacientes, estratégia `auto` (limite de 60 s por busca). No dia, os custos são os de cada turno.

| Caso | Roteiro | Custo (min) | Tempo (s) | Busca |
|---|---|---|---|---|
| F2 sozinha, 1 turno | sim | 391 | 6.2 | seq-opt-lmcut, ótimo |
| R1–R7, 1 turno (referência) | sim | 430 | 32.4 | janelas (k=3) |
| R1–R7 + F2, 1 turno | sim | 438 | 148.8 | janelas (k=3) |
| G1 + G2, dia (manhã e tarde) | sim | 207 + 203 | 1.0 | seq-opt-lmcut; seq-opt-lmcut |
| R1–R7 + G1 + G2, dia | sim | 214 + 222 | 3.9 | seq-opt-lmcut; seq-opt-lmcut |
