"""PADRAO STATE: cada situacao da cobranca e uma classe com seu proprio comportamento."""

# =============================================================================
# COMO LER ESTE ARQUIVO
#
# Aqui ficam as SITUACOES (estados) em que uma cobranca pode estar:
#   Pendente -> VenceEmBreve -> Atrasada -> Paga   (e Cancelada)
#
# Cada situacao e uma classe que sabe responder a 4 perguntas:
#   atualizar()  -> "com a data de hoje, eu mudo de situacao?"
#   pagar()      -> "o que acontece se alguem pagar agora?"
#   cancelar()   -> "o que acontece se alguem cancelar agora?"
#   lembrete()   -> "que mensagem mando ao cliente nesta situacao?"
#
# A classe EstadoCobranca (abaixo) define essas 4 perguntas.
# As outras 5 classes respondem cada uma do seu jeito.
# =============================================================================
from abc import ABC, abstractmethod

# Regras de exemplo. Podem ser mudadas aqui, sem mexer no resto do codigo.
MULTA = 0.02          # regra de exemplo: 2% de multa quando esta atrasada
DIAS_AVISO = 7        # regra de exemplo: "vence em breve" = faltam 7 dias ou menos


# [ABSTRACAO] EstadoCobranca e o "contrato": diz O QUE todo estado precisa saber
# fazer, sem dizer COMO. Ela herda de ABC, o que a torna uma classe "abstrata":
# ninguem cria um objeto dela diretamente, so das classes que herdam dela.
class EstadoCobranca(ABC):
    """Interface comum: toda situacao responde as mesmas perguntas."""
    nome = ""   # cada estado preenche com o seu nome (ex.: "Atrasada")

    # @abstractmethod = "toda classe filha e OBRIGADA a escrever este metodo".
    # Se uma filha esquecer, o Python nem deixa criar o objeto.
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

    # Este metodo NAO e abstrato: ja vem pronto (o valor normal, sem multa).
    # So a Atrasada vai trocar isso (veja la). As outras aproveitam este.
    def valor_a_pagar(self, cobranca):
        return cobranca.valor


# -----------------------------------------------------------------------------
# ESTADO 1: Pendente  (ainda falta bastante tempo para vencer)
# [HERANCA] (EstadoCobranca) = "Pendente e um tipo de EstadoCobranca":
# ela herda o contrato e o valor_a_pagar pronto, e escreve o resto.
# -----------------------------------------------------------------------------
class Pendente(EstadoCobranca):
    nome = "Pendente"

    # Aqui esta a logica de MUDANCA de situacao desta classe.
    def atualizar(self, cobranca, hoje):
        dias = cobranca.dias_para_vencer(hoje)    # quantos dias faltam
        if dias < 0:
            # Ja passou do vencimento: vira Atrasada.
            # O estado pede para a COBRANCA trocar a situacao dela.
            cobranca._mudar_para(Atrasada())
        elif dias <= DIAS_AVISO:
            # Faltam 7 dias ou menos: vira VenceEmBreve.
            cobranca._mudar_para(VenceEmBreve())

    # Pagar uma pendente: vira Paga, guardando o valor e a data do pagamento.
    def pagar(self, cobranca, hoje):
        cobranca._mudar_para(Paga(cobranca.valor, hoje))

    # Cancelar uma pendente: vira Cancelada.
    def cancelar(self, cobranca):
        cobranca._mudar_para(Cancelada())

    # Ainda falta tempo, entao nao ha o que lembrar.
    def lembrete(self, cobranca, hoje):
        return "Nenhum lembrete: ainda falta tempo."


