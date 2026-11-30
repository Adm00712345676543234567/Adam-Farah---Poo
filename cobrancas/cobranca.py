"""Contexto do State: a Cobranca nao tem if de situacao. Ela delega para o estado atual."""

# =============================================================================
# COMO LER ESTE ARQUIVO
#
# Aqui fica a classe Cobranca: ela representa UMA cobranca de um cliente
# (quem deve, quanto deve e ate quando).
#
# A ideia principal do trabalho (padrao State) esta aqui:
#   - a Cobranca NAO decide o que fazer em cada situacao;
#   - ela guarda em qual situacao esta (o "estado") e PASSA a tarefa para ele;
#   - as situacoes (Pendente, Atrasada, Paga...) estao no arquivo estados.py.
#
# Ordem sugerida de leitura: 1) __init__  2) as acoes (pagar, lembrete...)
#                            3) _mudar_para  4) depois abra o estados.py
# =============================================================================
from datetime import date

# Traz do arquivo estados.py as classes que a Cobranca usa.
# O ponto antes de "estados" quer dizer "o arquivo vizinho, na mesma pasta".
# Por isso este arquivo NAO funciona se rodado sozinho: rode o main.py.
from .estados import EstadoCobranca, Pendente


# CLASSE Cobranca  ->  no padrao State, ela e o "CONTEXTO" (o objeto que muda).
class Cobranca:
    # __init__ e o "construtor": roda uma vez, quando criamos uma cobranca nova.
    # Exemplo de uso:  Cobranca("Cliente A", 300.00, date(2026, 12, 11))
    def __init__(self, cliente: str, valor: float, vencimento: date):
        self.cliente = cliente          # quem deve
        self.valor = valor              # quanto deve (sem multa)
        self.vencimento = vencimento    # ate quando pode pagar

        # [ENCAPSULAMENTO] _estado guarda a situacao ATUAL da cobranca.
        # O "_" no comeco quer dizer: "uso interno, nao mexa daqui de fora".
        # So a propria cobranca e os estados trocam esse valor (via _mudar_para).
        # Toda cobranca nasce Pendente.
        self._estado: EstadoCobranca = Pendente()   # privado: so muda por dentro

    # --- consulta ---
    # Metodos que so PERGUNTAM alguma coisa, sem mudar nada.

    # @property deixa chamar "cobranca.situacao" sem parenteses, como se fosse um dado.
    @property
    def situacao(self) -> str:
        # Devolve o nome do estado atual, ex.: "Atrasada".
        return self._estado.nome

    def dias_para_vencer(self, hoje: date) -> int:
        # Subtrair duas datas da um intervalo; .days pega so os dias.
        # Positivo = ainda falta; 0 = vence hoje; negativo = ja venceu.
        return (self.vencimento - hoje).days

    def valor_a_pagar(self) -> float:
        # Quanto o cliente paga AGORA? Quem responde e o estado atual
        # (normalmente e o valor normal; na Atrasada, soma a multa).
        return self._estado.valor_a_pagar(self)

    # --- acoes (todas delegadas ao estado atual) ---
    # [STATE] Repare: cada metodo tem UMA linha e nenhum "if" de situacao.
    # A Cobranca so repassa ("delega") para o estado, que sabe o que fazer.
    # Passamos "self" para o estado conseguir ler os dados da cobranca
    # e, se precisar, trocar a situacao dela.

    # Confere a data de hoje e deixa o estado decidir se a cobranca muda de situacao.
    def atualizar(self, hoje: date):
        self._estado.atualizar(self, hoje)

    # Tenta pagar. O estado decide se pode (ex.: uma cobranca paga da erro).
    def pagar(self, hoje: date):
        self._estado.pagar(self, hoje)

    # Tenta cancelar. O estado decide se pode.
    def cancelar(self):
        self._estado.cancelar(self)

    # [POLIMORFISMO] A mesma chamada, "lembrete()", devolve mensagens diferentes
    # conforme o estado atual (cada estado escreve o seu texto).
    def lembrete(self, hoje: date) -> str:
        return self._estado.lembrete(self, hoje)

    # --- uso interno dos estados ---
    # Troca a situacao da cobranca. Quem chama este metodo sao os ESTADOS,
    # quando decidem que a cobranca mudou (ex.: Pendente chama
    # _mudar_para(Atrasada()) ao perceber que venceu).
    def _mudar_para(self, novo_estado: EstadoCobranca):
        self._estado = novo_estado
