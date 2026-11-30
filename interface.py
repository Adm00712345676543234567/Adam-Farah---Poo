"""Interface basica do sistema de cobrancas.

Rode:  python interface.py
Abre no navegador (http://localhost:8000). Usa as classes de verdade (Cobranca + estados).
Nao precisa instalar nada. Os dados sao de exemplo e ficam so na memoria.
"""
import json
import webbrowser
from datetime import date, datetime, timedelta
from http.server import BaseHTTPRequestHandler, HTTPServer

from cobrancas.cobranca import Cobranca

PORTA = 8000   # a tela abre em http://localhost:8000

# ---- "banco de dados" na memoria (dados inventados) ----
# "hoje" e a data SIMULADA (os botoes +1/+7/+30 dias mexem nela);
# "cobrancas" e a lista de objetos Cobranca. Ao fechar o programa, tudo some.
estado = {"hoje": date.today(), "cobrancas": []}


# Cria 3 cobrancas de exemplo ao iniciar (uma longe, uma perto de vencer, uma ja vencida).
def semente():
    hoje = estado["hoje"]
    for nome, valor, dias in [("Cliente Exemplo A", 300.00, 10),
                              ("Cliente Exemplo B", 150.00, 3),
                              ("Cliente Exemplo C", 500.00, -5)]:
        estado["cobrancas"].append(Cobranca(nome, valor, hoje + timedelta(days=dias)))


# Pede para CADA cobranca conferir a data de hoje. Quem decide se muda de estado e o estado dela.
def atualizar_todas():
    for c in estado["cobrancas"]:
        c.atualizar(estado["hoje"])


# Transforma uma Cobranca em um dicionario simples, para a pagina conseguir mostrar.
# Repare: os dados (situacao, valor_a_pagar, lembrete) vem dos metodos das classes.
def como_dict(i, c):
    hoje = estado["hoje"]
    return {
        "id": i, "cliente": c.cliente, "valor": c.valor,
        "vencimento": c.vencimento.strftime("%d/%m/%Y"),
        "situacao": c.situacao, "valor_a_pagar": c.valor_a_pagar(),
        "lembrete": c.lembrete(hoje),
    }


# Monta o "retrato" atual de tudo, que a pagina pede para desenhar a tabela.
def snapshot():
    atualizar_todas()
    return {"hoje": estado["hoje"].strftime("%d/%m/%Y"),
            "cobrancas": [como_dict(i, c) for i, c in enumerate(estado["cobrancas"])]}


# ---- acoes (cada uma so chama os metodos das suas classes) ----
# A tela NAO tem regra propria: cada botao chama um metodo da Cobranca.
# Botao "Adicionar": valida o que foi digitado e cria uma Cobranca nova.
def criar(dados):
    cliente = str(dados.get("cliente", "")).strip()
    if not cliente:
        raise ValueError("Informe o nome do cliente.")
    try:
        valor = float(str(dados.get("valor", "")).replace(",", "."))
    except ValueError:
        raise ValueError("Valor invalido.")
    if valor <= 0:
        raise ValueError("O valor precisa ser maior que zero.")
    try:
        venc = datetime.strptime(str(dados.get("vencimento", "")), "%Y-%m-%d").date()
    except ValueError:
        raise ValueError("Data de vencimento invalida.")
    estado["cobrancas"].append(Cobranca(cliente[:60], valor, venc))


# Acha a cobranca pelo numero (id) que a pagina mandou; da erro se nao existir.
def _pegar(dados):
    i = int(dados.get("id", -1))
    if not 0 <= i < len(estado["cobrancas"]):
        raise ValueError("Cobranca nao encontrada.")
    return estado["cobrancas"][i]


# Botao "Pagar": so chama cobranca.pagar(). O estado decide se pode (e aplica a multa).
def pagar(dados):
    _pegar(dados).pagar(estado["hoje"])


# Botao "Cancelar": so chama cobranca.cancelar().
def cancelar(dados):
    _pegar(dados).cancelar()


# Botoes "+1 dia / +7 dias / +30 dias": avancam a data simulada.
def avancar(dados):
    dias = int(dados.get("dias", 0))
    if not 0 < dias <= 365:
        raise ValueError("Dias invalidos.")
    estado["hoje"] += timedelta(days=dias)


# Liga cada endereco que a pagina chama a funcao certa acima.
ACOES = {"/api/criar": criar, "/api/pagar": pagar, "/api/cancelar": cancelar, "/api/avancar": avancar}

