import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import triagem  # noqa: E402

EXEMPLO = Path(__file__).resolve().parent.parent / "exemplos" / "pedidos.csv"


class Triagem(unittest.TestCase):
    def test_exemplo_separa_validos_incompletos_e_repetidos(self):
        validos, incompletos, repetidos = triagem.triar(triagem.ler_pedidos(EXEMPLO))
        self.assertEqual([p["nome"] for p in validos], ["Bia Exemplo", "Caio Exemplo", "Duda Exemplo"])
        self.assertEqual(len(incompletos), 1)
        self.assertEqual(len(repetidos), 1)

    def test_pontos_ignoram_acento(self):
        pontos, motivos = triagem.pontuar({"mensagem": "Preço de uma AUTOMAÇÃO, é urgente"})
        self.assertEqual(pontos, 6)
        self.assertEqual(len(motivos), 3)

    def test_data_invalida_conta_como_incompleto(self):
        pedido = dict(data="ontem", nome="A", contato="a@example.com", negocio="", mensagem="oi")
        validos, incompletos, _ = triagem.triar([pedido])
        self.assertEqual((len(validos), len(incompletos)), (0, 1))

    def test_relatorio_nao_aceita_marcacao_vinda_do_csv(self):
        texto = triagem.limpar('<img src=x> [clique](http://example.com)\n# titulo | x')
        self.assertNotIn("<img", texto)
        self.assertNotIn("\n", texto)
        self.assertIn("\\[clique\\]", texto)

    def test_csv_sem_coluna_termina_com_erro(self):
        with tempfile.TemporaryDirectory() as pasta:
            entrada = Path(pasta) / "ruim.csv"
            entrada.write_text("nome\nA\n", encoding="utf-8")
            self.assertEqual(triagem.main([str(entrada), "-o", str(Path(pasta) / "r.md")]), 1)


if __name__ == "__main__":
    unittest.main()
