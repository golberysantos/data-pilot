# Data Pilot

Painel de vendas em Python com chat em português. O Python calcula; a IA escolhe a ferramenta e redige.

**Tecnologias:** Python, pandas, Streamlit, Plotly, OpenRouter (tool calling), pytest.

![Painel](docs/painel.png)

## Dados

`sales.csv`, com 500 pedidos de 2025, obtido de [namaca/data-pilot](https://github.com/namaca/data-pilot/blob/main/data/sales.csv).

## Como rodar

Requer Python 3.11 ou superior e uma chave do [OpenRouter](https://openrouter.ai) para o chat.

```bash
git clone https://github.com/golberysantos/data-pilot.git
cd data-pilot
python -m venv .venv
source .venv/Scripts/activate   # Git Bash no Windows
# source .venv/bin/activate     # Linux e macOS
pip install -r requirements.txt
cp .env.example .env            # preencha OPENROUTER_API_KEY
python data_prep.py
python -m pytest -q
streamlit run app.py
```

## Como funciona

- sales.csv → data_prep.py → sales_clean.csv
- Painel: app.py → metrics.py → cards (Streamlit) e gráfico (Plotly)
- Chat: app.py → agent.py → modelo escolhe → metrics.py calcula → modelo redige

O cancelamento considera pedidos concluídos e cancelados. As demais métricas usam só os concluídos.

## Ferramentas do chat

| Ferramenta | Responde |
|---|---|
| `resumo` | Totais, médias e cancelamento |
| `receita_por_mes` | Evolução, melhor e pior mês |
| `top_cidades` | Cidades que mais vendem |

Todas aceitam, opcionalmente, `categoria`, `data_inicio`, `data_fim`.

## Melhoria escolhida

Top 5 cidades por receita, com gráfico no painel e ferramenta no chat.

![Conversa sobre as cidades que mais vendem](docs/q4.png)

## Estrutura

| Arquivo | Função |
|---|---|
| `data_prep.py` | Limpa o sales.csv e grava sales_clean.csv |
| `metrics.py` | Calcula as métricas |
| `app.py` | Painel e tela do chat |
| `agent.py` | Conversa com o modelo e executa ferramentas |
| `test_*.py` | Testes com pytest e AppTest |
| `plano.json` | Plano e documentação do projeto |
| `docs/` | Prints do painel e do chat |

## Limitações

- O modelo pode copiar um número errado
- Cada pergunta é independente, sem histórico
- Modelo gratuito varia e tem limite de uso
- Painel não filtra por período
