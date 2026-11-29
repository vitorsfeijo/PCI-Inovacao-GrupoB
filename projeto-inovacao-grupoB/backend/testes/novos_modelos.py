"""
Medicoes dos modelos de alternativa ("ou") e de periodo (manha/tarde).

    python3 acs.py novos-modelos [--limite 120]

Regras em exemplos/avaliacao/novos-modelos/, todas SINTETICAS. Grava
exemplos/avaliacao/novos-modelos/resultados.md com:

  A. Esforco (H3): linhas de TOML contra linhas do dominio PDDL alteradas.
  B. Correcao da alternativa (H2): nao ha dominio escrito a mao para comparar,
     entao conferem-se propriedades do turno OTIMO. F1: o kit e sempre pior
     que o aparelho, entao "aparelho ou kit" deve custar o mesmo que "so o
     aparelho" e nunca mais que "so o kit". F2: "maos ou luvas" nunca pode
     custar mais que exigir so um dos dois.
  C. Correcao do periodo (H2): no dia com dois turnos, cada paciente marcado
     so aparece no turno permitido; regras conflitantes sao recusadas.
  D. Viabilidade (H4): tempo para planejar os 10 pacientes da planilha com os
     modelos novos, sozinhos e junto das regras R1 a R7.

Precisa do Fast Downward para as buscas otimas (B) e para D com R1 a R7.
"""

from __future__ import annotations

import argparse
import io
import platform
import sys
import tempfile
import time
from contextlib import redirect_stderr
from datetime import datetime
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

from compilador import NOME_PADRAO, ciclo2, compilar_dominio, fastdownward  # noqa: E402
from compilador.pddl import escrever_pddl  # noqa: E402
from compilador.planejar import construir_parser, executar  # noqa: E402
from compilador.regras import carregar_regras, regras_para_toml  # noqa: E402
from testes.medicoes import (PLANILHA, REGRAS, juntar, linhas_alteradas,  # noqa: E402
                             linhas_toml)

PASTA = RAIZ.parent / "exemplos" / "avaliacao" / "novos-modelos"
DIA = ["--manha", "08:00", "240", "--tarde", "13:00", "240"]
SINTETICAS = [(5, semente) for semente in range(1, 6)]


def regra(nome: str) -> Path:
    return PASTA / f"{nome}.toml"


def planejar(argv: list[str]) -> tuple[dict, float]:
    """Roda o comando planejar sem imprimir nada; devolve o resultado e o tempo."""
    args = construir_parser().parse_args(argv)
    inicio = time.perf_counter()
    with redirect_stderr(io.StringIO()):
        resultado = executar(args)
    return resultado, time.perf_counter() - inicio


def juntar_em_arquivo(arquivos: list[Path], pasta: Path, nome: str) -> Path:
    destino = pasta / f"{nome}.toml"
    destino.write_text(regras_para_toml(juntar(arquivos)), encoding="utf-8")
    return destino


# ----------------------------------------------------------------------------
#  A. esforco
# ----------------------------------------------------------------------------

def tabela_esforco() -> list[str]:
    planejador = ciclo2.planejador()
    legal_arvore = planejador.ler_sexp(str(ciclo2.DOMINIO_LEGAL))
    legal = escrever_pddl(legal_arvore, ["medicao"])
    linhas = ["| Regra | Modelo | TOML (linhas) | PDDL alterado (linhas) |", "|---|---|---|---|"]
    for nome, modelo in (("f1-aparelho-ou-kit", "alternativa"), ("f2-maos-ou-luvas", "alternativa"),
                         ("g1-gestante-manha", "período"), ("g2-avental-tarde", "período")):
        arquivo = regra(nome)
        arvore = compilar_dominio(planejador.ler_sexp(str(ciclo2.DOMINIO_LEGAL)),
                                  carregar_regras(str(arquivo)), nome=NOME_PADRAO)
        compilado = escrever_pddl(arvore, ["medicao"])
        linhas.append(f"| {nome} | {modelo} | {linhas_toml(arquivo)} "
                      f"| {linhas_alteradas(legal, compilado)} |")
    return linhas


# ----------------------------------------------------------------------------
#  B. correcao da alternativa (turno otimo)
# ----------------------------------------------------------------------------

def otimo(arquivo: Path, dados: list[str], limite: float) -> int | None:
    r, _ = planejar([str(arquivo), *dados, "--sem-selecao", "--estrategia", "astar-hmax",
                     "--planejador", "fast-downward", "--limite", str(limite)])
    if r["codigo"] != 0 or not r["busca"]["otimo"]:
        return None
    return r["custo_total"]


