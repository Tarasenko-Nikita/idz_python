import streamlit as st
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import warnings
import io

@st.dialog("Помилка!!")
def show_error_dialog(message: str):
    st.write(message)
    if st.button("Добре"):
        st.rerun()

#повернення масиву обчислених за заданою формулою значень
def evaluate_function(x_array, formula_str, A, B, C):
    """
    Повертає numpy-масив значень функції користувача для вхідного масиву x_array.
    У разі синтаксичної або математичної помилки (ділення на 0, корінь із від'ємного числа)
    виводить повідомлення через messagebox.showerror() та повертає None.
    """
    formula_str = formula_str.strip() 
# Дозволений простір імен для безпечного виклику eval()    
    safe_env = {
        "np": np,
        "sin": np.sin,
        "cos": np.cos,
        "tan": np.tan,
        "arcsin": np.arcsin,
        "arccos": np.arccos,
        "arctan": np.arctan,
        "exp": np.exp,
        "sqrt": np.sqrt,
        "cbrt": np.cbrt,
        "log": np.log,
        "log10": np.log10,
        "log2": np.log2,
        "abs": np.abs,
        "pi": np.pi,
        "e": np.e,
        "A": A,
        "B": B,
        "C": C,
    }
    z = np.empty(x_array.size, dtype=float)
    for i in range(len(x_array)):
        safe_env["x"] = x_array[i]
        with warnings.catch_warnings():
            warnings.filterwarnings("error")    # Перетворюємо попередження NumPy у винятки
            try:
                z[i] = eval(formula_str, {"__builtins__": None}, safe_env)
            except Exception as err:
                show_error_dialog(f"Помилка ({err})\nпід час розрахунку значень функції:\nf(x) = {formula_str}")
                return None
    return z

#побудова графіків на клік кнопки
def build_gragh(a, b, n_points, show_grid, f1_x, f2_x, color_fx1, color_fx2, A, B, C):
    if (check_interval_for_build(a, b) == 1):
        f1_str = f1_x.strip()
        f2_str = f2_x.strip()
        if not f1_str and not f2_str:
            show_error_dialog("Поля формули функцій не можуть бути порожніми!")
            return
        x = np.linspace(a, b, n_points)
        y1 = None
        y2 = None
        if f1_str:
            y1 = evaluate_function(x, f1_str, A, B, C)
        if f2_str:
            y2 = evaluate_function(x, f2_str, A, B, C)
        
        fig, ax = plt.subplots()
        
        if y1 is not None:
            ax.plot(x, y1, label=f"f1(x) = {f1_str}", color=color_fx1, linewidth=2)
        if y2 is not None:
            ax.plot(x, y2, label=f"f2(x) = {f2_str}", color=color_fx2, linewidth=2)
        if (f1_str and y1 is None) or (f2_str and y2 is None):
            return
        ax.grid(True, alpha=(0.7 if show_grid else 0.0))
        ax.set_xlabel("x")
        ax.set_ylabel("y")
        ax.set_title("Графіки функцій користувача")
        ax.legend()
        st.session_state["graph"] = fig
        st.session_state["x_values"] = x
        st.session_state["y1_values"] = y1
        st.session_state["y2_values"] = y2

#перевірка заданого інтервалу
def check_interval(a, b):
    try:
        if a >= b:
            show_error_dialog("a має бути < b!")
        else:
            st.info(f"Інтервал [{a}; {b}] відповідає умові")
    except ValueError:
        show_error_dialog("Введено неправильне значення")
        
        
#перевірка заданого інтервалу без повідомлення про його відповідність
def check_interval_for_build(a, b):
    try:
        if a >= b:
            show_error_dialog("a має бути < b!")
            return -1;
        else:
            return 1;
    except ValueError:
        show_error_dialog("Введено неправильне значення")

#зміна базових параметрів
st.set_page_config(
    page_title="Побудова графіків функцій",
    layout="wide",
    initial_sidebar_state="expanded"
)
#заголовок
st.title("Побудова графіків функцій")
#текстовий блок
st.markdown(""" 
Мета роботи:
Розробити вебзастосунок для побудови графіків математичних функцій на заданому інтервалі.
""")
#ініціалізація поточної сесії
#прапорець стану завершення роботи
if "finished" not in st.session_state:
    st.session_state["finished"] = False
