"""Camada 2: todo número do painel e do chat nasce aqui."""
from datetime import date
import pandas as pd
from data_prep import normalizar

def filtrar(df, categoria=None, data_inicio=None, data_fim=None):
    if categoria:
        mascara = df["categoria"].map(normalizar) == normalizar(categoria)
        if not mascara.any():
            raise ValueError(f"Categoria inexistente: {categoria}. Use: {sorted(df['categoria'].unique())}")
        df = df[mascara]
    ini = pd.Timestamp(date.fromisoformat(data_inicio)) if data_inicio else None
    fim = pd.Timestamp(date.fromisoformat(data_fim)) if data_fim else None
    if ini is not None and fim is not None and ini > fim:
        raise ValueError("data_inicio é posterior a data_fim")
    if ini is not None:
        df = df[df["data"] >= ini]
    if fim is not None:
        df = df[df["data"] < fim + pd.Timedelta(days=1)]
    return df

def resumo(df, **filtros):
    base = filtrar(df, **filtros)
    ok = base[base["status"] == "concluido"]
    receita = round(float(ok["receita"].sum()), 2)
    pedidos = int(ok["pedido_id"].nunique())
    clientes = int(ok["cliente_id"].nunique())
    total = base[base["status"].isin(["concluido", "cancelado"])]["pedido_id"].nunique()
    cancelados = base[base["status"] == "cancelado"]["pedido_id"].nunique()
    return {"receita": receita, "pedidos": pedidos, "clientes_unicos": clientes,
            "ticket_medio": round(receita / pedidos, 2) if pedidos else None,
            "receita_media_por_cliente": round(receita / clientes, 2) if clientes else None,
            "taxa_cancelamento_pct": round(100 * cancelados / total, 2) if total else None}

def receita_por_mes(df, **filtros):
    base = filtrar(df, **filtros)
    ok = base[base["status"] == "concluido"]
    serie = ok.groupby(ok["data"].dt.strftime("%Y-%m"))["receita"].sum().round(2)
    return {mes: float(v) for mes, v in serie.items()}

def top_cidades(df, **filtros):
    base = filtrar(df, **filtros)
    ok = base[base["status"] == "concluido"]
    serie = ok.groupby("cidade")["receita"].sum().nlargest(5).round(2)
    return {cidade: float(v) for cidade, v in serie.items()}
