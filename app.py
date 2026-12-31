"""Interface. Rode com: streamlit run app.py"""
import pandas as pd
import plotly.express as px
import streamlit as st
from dotenv import load_dotenv
import agent
import metrics
from data_prep import carregar

def brl(valor):
    if valor is None:
        return "sem dados"
    return "R$ " + f"{valor:,.2f}".translate(str.maketrans(",.", ".,"))

load_dotenv()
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
    cidades = pd.DataFrame(metrics.top_cidades(df, **filtro).items(), columns=["Cidade", "Receita"])
    st.plotly_chart(px.bar(cidades, x="Cidade", y="Receita", title="Top 5 cidades por receita"))
else:
    st.caption("Cada pergunta é independente. Confira os valores no painel.")
    if pergunta := st.chat_input("Ex.: qual a receita total?"):
        st.chat_message("user").write(pergunta)
        try:
            texto, usadas = agent.perguntar(df, pergunta)
            st.chat_message("assistant").markdown(texto.replace("$", r"\$"))  # evita LaTeX no R$
            with st.expander("Cálculos executados"):
                st.json(usadas)
        except Exception as erro:  # fronteira da interface: chave, rede ou limite de uso
            st.error(f"Falha na consulta ({type(erro).__name__}). Confira o .env ou tente de novo.")