PAGINA = """<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Cobrancas</title>
<style>
body{font-family:Arial,sans-serif;margin:0;background:#f4f6fb;color:#111}
header{background:#2450d6;color:#fff;padding:14px 22px;display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px}
header h1{margin:0;font-size:1.2rem}
main{max-width:980px;margin:18px auto;padding:0 14px}
.box{background:#fff;border:1px solid #d6defa;border-radius:10px;padding:14px;margin-bottom:16px}
h2{margin:0 0 10px;font-size:1rem}
form{display:flex;gap:8px;flex-wrap:wrap}
input{padding:8px;border:1px solid #bbb;border-radius:6px;font-size:.95rem}
button{padding:8px 12px;border:0;border-radius:6px;background:#2450d6;color:#fff;cursor:pointer;font-size:.9rem}
button.sec{background:#fff;color:#2450d6;border:1px solid #2450d6}
button.red{background:#c0392b}
button:disabled{opacity:.35;cursor:default}
table{width:100%;border-collapse:collapse;font-size:.92rem}
th,td{text-align:left;padding:8px;border-bottom:1px solid #e4e8f5;vertical-align:top}
th{background:#eef2ff}
.tag{display:inline-block;padding:2px 8px;border-radius:10px;font-size:.8rem;font-weight:bold;color:#fff}
.pendente{background:#6b7280}.venceembreve{background:#d98e04}.atrasada{background:#c0392b}.paga{background:#1e8449}.cancelada{background:#111}
#msg{color:#c0392b;min-height:1.2em;margin:6px 0}
.lemb{color:#555;font-size:.85rem}
</style></head><body>
<header><h1>Sistema de Cobrancas</h1>
<div>Hoje (simulado): <b id="hoje"></b>
 <button class="sec" onclick="avancar(1)">+1 dia</button>
 <button class="sec" onclick="avancar(7)">+7 dias</button>
 <button class="sec" onclick="avancar(30)">+30 dias</button></div></header>
<main>
<div class="box"><h2>Nova cobranca</h2>
<form onsubmit="criar(event)">
 <input id="cliente" placeholder="Cliente" required>
 <input id="valor" placeholder="Valor (R$)" type="number" step="0.01" min="0.01" required>
 <input id="venc" type="date" required>
 <button>Adicionar</button></form></div>
<div id="msg"></div>
<div class="box"><h2>Cobrancas</h2>
<table><thead><tr><th>Cliente</th><th>Valor</th><th>Vencimento</th><th>Situacao</th><th>A pagar</th><th></th></tr></thead>
<tbody id="lista"></tbody></table></div>
</main>
<script>
const $=id=>document.getElementById(id);
const brl=v=>v.toLocaleString("pt-BR",{style:"currency",currency:"BRL"});
async function api(url,corpo){
  const r=await fetch(url,corpo===undefined?{}:{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(corpo)});
  const j=await r.json(); if(!r.ok) throw new Error(j.erro||"Erro"); return j;
}
async function carregar(){
  const d=await api("/api/estado"); $("hoje").textContent=d.hoje; $("lista").innerHTML="";
  for(const c of d.cobrancas){
    const tr=document.createElement("tr"); const fim=c.situacao==="Paga"||c.situacao==="Cancelada";
    const cel=(t)=>{const td=document.createElement("td");td.textContent=t;return td};
    tr.append(cel(c.cliente),cel(brl(c.valor)),cel(c.vencimento));
    const ts=document.createElement("td"),tag=document.createElement("span");
    tag.className="tag "+c.situacao.replace(/ /g,"").toLowerCase();tag.textContent=c.situacao;ts.append(tag);
    const lb=document.createElement("div");lb.className="lemb";lb.textContent=c.lembrete;ts.append(lb);tr.append(ts);
    tr.append(cel(fim?"—":brl(c.valor_a_pagar)));
    const ta=document.createElement("td");
    const bp=document.createElement("button");bp.textContent="Pagar";bp.disabled=fim;bp.onclick=()=>agir("/api/pagar",c.id);
    const bc=document.createElement("button");bc.textContent="Cancelar";bc.className="red";bc.disabled=fim;bc.style.marginLeft="6px";bc.onclick=()=>agir("/api/cancelar",c.id);
    ta.append(bp,bc);tr.append(ta);$("lista").append(tr);
  }
}
async function agir(url,id){try{$("msg").textContent="";await api(url,{id});await carregar()}catch(e){$("msg").textContent=e.message}}
async function avancar(dias){try{$("msg").textContent="";await api("/api/avancar",{dias});await carregar()}catch(e){$("msg").textContent=e.message}}
async function criar(ev){ev.preventDefault();
  try{$("msg").textContent="";await api("/api/criar",{cliente:$("cliente").value,valor:$("valor").value,vencimento:$("venc").value});
   $("cliente").value="";$("valor").value="";await carregar()}catch(e){$("msg").textContent=e.message}}
carregar();
</script></body></html>"""


# Parte "servidor": recebe os pedidos do navegador e chama as funcoes acima.
# (Nao e o foco do trabalho; o foco esta nas classes em cobrancas/.)
class Handler(BaseHTTPRequestHandler):
    def _enviar(self, codigo, corpo, tipo="application/json; charset=utf-8"):
        dados = corpo.encode("utf-8") if isinstance(corpo, str) else corpo
        self.send_response(codigo)
        self.send_header("Content-Type", tipo)
        self.send_header("Content-Length", str(len(dados)))
        self.end_headers()
        self.wfile.write(dados)

    def do_GET(self):
        if self.path == "/":
            self._enviar(200, PAGINA, "text/html; charset=utf-8")
        elif self.path == "/api/estado":
            self._enviar(200, json.dumps(snapshot()))
        else:
            self._enviar(404, json.dumps({"erro": "nao encontrado"}))

    def do_POST(self):
        acao = ACOES.get(self.path)
        if not acao:
            return self._enviar(404, json.dumps({"erro": "nao encontrado"}))
        try:
            tamanho = min(int(self.headers.get("Content-Length", 0)), 10_000)
            dados = json.loads(self.rfile.read(tamanho) or b"{}")
            acao(dados)
            self._enviar(200, json.dumps({"ok": True}))
        except (ValueError, TypeError, json.JSONDecodeError) as erro:
            self._enviar(400, json.dumps({"erro": str(erro)}))

    def log_message(self, *args):
        pass  # terminal limpo


def main():
    semente()
    servidor = HTTPServer(("127.0.0.1", PORTA), Handler)  # so aceita conexoes da propria maquina
    url = f"http://localhost:{PORTA}"
    print(f"Interface rodando em {url}  (Ctrl+C para parar)")
    webbrowser.open(url)
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        print("\nEncerrado.")


if __name__ == "__main__":
    main()
