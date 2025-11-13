import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.metrics import accuracy_score, confusion_matrix, classification_report, roc_auc_score, roc_curve
import io
from sklearn.metrics import accuracy_score, confusion_matrix

st.set_page_config(page_title="Dashboard Churn Academia", layout="wide")
st.title("Dashboard de Evasão (Churn) - Academia")

# Carregar dados
@st.cache_data
def load_data():
    dados = pd.read_csv("dados_churn.csv")
    predicoes = pd.read_csv("predicoes_churn.csv")
    novos_alunos = pd.read_csv("novos_alunos_churn.csv")
    return dados, predicoes, novos_alunos

dados, predicoes, novos_alunos = load_data()

# Visão Geral
st.header("Visão Geral")
col1, col2, col3 = st.columns(3)
col1.metric("Total de Clientes", len(dados))
try:
    churn_rate = 100 * dados['Churn'].mean()
    col2.metric("Taxa de Churn (%)", f"{churn_rate:.1f}%")
except Exception:
    col2.metric("Taxa de Churn (%)", "N/A")
col3.metric("Novos Clientes Simulados", len(novos_alunos))

st.markdown("---")

# Gráficos de Distribuição
st.header("Distribuições de Churn")
col1, col2 = st.columns(2)
with col1:
    st.subheader("Churn por Gênero")
    fig, ax = plt.subplots()
    sns.countplot(data=dados, x='Genero', hue='Churn', ax=ax)
    st.pyplot(fig)
    # Estatísticas dinâmicas por gênero (mostradas na interpretação)
    gender_counts = dados['Genero'].value_counts().to_dict()
    gender_rates = (dados.groupby('Genero')['Churn'].mean() * 100).round(2)
    gender_rates_dict = gender_rates.to_dict()
    st.markdown(
        f"**Interpretação:** Observe se um dos gêneros apresenta maior proporção de churn — barras empilhadas comparam churn (1) vs retenção (0) por gênero.\n\n"
        f"- Codificação de `Churn`: 0 = retenção, 1 = evasão.\n"
        f"- Valores em `Genero` (contagem): {gender_counts}.\n"
        f"- Taxa de churn por gênero (em %): {gender_rates_dict}.\n"
        f"- Gênero com maior propensão ao churn: {gender_rates.idxmax()} (taxa {gender_rates.max():.2f}%).\n\n"
        f"*Observação:* Os gêneros estão codificados como 0/1 no conjunto de dados. Se você precisar de rótulos textuais (por exemplo 'Male'/'Female'), verifique o CSV original `data/gym_churn_us.csv`.")
with col2:
    st.subheader("Churn por Idade")
    fig, ax = plt.subplots()
    sns.histplot(data=dados, x='Idade', hue='Churn', multiple='stack', bins=range(18, 55, 5), ax=ax)
    st.pyplot(fig)
    # Estatísticas dinâmicas por idade para interpretação
    age_rates = (dados.groupby('Idade')['Churn'].mean() * 100).round(2)
    top_age = age_rates.idxmax()
    top_rate = age_rates.max()
    st.markdown(
        f"**Interpretação:** Este histograma mostra a distribuição de churn por faixas de idade; verifique faixas com maior concentração de churn para priorizar ações.\n\n"
        f"- Faixa/idade com maior propensão ao churn: {top_age} anos (taxa {top_rate:.2f}%).\n"
        f"- Observação: idades com poucas amostras (ex.: 18) podem apresentar taxas extremas por amostragem pequena — verifique contagens antes de agir."
    )

col3, col4 = st.columns(2)
with col3:
    st.subheader("Churn por Período de Contrato")
    fig, ax = plt.subplots()
    sns.countplot(data=dados, x='Periodo_Contrato', hue='Churn', ax=ax)
    st.pyplot(fig)
    st.markdown("**Interpretação:** Compara a frequência de churn por duração de contrato. Contratos mais curtos podem ter churn mais alto — use isso para ajustar ofertas e retenção.")
with col4:
    st.subheader("Churn por Mês do Fim do Contrato")
    fig, ax = plt.subplots()
    sns.countplot(data=dados[dados['Churn'] == 1], x='Mes_Fim_Contrato', ax=ax)
    st.pyplot(fig)
    st.markdown("**Interpretação:** Mês do fim do contrato para clientes que rescindiram. Picos podem indicar sazonalidade ou campanhas que terminam no mesmo mês.")

st.markdown("---")

# Filtros interativos
st.header("Filtros Interativos")
with st.sidebar:
    st.subheader("Filtros rápidos")
    genero = st.selectbox("Gênero", options=["Todos"] + sorted(dados['Genero'].unique().tolist()))
    contrato = st.selectbox("Período de Contrato", options=["Todos"] + sorted(dados['Periodo_Contrato'].unique().tolist()))
    prob_threshold = st.slider("Probabilidade mínima de churn (novos clientes)", 0.0, 1.0, 0.5)