# -----------------------------------------------------------------------------
# ESTADO 2: VenceEmBreve  (faltam 7 dias ou menos)
# E o estado que serve para AVISAR o cliente antes de atrasar.
# -----------------------------------------------------------------------------
class VenceEmBreve(EstadoCobranca):
    nome = "Vence em breve"

    # So uma mudanca possivel por tempo: se passar do vencimento, vira Atrasada.
    def atualizar(self, cobranca, hoje):
        if cobranca.dias_para_vencer(hoje) < 0:
            cobranca._mudar_para(Atrasada())

    # Pagar e cancelar funcionam igual a Pendente.
    def pagar(self, cobranca, hoje):
        cobranca._mudar_para(Paga(cobranca.valor, hoje))

    def cancelar(self, cobranca):
        cobranca._mudar_para(Cancelada())

    # [POLIMORFISMO] Mesmo metodo "lembrete", mensagem diferente da Pendente:
    # aqui avisamos quantos dias faltam (ou "hoje", se for o ultimo dia).
    def lembrete(self, cobranca, hoje):
        dias = cobranca.dias_para_vencer(hoje)
        quando = "hoje" if dias == 0 else f"em {dias} dia(s)"
        return f"Lembrete amigavel: sua cobranca de R$ {cobranca.valor:.2f} vence {quando}."


# -----------------------------------------------------------------------------
# ESTADO 3: Atrasada  (passou do vencimento e ainda nao foi paga)
# E o unico estado que MUDA O VALOR: soma a multa.
# -----------------------------------------------------------------------------
class Atrasada(EstadoCobranca):
    nome = "Atrasada"

    # "pass" = nao faz nada. Atrasada nao muda sozinha com o tempo:
    # so sai daqui se alguem pagar ou cancelar.
    def atualizar(self, cobranca, hoje):
        pass  # so sai deste estado pagando ou cancelando

    # Ao pagar, a Paga ja nasce com o valor COM multa (valor_a_pagar, logo abaixo).
    def pagar(self, cobranca, hoje):
        cobranca._mudar_para(Paga(self.valor_a_pagar(cobranca), hoje))

    def cancelar(self, cobranca):
        cobranca._mudar_para(Cancelada())

    # [SOBRESCRITA] A classe-mae tem um valor_a_pagar pronto (sem multa).
    # Aqui a Atrasada o SUBSTITUI por um proprio: valor + 2% de multa.
    # Ex.: 300 * (1 + 0.02) = 306.0   (round(..., 2) arredonda para 2 casas)
    def valor_a_pagar(self, cobranca):
        return round(cobranca.valor * (1 + MULTA), 2)

    # Lembrete urgente: mostra ha quantos dias esta atrasada e o valor com multa.
    # (dias_para_vencer e negativo quando venceu; o "-" na frente vira positivo.)
    def lembrete(self, cobranca, hoje):
        atraso = -cobranca.dias_para_vencer(hoje)
        return (f"URGENTE: cobranca atrasada ha {atraso} dia(s). "
                f"Valor com multa: R$ {self.valor_a_pagar(cobranca):.2f}.")


# -----------------------------------------------------------------------------
# ESTADO 4: Paga  (estado FINAL: depois de paga, nao muda mais)
# -----------------------------------------------------------------------------
class Paga(EstadoCobranca):
    nome = "Paga"

    # Esta classe tem construtor porque precisa GUARDAR dados do pagamento:
    # quanto foi pago (pode incluir multa) e em que dia.
    def __init__(self, valor_pago, data_pagamento):
        self.valor_pago = valor_pago
        self.data_pagamento = data_pagamento

    def atualizar(self, cobranca, hoje):
        pass    # ja foi paga: o tempo passando nao muda nada

    # "raise ValueError" = parar e avisar que a operacao nao faz sentido.
    # E assim que o sistema impede pagar duas vezes.
    def pagar(self, cobranca, hoje):
        raise ValueError("Esta cobranca ja foi paga.")

    def cancelar(self, cobranca):
        raise ValueError("Cobranca paga nao pode ser cancelada.")

    def lembrete(self, cobranca, hoje):
        return "Nada a cobrar: ja esta paga."


# -----------------------------------------------------------------------------
# ESTADO 5: Cancelada  (estado FINAL, igual a Paga: nao muda mais)
# -----------------------------------------------------------------------------
class Cancelada(EstadoCobranca):
    nome = "Cancelada"

    def atualizar(self, cobranca, hoje):
        pass    # cancelada continua cancelada, mesmo depois de vencer

    def pagar(self, cobranca, hoje):
        raise ValueError("Cobranca cancelada nao pode ser paga.")

    def cancelar(self, cobranca):
        raise ValueError("Esta cobranca ja esta cancelada.")

    def lembrete(self, cobranca, hoje):
        return "Nada a cobrar: foi cancelada."
