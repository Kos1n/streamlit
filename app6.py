import streamlit as st

st.set_page_config(page_title="Лічильник")
st.title("Лічильник натискань")

# Початкове значення задається лише один раз за сесію
if "count" not in st.session_state:
    st.session_state.count = 0

col1, col2 = st.columns(2)

if col1.button("Натисни мене"):
    st.session_state.count += 1

if col2.button("Скинути"):
    st.session_state.count = 0

st.metric("Кількість натискань", st.session_state.count)

# Для порівняння: звичайна змінна скидається при кожному перезапуску скрипта
plain = 0
if col1.button("Збільшити звичайну змінну"):
    plain += 1
st.metric("Звичайна змінна (без session_state)", plain)