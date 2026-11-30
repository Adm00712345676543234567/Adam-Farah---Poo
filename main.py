"""Demonstracao no terminal (sem internet). Rode:  python main.py

Dados inventados. Acompanhamos uma cobranca dia a dia e vemos o estado mudar.
"""
from datetime import date, timedelta

from cobrancas.cobranca import Cobranca

HOJE = date(2026, 12, 1)


def linha(titulo):
    print("\n" + "=" * 62 + f"\n{titulo}\n" + "=" * 62)


def simular(cobranca, dias, pagar_no_dia=None):
    for d in range(dias + 1):
        dia = HOJE + timedelta(days=d)
        anterior = cobranca.situacao
        cobranca.atualizar(dia)
        if pagar_no_dia is not None and d == pagar_no_dia:
            cobranca.pagar(dia)
        if cobranca.situacao != anterior or d == 0:
            print(f"{dia:%d/%m}  [{cobranca.situacao:<14}]  {cobranca.lembrete(dia)}")


linha("Cenario 1: o cliente paga em dia")
c1 = Cobranca("Cliente Exemplo A", 300.00, HOJE + timedelta(days=10))
simular(c1, dias=14, pagar_no_dia=8)

linha("Cenario 2: o cliente esquece de pagar")
c2 = Cobranca("Cliente Exemplo B", 300.00, HOJE + timedelta(days=10))
simular(c2, dias=16)
print(f"\nValor original: R$ {c2.valor:.2f}  |  valor a pagar agora: R$ {c2.valor_a_pagar():.2f}")
c2.pagar(HOJE + timedelta(days=16))
print(f"Depois de pagar: [{c2.situacao}]")

linha("Cenario 3: tentar pagar duas vezes")
try:
    c1.pagar(HOJE + timedelta(days=9))
except ValueError as erro:
    print(f"Erro esperado -> {erro}")
