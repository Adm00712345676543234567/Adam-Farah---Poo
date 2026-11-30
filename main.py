"""Demonstracao no terminal (sem internet). Rode:  python main.py

Dados inventados. Acompanhamos uma cobranca dia a dia e vemos o estado mudar.
"""
# =============================================================================
# COMO LER ESTE ARQUIVO
# Este e o programa que voce RODA (python main.py). Ele nao tem regra de
# negocio: so cria cobrancas e "passa os dias" para mostrar os estados mudando.
# As regras de verdade estao em cobrancas/cobranca.py e cobrancas/estados.py.
# =============================================================================
from datetime import date, timedelta

from cobrancas.cobranca import Cobranca   # a classe que criamos (cobrancas/cobranca.py)

# Dia 1 da simulacao. Fixo (e nao a data real) para a demonstracao dar sempre o mesmo resultado.
HOJE = date(2026, 12, 1)


# Funcao so para deixar a saida bonita: imprime um titulo entre duas linhas de "=".
def linha(titulo):
    print("\n" + "=" * 62 + f"\n{titulo}\n" + "=" * 62)


# Simula os dias passando para UMA cobranca.
#   cobranca     -> o objeto Cobranca que vamos acompanhar
#   dias         -> quantos dias passam (o ultimo dia da simulacao)
#   pagar_no_dia -> em que dia o cliente paga (None = o cliente nunca paga)
def simular(cobranca, dias, pagar_no_dia=None):
    for d in range(dias + 1):                       # d = 0, 1, 2, ... ate "dias"
        dia = HOJE + timedelta(days=d)              # a data deste dia da simulacao
        anterior = cobranca.situacao                # guarda a situacao ANTES de atualizar
        cobranca.atualizar(dia)                     # [STATE] o estado atual decide se muda
        if pagar_no_dia is not None and d == pagar_no_dia:
            cobranca.pagar(dia)                     # o cliente paga neste dia
        # So imprime quando a situacao MUDOU (ou no primeiro dia),
        # para a saida mostrar apenas os momentos importantes.
        if cobranca.situacao != anterior or d == 0:
            print(f"{dia:%d/%m}  [{cobranca.situacao:<14}]  {cobranca.lembrete(dia)}")


# ---- Cenario 1: o cliente paga em dia ----
linha("Cenario 1: o cliente paga em dia")
c1 = Cobranca("Cliente Exemplo A", 300.00, HOJE + timedelta(days=10))   # vence daqui a 10 dias
simular(c1, dias=14, pagar_no_dia=8)                                      # paga no dia 8

# ---- Cenario 2: o cliente esquece de pagar ----
linha("Cenario 2: o cliente esquece de pagar")
c2 = Cobranca("Cliente Exemplo B", 300.00, HOJE + timedelta(days=10))   # tambem vence em 10 dias
simular(c2, dias=16)                                                      # nunca paga: o dia 16 ja passou do vencimento
print(f"\nValor original: R$ {c2.valor:.2f}  |  valor a pagar agora: R$ {c2.valor_a_pagar():.2f}")  # mostra a multa
c2.pagar(HOJE + timedelta(days=16))                                       # paga atrasado (com multa)
print(f"Depois de pagar: [{c2.situacao}]")

# ---- Cenario 3: tentar pagar duas vezes (o erro aqui e PROPOSITAL) ----
linha("Cenario 3: tentar pagar duas vezes")
try:
    c1.pagar(HOJE + timedelta(days=9))      # c1 ja foi paga no cenario 1, entao vai dar erro
except ValueError as erro:                  # o estado Paga lanca ValueError ao tentar pagar de novo
    print(f"Erro esperado -> {erro}")
