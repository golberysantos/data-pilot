"""Chat: o Python calcula e envia como contexto; o modelo só redige."""
import json
import os
import requests
import metrics

URL = "https://openrouter.ai/api/v1/chat/completions"

def chamar_openrouter(mensagens):
    resposta = requests.post(URL, timeout=60,
        headers={"Authorization": f"Bearer {os.environ['OPENROUTER_API_KEY']}"},
        json={"model": os.getenv("OPENROUTER_MODEL", "openrouter/free"), "messages": mensagens})
    resposta.raise_for_status()
    return resposta.json()["choices"][0]["message"]

def montar_contexto(df):
    return json.dumps({"resumo": metrics.resumo(df),
                       "receita_por_mes": metrics.receita_por_mes(df)}, ensure_ascii=False)

def perguntar(df, pergunta, llm=chamar_openrouter):
    sistema = ("Responda em português usando somente os dados abaixo. Não calcule. "
               "Se a resposta não estiver neles, diga que não sabe.\n" + montar_contexto(df))
    mensagem = llm([{"role": "system", "content": sistema},
                    {"role": "user", "content": pergunta}])
    return mensagem.get("content") or "O modelo não respondeu."
