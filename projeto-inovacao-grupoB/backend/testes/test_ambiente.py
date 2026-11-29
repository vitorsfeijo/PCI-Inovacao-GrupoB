"""Testes da leitura do arquivo .env (backend/ambiente.py)."""

from __future__ import annotations

import io
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import ambiente

PROJETO = Path(__file__).resolve().parents[2]


def _arquivo(texto: str, bom: bool = False) -> Path:
    caminho = Path(tempfile.mkdtemp()) / ".env"
    caminho.write_text(texto, encoding="utf-8-sig" if bom else "utf-8")
    return caminho


class TestAmbiente(unittest.TestCase):
    def test_le_nomes_valores_aspas_comentarios_e_export(self):
        caminho = _arquivo('# comentario\n\nACS_LLM_PROVEDOR=gemini\n'
                           'ACS_LLM_MODELO = "gemini-3.5-flash-lite"\n'
                           "export GEMINI_API_KEY='abc=123'\nVAZIA=\n")
        self.assertEqual(ambiente.ler(caminho), {
            "ACS_LLM_PROVEDOR": "gemini", "ACS_LLM_MODELO": "gemini-3.5-flash-lite",
            "GEMINI_API_KEY": "abc=123", "VAZIA": ""})

    def test_aceita_marca_do_bloco_de_notas(self):
        self.assertEqual(ambiente.ler(_arquivo("A=1\n", bom=True)), {"A": "1"})

    def test_linha_malformada_avisa_sem_mostrar_o_conteudo(self):
        erro = io.StringIO()
        with mock.patch("sys.stderr", erro):
            variaveis = ambiente.ler(_arquivo("A=1\nsegredo-sem-igual\n2B=x\n"))
        self.assertEqual(variaveis, {"A": "1"})
        self.assertIn("linha 2", erro.getvalue())
        self.assertIn("linha 3", erro.getvalue())
        self.assertNotIn("segredo", erro.getvalue())

    def test_terminal_tem_prioridade_e_nao_devolve_valores(self):
        caminho = _arquivo("TESTE_ENV_A=do-arquivo\nTESTE_ENV_B=do-arquivo\n")
        with mock.patch.dict(os.environ, {"TESTE_ENV_A": "do-terminal"}):
            aplicadas = ambiente.carregar(caminho)
            self.assertEqual(os.environ["TESTE_ENV_A"], "do-terminal")
            self.assertEqual(os.environ["TESTE_ENV_B"], "do-arquivo")
        self.assertEqual(aplicadas, ["TESTE_ENV_B"])

    def test_sem_arquivo_nao_faz_nada(self):
        self.assertEqual(ambiente.carregar(Path(tempfile.mkdtemp()) / ".env"), [])

    def test_env_do_projeto_esta_no_gitignore(self):
        resultado = subprocess.run(["git", "check-ignore", "-q", str(PROJETO / ".env")],
                                   cwd=PROJETO, capture_output=True)
        if resultado.returncode == 128:  # fora de um repositorio git
            self.skipTest("git indisponível")
        self.assertEqual(resultado.returncode, 0, ".env não está ignorado pelo git")


if __name__ == "__main__":
    unittest.main()
