"""Testes das regras e do esforco do experimento dos modelos de alternativa e periodo."""

from __future__ import annotations

import unittest

from compilador.regras import carregar_regras
from testes import novos_modelos
from testes.medicoes import REGRAS, juntar


class TestNovosModelos(unittest.TestCase):
    def test_regras_carregam(self):
        arquivos = sorted(novos_modelos.PASTA.glob("*.toml"))
        self.assertEqual(len(arquivos), 9)
        for arquivo in arquivos:
            carregar_regras(str(arquivo))

    def test_regras_combinam_com_r1_a_r7(self):
        # Nomes repetidos entre as regras novas e R1-R7 quebrariam a parte D.
        for nomes in (["f1-aparelho-ou-kit"], ["f2-maos-ou-luvas"],
                      ["g1-gestante-manha", "g2-avental-tarde"]):
            juntar([*REGRAS, *(novos_modelos.regra(n) for n in nomes)])

    def test_esforco_do_periodo_so_muda_o_nome_do_dominio(self):
        linhas = {l.split("|")[1].strip(): l.split("|")[4].strip()
                  for l in novos_modelos.tabela_esforco()[2:]}
        self.assertEqual(linhas["g1-gestante-manha"], "2")
        self.assertEqual(linhas["g2-avental-tarde"], "2")
        self.assertGreater(int(linhas["f1-aparelho-ou-kit"]), 2)


if __name__ == "__main__":
    unittest.main()
