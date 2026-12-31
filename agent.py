"""Chat: o modelo escolhe a ferramenta; o Python executa."""
import json
import os
import re
import requests
import metrics

URL = "https://openrouter.ai/api/v1/chat/completions"
FERRAMENTAS = {
    "resumo": (metrics.resumo, "Totais de um período e/ou categoria: receita, pedidos concluídos, ticket médio, "
               "clientes únicos, receita média por cliente e taxa de cancelamento."),
    "receita_por_mes": (metrics.receita_por_mes, "Receita mês a mês. Use para evolução, melhor ou pior mês."),
    "top_cidades": (metrics.top_cidades, "Ranking das 5 cidades com maior receita. Use para saber quais cidades mais vendem."),
}
PARAMS = {"type": "object", "additionalProperties": False, "properties": {
    "categoria": {"type": "string"},
    "data_inicio": {"type": "string", "description": "AAAA-MM-DD"},
    "data_fim": {"type": "string", "description": "AAAA-MM-DD, inclusive"}}}
TOOLS = [{"type": "function", "function": {"name": nome, "description": desc, "parameters": PARAMS}}
         for nome, (_, desc) in FERRAMENTAS.items()]

def chamar_openrouter(mensagens):
    resposta = requests.post(URL, timeout=60,
        headers={"Authorization": f"Bearer {os.environ['OPENROUTER_API_KEY']}"},
        json={"model": os.getenv("OPENROUTER_MODEL", "openrouter/free"),
              "messages": mensagens, "tools": TOOLS})
    resposta.raise_for_status()
    return resposta.json()["choices"][0]["message"]

def executar(df, nome, argumentos):
    try:
        funcao = FERRAMENTAS[nome][0]  # só nomes da lista
        return funcao(df, **json.loads(argumentos or "{}"))
    except (KeyError, ValueError, TypeError) as erro:
        return {"erro": str(erro)}

def perguntar(df, pergunta, llm=chamar_openrouter):
    sistema = ("Responda em português usando só os resultados das ferramentas. Não calcule. "
               f"Dados de {df['data'].min():%Y-%m-%d} a {df['data'].max():%Y-%m-%d}. "
               f"Categorias: {sorted(df['categoria'].unique())}.")
    mensagens = [{"role": "system", "content": sistema}, {"role": "user", "content": pergunta}]
    usadas = []
    for _ in range(4):
        msg = llm(mensagens)
        chamadas = msg.get("tool_calls")
        if not chamadas:
            texto = msg.get("content") or "O modelo não respondeu."
            calculou = any("erro" not in u["resultado"] for u in usadas)
            if not calculou and re.search(r"\d", texto):
                texto = "Resposta descartada: número citado sem um cálculo válido. Tente reformular."
            return texto, usadas
        mensagens.append(msg)
        for chamada in chamadas:
            nome, args = chamada["function"]["name"], chamada["function"]["arguments"]
            resultado = executar(df, nome, args)
            usadas.append({"ferramenta": nome, "argumentos": args, "resultado": resultado})
            mensagens.append({"role": "tool", "tool_call_id": chamada["id"],
                              "content": json.dumps(resultado, ensure_ascii=False)})
    return "Limite de chamadas atingido sem resposta final.", usadas
