# Sistema de Cobranças com POO + padrão State

Trabalho de Programação Orientada a Objetos. Os dados usados (clientes, valores, regras de multa) são **inventados**, só para demonstração.

## Problema
Uma cobrança muda de situação com o tempo: **pendente → vence em breve → atrasada → paga** (ou cancelada). Cada situação age de um jeito:

- que lembrete mandar ao cliente;
- quanto cobrar (atrasada tem multa);
- o que acontece ao pagar ou cancelar (cobrança paga não pode ser paga de novo nem cancelada).

Sem organização, isso vira uma sequência de `if situacao == ...` espalhada pelo código. Para criar uma situação nova, é preciso mexer em todos os `if`.

## Solução
Aplicar o **Design Pattern State**: cada situação vira uma classe com o seu comportamento. A `Cobranca` não decide nada: ela só **delega** para o estado em que está.

## Pilares de POO no código
| Pilar | Onde aparece |
|---|---|
| Abstração | `EstadoCobranca`: contrato comum (`atualizar`, `pagar`, `cancelar`, `lembrete`) |
| Encapsulamento | `Cobranca._estado` é privado e só muda por dentro, via `_mudar_para()` |
| Herança | `Pendente`, `VenceEmBreve`, `Atrasada`, `Paga` e `Cancelada` herdam de `EstadoCobranca` |
| Polimorfismo | `cobranca.lembrete(hoje)` devolve uma mensagem diferente conforme o estado atual |

## Diagrama de classes
```mermaid
classDiagram
    class Cobranca {
        -_estado: EstadoCobranca
        +cliente
        +valor
        +vencimento
        +situacao
        +atualizar(hoje)
        +pagar(hoje)
        +cancelar()
        +lembrete(hoje)
        +valor_a_pagar()
    }
    class EstadoCobranca {
        <<abstract>>
        +atualizar(cobranca, hoje)
        +pagar(cobranca, hoje)
        +cancelar(cobranca)
        +lembrete(cobranca, hoje)
    }
    class Pendente
    class VenceEmBreve
    class Atrasada
    class Paga
    class Cancelada
    Cobranca o-- EstadoCobranca
    EstadoCobranca <|-- Pendente
    EstadoCobranca <|-- VenceEmBreve
    EstadoCobranca <|-- Atrasada
    EstadoCobranca <|-- Paga
    EstadoCobranca <|-- Cancelada
```

## Diagrama de estados
```mermaid
stateDiagram-v2
    [*] --> Pendente
    Pendente --> VenceEmBreve: faltam 7 dias ou menos
    VenceEmBreve --> Atrasada: passou do vencimento
    Pendente --> Atrasada: passou do vencimento
    Pendente --> Paga: pagar
    VenceEmBreve --> Paga: pagar
    Atrasada --> Paga: pagar (com multa)
    Pendente --> Cancelada: cancelar
    VenceEmBreve --> Cancelada: cancelar
    Atrasada --> Cancelada: cancelar
    Paga --> [*]
    Cancelada --> [*]
```

## Como rodar
Precisa só do Python 3.9 ou mais novo. Não instala nada e não usa internet.

```bash
python main.py
```
Mostra 3 cenários: cliente que paga em dia, cliente que esquece de pagar (entra em atraso e paga multa) e tentativa de pagar duas vezes.

```bash
python -m unittest -v
```
Roda os testes automáticos.

## Estrutura
```
cobrancas/
  estados.py     ← o padrão State: EstadoCobranca e os 5 estados
  cobranca.py    ← Cobranca (contexto): delega para o estado atual
main.py          ← demonstração no terminal
test_cobrancas.py← testes
```

## Como estender
Situação nova (ex.: "Em negociação") = **uma classe nova** que herda de `EstadoCobranca`. A `Cobranca` e os outros estados não mudam.
