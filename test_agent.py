import pytest
import agent
from data_prep import carregar

def pedido(nome, args="{}"):
    return {"tool_calls": [{"id": "x", "function": {"name": nome, "arguments": args}}]}

def test_executa_ferramenta_e_devolve_ao_modelo():
    respostas = iter([pedido("resumo"), {"content": "Receita: 653416.96"}])
    enviado = []
    def falso(mensagens):
        enviado[:] = mensagens
        return next(respostas)
    texto, usadas = agent.perguntar(carregar(), "Qual a receita?", llm=falso)
    assert texto == "Receita: 653416.96"
    assert usadas[0]["resultado"]["receita"] == 653416.96
    assert enviado[-1]["role"] == "tool"

def test_descarta_numero_sem_ferramenta():
    texto, _ = agent.perguntar(carregar(), "?", llm=lambda _: {"content": "Foi 999"})
    assert texto.startswith("Resposta descartada")

def test_interrompe_laco_de_ferramentas():
    texto, usadas = agent.perguntar(carregar(), "?", llm=lambda _: pedido("resumo"))
    assert texto.startswith("Limite") and len(usadas) == 4

@pytest.mark.parametrize("nome,args", [("apagar", "{}"), ("resumo", "{ruim"), ("resumo", '{"x": 1}'),
                                       ("resumo", '{"categoria": "Pets"}')])
def test_chamada_invalida_vira_erro(nome, args):
    assert "erro" in agent.executar(carregar(), nome, args)

def test_ferramenta_top_cidades_esta_disponivel():
    assert "top_cidades" in [t["function"]["name"] for t in agent.TOOLS]
    assert len(agent.executar(carregar(), "top_cidades", "{}")) == 5