filtro = dados.copy()
if genero != "Todos":
    filtro = filtro[filtro['Genero'] == genero]
if contrato != "Todos":
    filtro = filtro[filtro['Periodo_Contrato'] == contrato]

st.write(f"Clientes filtrados: {len(filtro)}")
st.dataframe(filtro.head(20))

st.markdown("---")

# Análise preditiva
st.header("Análise Preditiva - Novos Clientes")
fig, ax = plt.subplots()
bins = [0, 0.25, 0.5, 0.75, 1.0]
labels = ['0-25%', '25-50%', '50-75%', '75-100%']
novos_alunos['Faixa_Prob'] = pd.cut(novos_alunos['Prob_Churn'], bins=bins, labels=labels)
contagem = novos_alunos['Faixa_Prob'].value_counts().sort_index()
ax.bar(contagem.index, contagem.values, color='skyblue')
ax.set_title('Distribuição das Probabilidades de Churn (Novos Alunos)')
ax.set_xlabel('Intervalos de Probabilidade')
ax.set_ylabel('Frequência')
st.pyplot(fig)
st.pyplot(fig)
st.markdown("**Interpretação:** Distribuição das probabilidades de churn para novos alunos simulados. Valores mais altos indicam maior risco — foco em intervenções para faixas > limiar.")
st.dataframe(novos_alunos)

# Mostrar somente novos alunos acima do limiar selecionado
high_risk = novos_alunos[novos_alunos['Prob_Churn'] >= prob_threshold]
st.subheader(f"Novos alunos com Prob_Churn >= {prob_threshold:.2f}")
st.dataframe(high_risk)

if len(high_risk) > 0:
    st.markdown("**Observação:** Os alunos acima mostram a probabilidade prevista de churn — considere ações de onboarding ou ofertas personalizadas para reduzir risco.")
else:
    st.markdown("**Observação:** Nenhum novo aluno ultrapassou o limiar de probabilidade selecionado.")

# Oferecer download dos CSVs gerados
st.markdown("---")
st.header("Downloads")
def to_csv_bytes(df: pd.DataFrame) -> bytes:
    return df.to_csv(index=False).encode('utf-8')

st.download_button("Baixar dados_churn.csv", data=to_csv_bytes(dados), file_name="dados_churn.csv", mime="text/csv")
st.download_button("Baixar predicoes_churn.csv", data=to_csv_bytes(predicoes), file_name="predicoes_churn.csv", mime="text/csv")
st.download_button("Baixar novos_alunos_churn.csv", data=to_csv_bytes(novos_alunos), file_name="novos_alunos_churn.csv", mime="text/csv")

st.markdown("---")

# Comparação Real vs Previsto
def plot_real_previsto():
    fig, ax = plt.subplots()
    sns.countplot(data=predicoes, x='Churn_Real', hue='Churn_Previsto', ax=ax)
    ax.set_title('Churn Real vs. Previsto')
    st.pyplot(fig)
    st.markdown("**Interpretação:** Compara verdadeiros positivos/negativos com as previsões do modelo no conjunto de teste. Muito desbalanceamento nas barras indica erros sistemáticos do modelo.")

st.header("Churn Real vs. Previsto (Teste)")
plot_real_previsto()

# Mostrar métricas do conjunto de teste (se disponíveis)
st.markdown("---")
st.header("Métricas do Modelo (conjunto de teste)")
try:
    if 'Churn_Real' in predicoes.columns and 'Churn_Previsto' in predicoes.columns:
        y_true = predicoes['Churn_Real']
        y_pred = predicoes['Churn_Previsto']
        acc = accuracy_score(y_true, y_pred)
        st.metric("Acurácia (teste)", f"{100*acc:.2f}%")
        cm = confusion_matrix(y_true, y_pred)
        st.write("Matriz de Confusão:")
        st.write(cm)
    else:
        st.write("Arquivo `predicoes_churn.csv` não contém colunas 'Churn_Real' e 'Churn_Previsto'.")
except Exception as e:
    st.write("Erro ao calcular métricas:", e)

# Métricas avançadas
st.header("Métricas Avançadas")
tempo_medio = dados[dados['Churn'] == 1]['Tempo_de_Casa'].mean()
st.write(f"Tempo médio de casa dos clientes que churnaram: {tempo_medio:.2f}")

# Rodapé
st.markdown("---")
st.caption("Dashboard desenvolvido com Streamlit | Dados: DuckDB + Machine Learning | © 2025")