#збереження останніх параметрів побудови (ключів)
if "cache_key" not in st.session_state:
    st.session_state["cache_key"] = None
#збереження останнього побудованого графіка Matplotlib
if "cached_graph" not in st.session_state:
    st.session_state["cached_graph"] = None
#збереження останньої таблиці значень
if "cached_df" not in st.session_state:
    st.session_state["cached_df"] = None
#збереження списку повідомлень про помилки
if "cached_errors" not in st.session_state:
    st.session_state["cached_errors"] = []

#завершення роботи
if st.session_state["finished"]:
    st.info("Роботу з програмою завершено.")
    if st.button("Почати знову"):
        st.session_state["finished"] = False
        st.session_state["cache_key"] = None
        st.rerun()
    st.stop()
#бічна панель
with st.sidebar:
    mode = st.selectbox(
        "Режим роботи",
        ["Звичайна побудова графіків", "Дослідження параметричних функцій"]
    )
    st.divider()
    st.header("Дані для побудови")
    A, B, C = 2.0, 1.0, 0.0
    if mode == "Дослідження параметричних функцій":
        A = st.slider("Коефіцієнт A", -10.0, 10.0, 2.0, 0.1)
        B = st.slider("Коефіцієнт B", -10.0, 10.0, 1.0, 0.1)
        C = st.slider("Коефіцієнт C", -10.0, 10.0, 0.0, 0.1)
    #межі а та b
    st.subheader("Межі інтервалу")
    col1, col2 = st.columns(2)
    with col1:
        a = st.number_input("a", value=-5.0, step=0.1)
    with col2:
        b = st.number_input("b", value=5.0, step=0.1)
    #формули графіків з параметрами
    col2_1, col2_2 = st.columns(2)
    if mode == "Дослідження параметричних функцій":
        default_f1, default_f2 = "A*x**2+B*x+C", "A*x**2-B*x-C"
    else:
        default_f1, default_f2 = "sin(x)", "cos(x)"
    #формули графіків без параметрів
    with col2_1:
        f1_x = st.text_input("f1(x)", value=default_f1, key=f"f1_{mode}")
        color_fx1 = st.color_picker("Колір f1(x)", "#0247FE", key=f"c1_{mode}")
    with col2_2:
        f2_x = st.text_input("f2(x)", value=default_f2, key=f"f2_{mode}")
        color_fx2 = st.color_picker("Колір f2(x)", "#C41E3A", key=f"c2_{mode}")
    #налаштування кількості точок та видимості сітки
    st.subheader("Налаштування графіка")
    n_points = st.slider("Кількість точок", min_value=10, max_value=1000, value=500, step=1)
    show_grid = st.checkbox("Відображати сітку", value=True)
#кнопка для перевірки меж
button2 = st.button("Перевірити межі")
if button2:
    check_interval(a, b)

st.subheader("Результати обчислень")
#миттєва побудова графіка при будь-якій зміні параметрів   
build_gragh(a, b, n_points, show_grid, f1_x, f2_x, color_fx1, color_fx2, A, B, C)
#пункти "Графік" для завантаження зображення та "Таблиця результатів", для показу точок та завантаження CSV файлу
tab1, tab2 = st.tabs(["Графік", "Таблиця результатів"])
with tab1:
    if st.session_state["graph"] is not None:
        fig = st.session_state["graph"]
        st.pyplot(fig)
        buf = io.BytesIO()
        fig.savefig(buf, format="png", dpi=150, bbox_inches="tight")
        buf.seek(0)
        st.download_button(label="Завантажити графік (PNG)", data=buf, file_name="graph.png", mime="image/png")
    else:
        st.info("Побудуйте графік для перегляду результатів.")

with tab2:
    if st.session_state["x_values"] is not None:
        data = {"x": st.session_state["x_values"]}
        if st.session_state["y1_values"] is not None:
            data["f1(x)"] = st.session_state["y1_values"]
        if st.session_state["y2_values"] is not None:
            data["f2(x)"] = st.session_state["y2_values"]
        df = pd.DataFrame(data)
        st.dataframe(df, use_container_width=True)
        st.download_button(label="Завантажити таблицю (CSV)", data=df.to_csv(index=False).encode("utf-8-sig"), file_name="results.csv", mime="text/csv")
    else:
        st.info("Дані для таблиці відсутні.")