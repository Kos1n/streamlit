import altair as alt
import pandas as pd
import streamlit as st

MONTHS = ["Січ", "Лют", "Бер", "Кві", "Тра", "Чер"]
df = pd.DataFrame({
    "Місяць": MONTHS,
    "Продажі": [120, 150, 170, 140, 200, 230],
    "Витрати": [90, 100, 120, 110, 140, 150],
})
# Довгий формат для графіків із двома показниками
long_df = df.melt("Місяць", var_name="Показник", value_name="Значення")

x_month = alt.X("Місяць:N", sort=MONTHS, title="Місяць")  # зберігає порядок місяців
y_value = alt.Y("Значення:Q", title="Значення")
color = alt.Color("Показник:N")


def line_chart():
    return alt.Chart(long_df).mark_line(point=True).encode(x=x_month, y=y_value, color=color)


def bar_chart():
    return alt.Chart(long_df).mark_bar().encode(
        x=x_month, y=y_value, color=color, xOffset="Показник:N"
    )


def area_chart():
    return alt.Chart(long_df).mark_area(opacity=0.6).encode(x=x_month, y=y_value, color=color)


def scatter_chart():
    return alt.Chart(df).mark_circle(size=120).encode(
        x=alt.X("Витрати:Q", scale=alt.Scale(zero=False)),
        y=alt.Y("Продажі:Q", scale=alt.Scale(zero=False)),
        tooltip=["Місяць", "Витрати", "Продажі"],
    )


def pie_chart():
    return alt.Chart(df).mark_arc().encode(
        theta="Продажі:Q",
        color=alt.Color("Місяць:N", sort=MONTHS),
        tooltip=["Місяць", "Продажі"],
    )


# Меню: назва -> (повідомлення, функція побудови)
CHART_TYPES = {
    "Лінійний": ("Лінійний графік показує зміну значень у часі.", line_chart),
    "Стовпчиковий": ("Стовпчики зручні для порівняння значень між категоріями.", bar_chart),
    "Площинний": ("Площинний графік підкреслює накопичений обсяг значень.", area_chart),
    "Точковий": ("Точковий графік показує зв'язок між двома показниками.", scatter_chart),
    "Кругова діаграма": ("Кругова діаграма показує частку кожної категорії в цілому.", pie_chart),
}

st.set_page_config(page_title="Вибір типу графіка")
st.title("Вибір типу графіка")

choice = st.selectbox("Тип графіка", list(CHART_TYPES))

message, build = CHART_TYPES[choice]
st.success(f"Обрано: {choice}")
st.info(message)
st.altair_chart(build())

with st.expander("Показати дані"):
    st.dataframe(df, hide_index=True)