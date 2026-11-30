import unittest
from datetime import date, timedelta

from cobrancas.cobranca import Cobranca

HOJE = date(2026, 12, 1)


class TesteCobranca(unittest.TestCase):
    def nova(self, dias):
        return Cobranca("Teste", 100.0, HOJE + timedelta(days=dias))

    def test_comeca_pendente(self):
        self.assertEqual(self.nova(30).situacao, "Pendente")

    def test_vence_em_breve(self):
        c = self.nova(5)
        c.atualizar(HOJE)
        self.assertEqual(c.situacao, "Vence em breve")

    def test_fica_atrasada_com_multa(self):
        c = self.nova(-3)
        c.atualizar(HOJE)
        self.assertEqual(c.situacao, "Atrasada")
        self.assertEqual(c.valor_a_pagar(), 102.0)

    def test_pagar_e_nao_pagar_duas_vezes(self):
        c = self.nova(5)
        c.pagar(HOJE)
        self.assertEqual(c.situacao, "Paga")
        with self.assertRaises(ValueError):
            c.pagar(HOJE)

    def test_paga_nao_cancela(self):
        c = self.nova(5)
        c.pagar(HOJE)
        with self.assertRaises(ValueError):
            c.cancelar()

    def test_cancelada_nao_vira_atrasada(self):
        c = self.nova(-10)
        c.cancelar()
        c.atualizar(HOJE)
        self.assertEqual(c.situacao, "Cancelada")


if __name__ == "__main__":
    unittest.main()
