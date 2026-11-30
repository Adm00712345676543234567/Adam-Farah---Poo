"""PADRAO STATE: cada situacao da cobranca e uma classe com seu proprio comportamento."""
from abc import ABC, abstractmethod

MULTA = 0.02          # regra de exemplo: 2% de multa quando esta atrasada
DIAS_AVISO = 7        # regra de exemplo: "vence em breve" = faltam 7 dias ou menos


class EstadoCobranca(ABC):
    """Interface comum: toda situacao responde as mesmas perguntas."""
    nome = ""

    @abstractmethod
    def atualizar(self, cobranca, hoje):
        """Olha a data de hoje e decide se a cobranca muda de situacao."""

    @abstractmethod
    def pagar(self, cobranca, hoje):
        """O que acontece quando alguem tenta pagar."""

    @abstractmethod
    def cancelar(self, cobranca):
        """O que acontece quando alguem tenta cancelar."""

    @abstractmethod
    def lembrete(self, cobranca, hoje):
        """Mensagem que o sistema mandaria ao cliente nesta situacao."""

    def valor_a_pagar(self, cobranca):
        return cobranca.valor


class Pendente(EstadoCobranca):
    nome = "Pendente"

    def atualizar(self, cobranca, hoje):
        dias = cobranca.dias_para_vencer(hoje)
        if dias < 0:
            cobranca._mudar_para(Atrasada())
        elif dias <= DIAS_AVISO:
            cobranca._mudar_para(VenceEmBreve())

    def pagar(self, cobranca, hoje):
        cobranca._mudar_para(Paga(cobranca.valor, hoje))

    def cancelar(self, cobranca):
        cobranca._mudar_para(Cancelada())

    def lembrete(self, cobranca, hoje):
        return "Nenhum lembrete: ainda falta tempo."


class VenceEmBreve(EstadoCobranca):
    nome = "Vence em breve"

    def atualizar(self, cobranca, hoje):
        if cobranca.dias_para_vencer(hoje) < 0:
            cobranca._mudar_para(Atrasada())

    def pagar(self, cobranca, hoje):
        cobranca._mudar_para(Paga(cobranca.valor, hoje))

    def cancelar(self, cobranca):
        cobranca._mudar_para(Cancelada())

    def lembrete(self, cobranca, hoje):
        dias = cobranca.dias_para_vencer(hoje)
        quando = "hoje" if dias == 0 else f"em {dias} dia(s)"
        return f"Lembrete amigavel: sua cobranca de R$ {cobranca.valor:.2f} vence {quando}."


class Atrasada(EstadoCobranca):
    nome = "Atrasada"

    def atualizar(self, cobranca, hoje):
        pass  # so sai deste estado pagando ou cancelando

    def pagar(self, cobranca, hoje):
        cobranca._mudar_para(Paga(self.valor_a_pagar(cobranca), hoje))

    def cancelar(self, cobranca):
        cobranca._mudar_para(Cancelada())

    def valor_a_pagar(self, cobranca):
        return round(cobranca.valor * (1 + MULTA), 2)

    def lembrete(self, cobranca, hoje):
        atraso = -cobranca.dias_para_vencer(hoje)
        return (f"URGENTE: cobranca atrasada ha {atraso} dia(s). "
                f"Valor com multa: R$ {self.valor_a_pagar(cobranca):.2f}.")


class Paga(EstadoCobranca):
    nome = "Paga"

    def __init__(self, valor_pago, data_pagamento):
        self.valor_pago = valor_pago
        self.data_pagamento = data_pagamento

    def atualizar(self, cobranca, hoje):
        pass

    def pagar(self, cobranca, hoje):
        raise ValueError("Esta cobranca ja foi paga.")

    def cancelar(self, cobranca):
        raise ValueError("Cobranca paga nao pode ser cancelada.")

    def lembrete(self, cobranca, hoje):
        return "Nada a cobrar: ja esta paga."


class Cancelada(EstadoCobranca):
    nome = "Cancelada"

    def atualizar(self, cobranca, hoje):
        pass

    def pagar(self, cobranca, hoje):
        raise ValueError("Cobranca cancelada nao pode ser paga.")

    def cancelar(self, cobranca):
        raise ValueError("Esta cobranca ja esta cancelada.")

    def lembrete(self, cobranca, hoje):
        return "Nada a cobrar: foi cancelada."
