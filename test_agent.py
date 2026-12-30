import agent
from data_prep import carregar

def test_contexto_e_pergunta_chegam_ao_modelo():
    recebido = []
    def falso(mensagens):
        recebido.extend(mensagens)
        return {"content": "ok"}
    assert agent.perguntar(carregar(), "Qual a receita?", llm=falso) == "ok"
    assert "653416.96" in recebido[0]["content"]
    assert recebido[1] == {"role": "user", "content": "Qual a receita?"}

def test_resposta_vazia_tem_mensagem():
    assert agent.perguntar(carregar(), "?", llm=lambda _: {"content": None}) == "O modelo não respondeu."
