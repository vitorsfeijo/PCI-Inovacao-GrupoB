"""Testes do experimento H5 com um provedor simulado (sem rede nem chave)."""

from __future__ import annotations

import json
import tempfile
import tomllib
import unittest
from pathlib import Path
from unittest import mock

from compilador.regras import carregar_regras
from servidor import tradutor
from testes import traducao_llm
from testes.teste_usuario import comparar


def _blocos_do_gabarito(caso: dict) -> dict:
    with open((traducao_llm.CASOS.parent / caso["gabarito"]).resolve(), "rb") as f:
        return tomllib.load(f)


class TestCasos(unittest.TestCase):
    def test_casos_carregam_e_cobrem_todos_os_modelos(self):
        casos = traducao_llm.carregar_casos()
        self.assertEqual(len(casos), 12)
        self.assertEqual(len({c["id"] for c in casos}), 12)
        modelos = set()
        for caso in casos:
            modelos |= {m for m, blocos in _blocos_do_gabarito(caso).items() if blocos}
        self.assertEqual(modelos, {"recurso", "preparo", "consumo", "exigencia",
                                   "alternativa", "periodo"})

    def test_comparar_ignora_nomes_na_alternativa_e_no_periodo(self):
        gabarito = carregar_regras(str(traducao_llm.PASTA / "gabarito-alternativa.toml"))
        renomeada = Path(tempfile.mkdtemp()) / "renomeada.toml"
        renomeada.write_text(
            '[[preparo]]\nnome = "a"\nestado = "a-ok"\ncusto = 2\n\n'
            '[[preparo]]\nnome = "b"\nestado = "b-ok"\ncusto = 1\n\n'
            '[[alternativa]]\nnome = "x"\npreparos = ["b", "a"]\nantes_de = ["pressao"]\n',
            encoding="utf-8")
        self.assertEqual(comparar(carregar_regras(str(renomeada)), gabarito), [])

        periodo = carregar_regras(str(traducao_llm.PASTA / "gabarito-periodo.toml"))
        tarde = Path(tempfile.mkdtemp()) / "tarde.toml"
        tarde.write_text('[[periodo]]\nnome = "p"\nmarca = "gestante"\nturnos = ["tarde"]\n',
                         encoding="utf-8")
        self.assertTrue(comparar(carregar_regras(str(tarde)), periodo))


class TestExperimento(unittest.TestCase):
    def _rodar(self, resposta_para):
        """Roda o experimento com o provedor simulado e devolve os registros."""
        pasta = Path(tempfile.mkdtemp())
        casos = {c["descricao"]: c for c in traducao_llm.carregar_casos()}

        def falso(contexto):
            return resposta_para(casos[contexto["descricao"]])

        with mock.patch.object(tradutor, "consultar_modelo", side_effect=falso), \
                mock.patch("sys.stdout"), mock.patch("sys.stderr"):
            codigo = traducao_llm.main(["--repeticoes", "2", "--pausa", "0", "--saida", str(pasta)])
        self.assertEqual(codigo, 0)
        registros = [json.loads(l) for l in
                     (pasta / "respostas.jsonl").read_text(encoding="utf-8").splitlines()]
        return registros, (pasta / "resultados.md").read_text(encoding="utf-8")

    def test_gabarito_devolvido_pelo_provedor_e_sempre_correto(self):
        registros, resultados = self._rodar(
            lambda caso: {"status": "candidata", "regras": _blocos_do_gabarito(caso)})
        self.assertEqual(len(registros), 24)
        self.assertTrue(all(r["desfecho"] == "correta" for r in registros),
                        [r for r in registros if r["desfecho"] != "correta"])
        self.assertIn("24 de 24 chamadas corretas (100%)", resultados)

    def test_desfechos_errados_sao_contados(self):
        def resposta(caso):
            if caso["id"] == "r1":  # capacidade errada: passa na validacao, difere do gabarito
                blocos = _blocos_do_gabarito(caso)
                blocos["recurso"][0]["capacidade"] = 5
                return {"status": "candidata", "regras": blocos}
            if caso["id"] == "r2":
                return {"status": "precisa_esclarecimento", "mensagem": "Quantos sachês?"}
            return {"status": "candidata", "regras": _blocos_do_gabarito(caso)}

        registros, resultados = self._rodar(resposta)
        por_caso = {r["caso"]: r["desfecho"] for r in registros}
        self.assertEqual(por_caso["r1"], "diferente")
        self.assertEqual(por_caso["r2"], "esclarecimento")
        self.assertIn("20 de 24 chamadas corretas", resultados)
        self.assertIn("capacidade: esperado 4, escrito 5", resultados)


if __name__ == "__main__":
    unittest.main()