def tabela_alternativa(limite: float) -> tuple[list[str], int, int]:
    instancias = [("planilha de avaliação (10)", ["--dados", str(PLANILHA)])]
    instancias += [(f"sintética n={n} s={s}", ["--instancia-sintetica", str(n), str(s)])
                   for n, s in SINTETICAS]
    linhas = ["| Instância | F1: ou | só aparelho | só kit | F1 confere | "
              "F2: ou | só mãos | só luvas | F2 confere |",
              "|---|---|---|---|---|---|---|---|---|"]
    conferidas = total = 0
    fmt = (lambda c: "—" if c is None else str(c))
    for rotulo, dados in instancias:
        f1 = [otimo(regra(n), dados, limite)
              for n in ("f1-aparelho-ou-kit", "f1-so-aparelho", "f1-so-kit")]
        f2 = [otimo(regra(n), dados, limite)
              for n in ("f2-maos-ou-luvas", "f2-so-maos", "f2-so-luvas")]
        ok1 = None if None in f1 else (f1[0] == f1[1] and f1[0] <= f1[2])
        ok2 = None if None in f2 else (f2[0] <= min(f2[1], f2[2]))
        for ok in (ok1, ok2):
            if ok is not None:
                total += 1
                conferidas += ok
        marca = (lambda ok: "—" if ok is None else ("sim" if ok else "**NÃO**"))
        linhas.append(f"| {rotulo} | {fmt(f1[0])} | {fmt(f1[1])} | {fmt(f1[2])} | {marca(ok1)} "
                      f"| {fmt(f2[0])} | {fmt(f2[1])} | {fmt(f2[2])} | {marca(ok2)} |")
    return linhas, conferidas, total


# ----------------------------------------------------------------------------
#  C. correcao do periodo e D. viabilidade
# ----------------------------------------------------------------------------

def visitados(resultado_turno: dict) -> set[str]:
    return {p["paciente"]["id"] for p in resultado_turno.get("paradas", [])
            if p["paciente"].get("id")}


def conferir_periodos(resultado: dict) -> tuple[bool, str]:
    """G1: gestante (p3) so de manha; G2: acamados (p6, p8) so a tarde."""
    turnos = {t["turno"]: visitados(t) for t in resultado.get("turnos", [])}
    proibidos = {"tarde": {"p3"}, "manha": {"p6", "p8"}}
    violacoes = [f"{p} na {t}" for t, ps in proibidos.items() for p in ps & turnos.get(t, set())]
    nao_alocados = [p["id"] for p in resultado.get("nao_alocados", [])]
    detalhe = (f"manhã: {', '.join(sorted(turnos.get('manha', [])))}; "
               f"tarde: {', '.join(sorted(turnos.get('tarde', [])))}"
               + (f"; sem alocação: {', '.join(nao_alocados)}" if nao_alocados else ""))
    return not violacoes, (detalhe if not violacoes else "violações: " + ", ".join(violacoes))


