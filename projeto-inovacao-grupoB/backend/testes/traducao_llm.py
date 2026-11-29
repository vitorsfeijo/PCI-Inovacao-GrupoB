"""
Experimento da hipotese H5: traducao de regras por modelo de linguagem.

    python3 acs.py traducao [--repeticoes 3] [--casos t1 r4 ...] [--pausa 4]

Para cada caso de exemplos/avaliacao/traducao/casos.toml, envia a descricao
em portugues ao tradutor da interface web (servidor/tradutor.py), com as
mesmas instrucoes e a mesma validacao, e compara a regra sugerida com o
gabarito IGNORANDO nomes e textos (testes/teste_usuario.py, comparar).
Cada caso roda varias vezes, porque o modelo pode responder diferente a cada
chamada.

O provedor e o modelo vem das mesmas variaveis de ambiente da interface
(ACS_LLM_PROVEDOR, ACS_LLM_MODELO e a chave do provedor; veja o HOWTORUN).
O script nunca grava a chave. Grava:

    exemplos/avaliacao/traducao/resultados.md     tabela por caso e total
    exemplos/avaliacao/traducao/respostas.jsonl   cada resposta, para auditoria
"""

from __future__ import annotations

import argparse
import json
import os
import platform
import sys
import time
import tomllib
from datetime import datetime
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

from compilador.regras import ErroRegra, carregar_regras, ler_regras  # noqa: E402
from servidor import tradutor  # noqa: E402
from testes.teste_usuario import comparar  # noqa: E402

PASTA = RAIZ.parent / "exemplos" / "avaliacao" / "traducao"
CASOS = PASTA / "casos.toml"

# Desfechos possiveis de uma chamada, na ordem em que aparecem na tabela.
DESFECHOS = ("correta", "diferente", "invalida", "esclarecimento", "nao_suportada", "indisponivel")


def carregar_casos(arquivo: Path = CASOS) -> list[dict]:
    with open(arquivo, "rb") as f:
        casos = tomllib.load(f)["caso"]
    for caso in casos:
        caso["gabarito_regras"] = carregar_regras(str((arquivo.parent / caso["gabarito"]).resolve()))
    return casos


def avaliar(caso: dict) -> dict:
    """Uma chamada ao tradutor: desfecho, diferencas para o gabarito e tempo."""
    inicio = time.perf_counter()
    resposta = tradutor.traduzir({"descricao": caso["descricao"], "regras": {}})
    segundos = time.perf_counter() - inicio
    status = resposta["status"]
    registro = {"caso": caso["id"], "segundos": round(segundos, 2), "status": status}
    if status == "candidata":
        try:
            sugerida = ler_regras(resposta["regras"])
        except ErroRegra as erro:  # nao deveria acontecer: o tradutor ja validou
            registro.update(desfecho="invalida", problemas=[str(erro)])
            return registro
        difs = comparar(sugerida, caso["gabarito_regras"])
        registro.update(desfecho="correta" if not difs else "diferente",
                        diferencas=difs, regras=resposta["regras"])
    elif status == "invalida":
        registro.update(desfecho="invalida", problemas=resposta.get("problemas", []))
    elif status == "precisa_esclarecimento":
        registro.update(desfecho="esclarecimento", mensagem=resposta.get("mensagem"))
    else:  # nao_suportada ou indisponivel
        registro.update(desfecho=status, mensagem=resposta.get("mensagem"))
    return registro


