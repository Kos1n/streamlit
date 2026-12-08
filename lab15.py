import io
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Пінгвіни Палмера", layout="wide")
sns.set_theme(style="whitegrid")

URL = "https://raw.githubusercontent.com/mwaskom/seaborn-data/master/penguins.csv"
NUM = ["bill_length_mm", "bill_depth_mm", "flipper_length_mm", "body_mass_g"]


@st.cache_data
def load_data():
    return pd.read_csv(URL)


@st.cache_data
def clean_data(df):
    c = df.dropna(subset=NUM).copy()
    c["sex"] = c["sex"].fillna("Unknown")
    c["body_mass_kg"] = c["body_mass_g"] / 1000
    return c


df = load_data()
clean = clean_data(df)

st.title("Аналітичний звіт: розміри пінгвінів Палмера")
st.write("Реальний датасет Palmer Penguins: три види пінгвінів, виміри тіла, острови, стать.")

tab1, tab2, tab3, tab4, tab5 = st.tabs(
    ["Огляд даних", "Очищення", "Візуалізації", "Інтерактив", "Висновки"])

# ---------- 1. Огляд ----------
with tab1:
    st.subheader("Огляд даних")
    st.write("Розмір таблиці:", df.shape)
    st.dataframe(df.head(10))
    st.write("Статистика числових стовпців:")
    st.dataframe(df.describe())
    st.write("Пропущені значення:")
    st.dataframe(df.isna().sum().rename("Пропусків"))
    st.write("Дублікатів:", int(df.duplicated().sum()))

# ---------- 2. Очищення ----------
with tab2:
    st.subheader("Очищення та підготовка")
    st.markdown("""
- видалено рядки без вимірювань;
- пропущену стать позначено як `Unknown`;
- додано масу в кілограмах (`body_mass_kg`).
""")
    c1, c2 = st.columns(2)
    c1.metric("Було рядків", len(df))
    c2.metric("Стало рядків", len(clean))
    st.dataframe(clean.head(10))

# ---------- 3. Візуалізації ----------
with tab3:
    st.subheader("Візуалізації")

    # Графік 1
    st.markdown("#### 1. Кількість пінгвінів за островами та видами")
    fig, ax = plt.subplots(figsize=(8, 4))
    sns.countplot(data=clean, x="island", hue="species", ax=ax)
    ax.set_xlabel("Острів")
    ax.set_ylabel("Кількість")
    st.pyplot(fig)
    st.info("Adelie живуть на всіх трьох островах, Gentoo лише на Biscoe, Chinstrap лише на Dream. Острів значною мірою визначає вид.")

    # Графік 2
    st.markdown("#### 2. Розподіл маси тіла")
    fig, ax = plt.subplots(figsize=(8, 4))
    sns.histplot(data=clean, x="body_mass_g", hue="species", bins=25, alpha=0.6, ax=ax)
    ax.set_xlabel("Маса тіла (г)")
    ax.set_ylabel("Кількість")
    st.pyplot(fig)
    st.info("Gentoo значно важчі (близько 5 кг). Adelie і Chinstrap мають схожу масу (близько 3,7 кг) і сильно перекриваються.")

    # Графік 3 (також експортується у PDF)
    st.markdown("#### 3. Довжина крила за видами")
    fig3, ax = plt.subplots(figsize=(8, 4))
    sns.boxplot(data=clean, x="species", y="flipper_length_mm", ax=ax)
    ax.set_xlabel("Вид")
    ax.set_ylabel("Довжина крила (мм)")
    st.pyplot(fig3)
    st.info("Gentoo мають найдовші крила (медіана близько 216 мм), Adelie найкоротші (близько 190 мм).")

    buf = io.BytesIO()
    fig3.savefig(buf, format="pdf", dpi=300, bbox_inches="tight")
    st.download_button("Завантажити цей графік у PDF", data=buf.getvalue(),
                       file_name="report_figure.pdf", mime="application/pdf")

    # Графік 4
    st.markdown("#### 4. Маса тіла за статтю")
    known = clean[clean["sex"] != "Unknown"]
    fig, ax = plt.subplots(figsize=(8, 4))
    sns.violinplot(data=known, x="species", y="body_mass_g", hue="sex", split=True, ax=ax)
    ax.set_xlabel("Вид")
    ax.set_ylabel("Маса тіла (г)")
    st.pyplot(fig)
    st.info("У всіх видів самці важчі за самок. Найбільша різниця в Gentoo.")

    # Графік 5
    st.markdown("#### 5. Довжина і товщина дзьоба")
    fig, ax = plt.subplots(figsize=(8, 5))
    sns.scatterplot(data=clean, x="bill_length_mm", y="bill_depth_mm", hue="species", ax=ax)
    sns.regplot(data=clean, x="bill_length_mm", y="bill_depth_mm", scatter=False,
                color="black", line_kws={"linestyle": "--"}, ax=ax)
    ax.set_xlabel("Довжина дзьоба (мм)")
    ax.set_ylabel("Товщина дзьоба (мм)")
    st.pyplot(fig)
    st.info("Для всіх даних разом тренд спадний, але всередині кожного виду зв'язок додатний. Це парадокс Сімпсона.")

    # Графік 6
    st.markdown("#### 6. Матриця кореляції")
    fig, ax = plt.subplots(figsize=(6, 4))
    sns.heatmap(clean[NUM].corr(), annot=True, cmap="coolwarm", fmt=".2f",
                vmin=-1, vmax=1, ax=ax)
    st.pyplot(fig)
    st.info("Найсильніший зв'язок між довжиною крила та масою тіла (близько 0,87).")

# ---------- 4. Інтерактив ----------
with tab4:
    st.subheader("Інтерактивний графік")
    species = st.multiselect("Види", clean["species"].unique(),
                             default=list(clean["species"].unique()))
    x_col = st.selectbox("Вісь X", NUM, index=2)
    y_col = st.selectbox("Вісь Y", NUM, index=3)

    data = clean[clean["species"].isin(species)]
    fig = px.scatter(data, x=x_col, y=y_col, color="species", symbol="sex",
                     hover_data=["island"])
    st.plotly_chart(fig)
    st.info("Оберіть види та змінні. Наведіть мишу на точку, щоб побачити деталі.")

# ---------- 5. Висновки ----------
with tab5:
    st.subheader("Загальні висновки")
    st.markdown("""
1. Види чітко відрізняються розмірами: Gentoo найбільші.
2. Острів пов'язаний з видом.
3. Самці важчі за самок в усіх видів.
4. Довжина крила найкраще пояснює масу тіла (кореляція близько 0,87).
5. Групування важливе: залежність ознак дзьоба змінює знак при аналізі видів окремо.

**Обмеження:** вибірка невелика (342 спостереження після очищення) і зібрана лише на трьох островах.
""")
