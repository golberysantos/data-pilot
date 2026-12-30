"""Interface. Rode com: streamlit run app.py"""
import pandas as pd
import plotly.express as px
import streamlit as st
import metrics
from data_prep import carregar

def brl(valor):
    if valor is None:
        return "sem dados"
    return "R$ " + f"{valor:,.2f}".translate(str.maketrans(",.", ".,"))

st.set_page_config(page_title="Data Pilot", layout="wide")
st.title("Data Pilot")
try:
    df = carregar()
except FileNotFoundError:
    st.error("Arquivo limpo não encontrado. Rode: python data_prep.py")
    st.stop()

menu = st.sidebar.radio("Menu", ["Painel", "Conversa com os dados"])
if menu == "Painel":
    escolha = st.sidebar.selectbox("Categoria", ["Todas", *sorted(df["categoria"].unique())])
    filtro = {} if escolha == "Todas" else {"categoria": escolha}
    resumo = metrics.resumo(df, **filtro)
    col1, col2, col3 = st.columns(3)
    col1.metric("Receita total", brl(resumo["receita"]))
    col2.metric("Pedidos concluídos", resumo["pedidos"])
    col3.metric("Ticket médio", brl(resumo["ticket_medio"]))
    mensal = pd.DataFrame(metrics.receita_por_mes(df, **filtro).items(), columns=["Mês", "Receita"])
    figura = px.bar(mensal, x="Mês", y="Receita", title="Receita por mês")
    figura.update_xaxes(type="category")
    st.plotly_chart(figura)
else:
    st.info("Em construção (Tarefa 5).")
