import pandas as pd
import pytest
import metrics
from data_prep import limpar

@pytest.fixture
def df():
    cols = ["pedido_id", "data", "categoria", "cliente_id", "cidade", "quantidade", "preco_unitario", "status"]
    linhas = [["1", "2025-03-05", "Moda", "a", "Manaus", "2", "10.50", "concluido"],
              ["2", "2025-03-31", "Moda", "b", "Belém", "1", "1000", "concluido"],
              ["3", "2025-04-01", "Casa", "a", "Manaus", "1", "50", "cancelado"]]
    return limpar(pd.DataFrame(linhas, columns=cols))

def test_resumo_calculado_a_mao(df):
    assert metrics.resumo(df) == {
        "receita": 1021.0, "pedidos": 2, "clientes_unicos": 2, "ticket_medio": 510.5,
        "receita_media_por_cliente": 510.5, "taxa_cancelamento_pct": 33.33}

def test_periodo_inclui_as_duas_pontas(df):
    assert metrics.resumo(df, data_inicio="2025-03-05", data_fim="2025-03-31")["pedidos"] == 2

def test_sem_concluidos_nao_divide_por_zero(df):
    assert metrics.resumo(df, categoria="casa")["ticket_medio"] is None

@pytest.mark.parametrize("filtro", [{"categoria": "Pets"}, {"data_inicio": "05/03/2025"},
                                    {"data_inicio": "2025-04-01", "data_fim": "2025-03-01"}])
def test_filtro_invalido_gera_erro(df, filtro):
    with pytest.raises(ValueError):
        metrics.resumo(df, **filtro)

def test_base_real_bate_com_a_referencia():
    real = limpar(pd.read_csv("sales.csv", dtype=str))
    assert metrics.resumo(real) == {
        "receita": 653416.96, "pedidos": 295, "clientes_unicos": 94, "ticket_medio": 2214.97,
        "receita_media_por_cliente": 6951.24, "taxa_cancelamento_pct": 41.0}
    assert sum(metrics.receita_por_mes(real).values()) == pytest.approx(653416.96)

def test_top_cidades_ignora_cancelados_e_ordena(df):
    assert list(metrics.top_cidades(df).items()) == [("Belém", 1000.0), ("Manaus", 21.0)]

def test_top_cidades_na_base_real():
    real = limpar(pd.read_csv("sales.csv", dtype=str))
    assert list(metrics.top_cidades(real).items()) == [
        ("Porto Alegre", 74048.64), ("Salvador", 67157.95), ("Brasília", 62762.63),
        ("Rio de Janeiro", 60964.74), ("Fortaleza", 60066.19)]