def tabela(casos: list[dict], registros: list[dict], repeticoes: int) -> list[str]:
    linhas = ["| Caso | Corretas | Diferentes | Inválidas | Esclarecimento | Não suportada "
              "| Tempo médio (s) |",
              "|---|---|---|---|---|---|---|"]
    for caso in casos:
        do_caso = [r for r in registros if r["caso"] == caso["id"]]
        conta = {d: sum(r["desfecho"] == d for r in do_caso) for d in DESFECHOS}
        tempo = sum(r["segundos"] for r in do_caso) / len(do_caso) if do_caso else 0
        linhas.append(f"| {caso['id']} | {conta['correta']}/{repeticoes} | {conta['diferente']} "
                      f"| {conta['invalida']} | {conta['esclarecimento']} "
                      f"| {conta['nao_suportada']} | {tempo:.1f} |")
    return linhas


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="acs.py traducao")
    parser.add_argument("--repeticoes", type=int, default=3,
                        help="chamadas por caso (padrão 3)")
    parser.add_argument("--casos", nargs="*", help="só estes casos (ex.: t1 r4 f)")
    parser.add_argument("--pausa", type=float, default=4.0,
                        help="segundos entre chamadas, para respeitar o limite da API (padrão 4)")
    parser.add_argument("--saida", default=str(PASTA),
                        help="pasta dos resultados (padrão: exemplos/avaliacao/traducao)")
    args = parser.parse_args(argv)

    casos = carregar_casos()
    if args.casos:
        desconhecidos = set(args.casos) - {c["id"] for c in casos}
        if desconhecidos:
            parser.error(f"casos desconhecidos: {', '.join(sorted(desconhecidos))}")
        casos = [c for c in casos if c["id"] in args.casos]

    provedor = os.environ.get("ACS_LLM_PROVEDOR", "").strip() or "chat-completions"
    modelo = os.environ.get("ACS_LLM_MODELO", "").strip() or "(padrão do provedor)"
    print(f"Provedor: {provedor} | modelo: {modelo} | {len(casos)} casos x {args.repeticoes}",
          file=sys.stderr)

    registros = []
    for caso in casos:
        for i in range(args.repeticoes):
            if registros and args.pausa > 0:
                time.sleep(args.pausa)
            registro = avaliar(caso)
            registro["repeticao"] = i + 1
            registros.append(registro)
            print(f"  {caso['id']} #{i + 1}: {registro['desfecho']} ({registro['segundos']:.1f} s)",
                  file=sys.stderr)
            if registro["desfecho"] == "indisponivel" and len(registros) == 1:
                print(f"O tradutor não está disponível: {registro.get('mensagem')}", file=sys.stderr)
                return 1

    pasta = Path(args.saida)
    pasta.mkdir(parents=True, exist_ok=True)
    with open(pasta / "respostas.jsonl", "w", encoding="utf-8") as f:
        for registro in registros:
            f.write(json.dumps(registro, ensure_ascii=False) + "\n")

    total = len(registros)
    corretas = sum(r["desfecho"] == "correta" for r in registros)
    validas = sum(r["desfecho"] in ("correta", "diferente") for r in registros)
    casos_sempre_certos = sum(
        all(r["desfecho"] == "correta" for r in registros if r["caso"] == c["id"]) for c in casos)
    linhas = [
        "# Resultados da tradução por modelo de linguagem (hipótese H5)",
        "",
        f"Gerado por `python acs.py traducao` em {datetime.now():%Y-%m-%d %H:%M}, "
        f"Python {platform.python_version()}. Provedor `{provedor}`, modelo `{modelo}`. "
        f"{len(casos)} casos, {args.repeticoes} chamadas por caso.",
        "",
        "Correta: a regra sugerida passou na validação e coincide com o gabarito, "
        "desconsiderando nomes e textos. Diferente: passou na validação, mas difere do "
        "gabarito. Inválida: não passou na validação. Esclarecimento: o modelo pediu mais "
        "dados. Não suportada: o modelo disse que o catálogo não representa a regra.",
        "",
        *tabela(casos, registros, args.repeticoes),
        "",
        f"**Total:** {corretas} de {total} chamadas corretas ({100 * corretas / total:.0f}%); "
        f"{validas} de {total} passaram na validação ({100 * validas / total:.0f}%); "
        f"{casos_sempre_certos} de {len(casos)} casos corretos em todas as chamadas.",
        "",
        "## Diferenças encontradas",
        "",
    ]
    for r in registros:
        if r["desfecho"] == "correta":
            continue
        detalhe = r.get("diferencas") or r.get("problemas") or [r.get("mensagem") or ""]
        linhas.append(f"- **{r['caso']} #{r['repeticao']}** ({r['desfecho']}): "
                      + "; ".join(str(d) for d in detalhe))
    if corretas == total:
        linhas.append("Nenhuma.")
    (pasta / "resultados.md").write_text("\n".join(linhas) + "\n", encoding="utf-8")
    print("\n".join(linhas))
    return 0


if __name__ == "__main__":
    sys.exit(main())
