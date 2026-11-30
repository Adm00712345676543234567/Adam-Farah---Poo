"""Contexto do State: a Cobranca nao tem if de situacao. Ela delega para o estado atual."""
from datetime import date

from .estados import EstadoCobranca, Pendente


class Cobranca:
    def __init__(self, cliente: str, valor: float, vencimento: date):
        self.cliente = cliente
        self.valor = valor
        self.vencimento = vencimento
        self._estado: EstadoCobranca = Pendente()   # privado: so muda por dentro

    # --- consulta ---
    @property
    def situacao(self) -> str:
        return self._estado.nome

    def dias_para_vencer(self, hoje: date) -> int:
        return (self.vencimento - hoje).days

    def valor_a_pagar(self) -> float:
        return self._estado.valor_a_pagar(self)

    # --- acoes (todas delegadas ao estado atual) ---
    def atualizar(self, hoje: date):
        self._estado.atualizar(self, hoje)

    def pagar(self, hoje: date):
        self._estado.pagar(self, hoje)

    def cancelar(self):
        self._estado.cancelar(self)

    def lembrete(self, hoje: date) -> str:
        return self._estado.lembrete(self, hoje)

    # --- uso interno dos estados ---
    def _mudar_para(self, novo_estado: EstadoCobranca):
        self._estado = novo_estado
