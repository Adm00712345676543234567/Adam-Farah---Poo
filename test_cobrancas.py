import unittest
from datetime import date, timedelta

from cobrancas.cobranca import Cobranca

HOJE = date(2026, 12, 1)


# Cada metodo que comeca com "test_" e um teste: ele monta uma situacao e confere o resultado esperado.
# assertEqual(a, b) falha se a e b forem diferentes. Rode com: python -m unittest -v
class TesteCobranca(unittest.TestCase):
    # Funcao auxiliar: cria uma cobranca de R$ 100 que vence daqui a "dias" dias (negativo = ja venceu).
    def nova(self, dias):
        return Cobranca("Teste", 100.0, HOJE + timedelta(days=dias))

    # Toda cobranca nova nasce Pendente.
    def test_comeca_pendente(self):
        self.assertEqual(self.nova(30).situacao, "Pendente")

    # Faltando 5 dias (7 ou menos), atualizar() muda para "Vence em breve".
    def test_vence_em_breve(self):
        c = self.nova(5)
        c.atualizar(HOJE)
        self.assertEqual(c.situacao, "Vence em breve")

    # Vencida ha 3 dias vira Atrasada, e o valor a pagar sobe de 100 para 102 (multa de 2%).
    def test_fica_atrasada_com_multa(self):
        c = self.nova(-3)
        c.atualizar(HOJE)
        self.assertEqual(c.situacao, "Atrasada")
        self.assertEqual(c.valor_a_pagar(), 102.0)

    # Pagar funciona uma vez; a segunda tentativa deve dar erro (ValueError).
    def test_pagar_e_nao_pagar_duas_vezes(self):
        c = self.nova(5)
        c.pagar(HOJE)
        self.assertEqual(c.situacao, "Paga")
        with self.assertRaises(ValueError):
            c.pagar(HOJE)

    # Uma cobranca ja paga nao pode ser cancelada.
    def test_paga_nao_cancela(self):
        c = self.nova(5)
        c.pagar(HOJE)
        with self.assertRaises(ValueError):
            c.cancelar()

    # Cancelada continua cancelada, mesmo que a data de vencimento ja tenha passado.
    def test_cancelada_nao_vira_atrasada(self):
        c = self.nova(-10)
        c.cancelar()
        c.atualizar(HOJE)
        self.assertEqual(c.situacao, "Cancelada")


if __name__ == "__main__":
    unittest.main()
