"""Leitura do arquivo .env com as variaveis do tradutor (chave, provedor, modelo).

O arquivo fica na pasta do projeto, ao lado do acs.py, e NAO vai para o git
(esta no .gitignore). Formato: uma variavel por linha, NOME=valor. Linhas em
branco e linhas que comecam com # sao ignoradas; aspas em volta do valor sao
retiradas. Uma variavel ja definida no terminal tem prioridade sobre o .env.
"""

from __future__ import annotations

import os
import re
import sys
from pathlib import Path

_NOME = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")


def ler(caminho: Path) -> dict[str, str]:
    """As variaveis do arquivo, sem aplica-las. Linhas malformadas viram aviso."""
    variaveis: dict[str, str] = {}
    # utf-8-sig: o Bloco de Notas do Windows pode gravar uma marca no inicio.
    for numero, linha in enumerate(caminho.read_text(encoding="utf-8-sig").splitlines(), 1):
        linha = linha.strip()
        if not linha or linha.startswith("#"):
            continue
        if linha.startswith("export "):
            linha = linha[len("export "):].lstrip()
        nome, igual, valor = linha.partition("=")
        nome, valor = nome.strip(), valor.strip()
        if not igual or not _NOME.fullmatch(nome):
            # Nao mostra o conteudo da linha: ela pode ter uma chave.
            print(f"Aviso: {caminho.name}, linha {numero}, ignorada (use NOME=valor).",
                  file=sys.stderr)
            continue
        if len(valor) >= 2 and valor[0] == valor[-1] and valor[0] in "\"'":
            valor = valor[1:-1]
        variaveis[nome] = valor
    return variaveis


def carregar(caminho: Path) -> list[str]:
    """Aplica o .env ao ambiente, sem sobrescrever o que ja existe.

    Devolve os NOMES das variaveis aplicadas (nunca os valores). Sem arquivo,
    nao faz nada.
    """
    if not caminho.is_file():
        return []
    aplicadas = []
    for nome, valor in ler(caminho).items():
        if nome not in os.environ:
            os.environ[nome] = valor
            aplicadas.append(nome)
    return aplicadas