def tabela_viabilidade(pasta: Path) -> tuple[list[str], list[str]]:
    sete = juntar_em_arquivo(REGRAS, pasta, "r1-r7")
    r_f2 = juntar_em_arquivo([*REGRAS, regra("f2-maos-ou-luvas")], pasta, "r1-r7-f2")
    r_g = juntar_em_arquivo([*REGRAS, regra("g1-gestante-manha"), regra("g2-avental-tarde")],
                            pasta, "r1-r7-g1-g2")
    g = juntar_em_arquivo([regra("g1-gestante-manha"), regra("g2-avental-tarde")], pasta, "g1-g2")
    planilha = ["--dados", str(PLANILHA)]

    casos = [
        ("F2 sozinha, 1 turno", [str(regra("f2-maos-ou-luvas")), *planilha, "--sem-selecao"]),
        ("R1–R7, 1 turno (referência)", [str(sete), *planilha, "--sem-selecao"]),
        ("R1–R7 + F2, 1 turno", [str(r_f2), *planilha, "--sem-selecao"]),
        ("G1 + G2, dia (manhã e tarde)", [str(g), *planilha, *DIA]),
        ("R1–R7 + G1 + G2, dia", [str(r_g), *planilha, *DIA]),
    ]
    linhas = ["| Caso | Roteiro | Custo (min) | Tempo (s) | Busca |", "|---|---|---|---|---|"]
    periodos = []
    for rotulo, argv in casos:
        r, segundos = planejar(argv)
        if "turnos" in r:
            custos = " + ".join(str(t.get("custo_total", "—")) for t in r["turnos"])
            busca = "; ".join(t["busca"]["metodo"] for t in r["turnos"] if "busca" in t)
            ok, detalhe = conferir_periodos(r)
            periodos.append(f"| {rotulo} | {'sim' if ok else '**NÃO**'} | {detalhe} |")
        else:
            custos = str(r.get("custo_total", "—"))
            busca = (r["busca"]["metodo"] + (", ótimo" if r["busca"]["otimo"] else "")
                     if "busca" in r else r.get("falha", {}).get("tipo", "—"))
        situacao = "sim" if r["codigo"] == 0 else "não"
        linhas.append(f"| {rotulo} | {situacao} | {custos} | {segundos:.1f} | {busca} |")

    conflito, _ = planejar([str(regra("g-conflito")), *planilha, *DIA])
    mensagens = " ".join(conflito.get("falha", {}).get("mensagens", []))
    recusado = conflito["codigo"] != 0 and "incompat" in mensagens
    periodos.append(f"| Controle negativo: gestante de manhã e à tarde | "
                    f"{'recusado' if recusado else '**ACEITO**'} | {mensagens[:120]} |")
    return linhas, periodos


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="acs.py novos-modelos")
    parser.add_argument("--limite", type=float, default=120.0,
                        help="limite de cada busca ótima, em segundos (padrão 120)")
    args = parser.parse_args(argv)
    if not fastdownward.disponivel():
        print(f"Estas medições precisam do Fast Downward ({fastdownward.INSTALACAO}).",
              file=sys.stderr)
        return 1

    with tempfile.TemporaryDirectory() as temporaria:
        pasta = Path(temporaria)
        print("A. esforço...", file=sys.stderr)
        esforco = tabela_esforco()
        print("B. alternativa (buscas ótimas)...", file=sys.stderr)
        alternativa, conferidas, total = tabela_alternativa(args.limite)
        print("C/D. períodos e viabilidade...", file=sys.stderr)
        viabilidade, periodos = tabela_viabilidade(pasta)

    linhas = [
        "# Medições dos modelos de alternativa e de período",
        "",
        f"Gerado por `python acs.py novos-modelos` em {datetime.now():%Y-%m-%d %H:%M}, "
        f"Python {platform.python_version()}, {platform.system()} {platform.release()}, "
        "Fast Downward instalado. Regras em `exemplos/avaliacao/novos-modelos/`, todas sintéticas.",
        "",
        "## A. Esforço de cada regra",
        "",
        "Linhas de TOML (sem comentários) contra linhas do domínio PDDL que o compilador altera, "
        "medidas como na Tabela A de `exemplos/avaliacao/resultados.md`. Toda regra troca o nome "
        "do domínio (2 linhas); no período, é só isso: ele não muda ações nem predicados, porque "
        "atua na distribuição dos pacientes entre os turnos.",
        "",
        *esforco,
        "",
        "## B. Correção da alternativa (turno ótimo, em minutos)",
        "",
        "F1 confere quando \"aparelho ou kit\" custa o mesmo que \"só aparelho\" e não mais que "
        "\"só kit\" (o kit é sempre pior). F2 confere quando \"mãos ou luvas\" não custa mais que "
        "exigir só um dos dois. Busca ótima: Fast Downward com LM-cut, "
        f"limite de {args.limite:g} s; \"—\" quando a busca não terminou.",
        "",
        *alternativa,
        "",
        f"**{conferidas} de {total} comparações conferem.**",
        "",
        "## C. Correção do período",
        "",
        "Dia com dois turnos (08:00 e 13:00, 240 min cada), planilha de avaliação. G1 restringe a "
        "gestante (p3) à manhã; G2, os acamados (p6 e p8) à tarde.",
        "",
        "| Caso | Restrição respeitada | Detalhe |",
        "|---|---|---|",
        *periodos,
        "",
        "## D. Viabilidade",
        "",
        "Planilha de avaliação, 10 pacientes, estratégia `auto` (limite de 60 s por busca). "
        "No dia, os custos são os de cada turno.",
        "",
        *viabilidade,
    ]
    PASTA.mkdir(parents=True, exist_ok=True)
    (PASTA / "resultados.md").write_text("\n".join(linhas) + "\n", encoding="utf-8")
    print("\n".join(linhas))
    return 0


if __name__ == "__main__":
    sys.exit(main())
