import pandas as pd
import streamlit as st
from fuzzywuzzy import fuzz

st.set_page_config(page_title="Помощник на учители", layout="wide")
st.title("Помощник на учители")

# Инициализация на състоянието
if "lessons" not in st.session_state:
    st.session_state.lessons = []

if "grades" not in st.session_state:
    st.session_state.grades = []

if "chat_history" not in st.session_state:
    st.session_state.chat_history = [
        {
            "role": "assistant",
            "content": "Здравейте! Аз съм вашият локален асистент. Питайте ме за: план на урок, идеи за тестове, критерии за оценяване, контролни или справки за въведените ученици и уроци!",
        }
    ]


# Локална функция за чатбота без API ключ
def get_bot_response(user_text):
    text = user_text.lower()

    # Проверка за специфични теми чрез съвпадение на думи (fuzzy matching)
    if any(
        fuzz.partial_ratio(w, text) > 80
        for w in ["план", "структура", "час", "урок", "подготовка"]
    ):
        return (
            "📋 **Предложен план за учебен час (45 минути):**\n\n"
            "1. **Въведение & актуализация (5 мин):** Преглед на предишния материал и кратка мотивационна задача.\n"
            "2. **Нов материал (20 мин):** Представяне на основните понятия с графики/примери на дъската.\n"
            "3. **Практическа работа (15 мин):** Самостоятелно решаване на задачи или работа по двойки.\n"
            "4. **Обобщение & Домашно (5 мин):** Задаване на въпроси за проверка и обобщение на ключовите точки."
        )

    elif any(
        fuzz.partial_ratio(w, text) > 80
        for w in ["тест", "контролна", "въпрос", "задача", "изпит"]
    ):
        return (
            "📝 **Идеи за съставяне на контролно / тест:**\n\n"
            "• **Част А (Затворени въпроси):** 5-10 въпроса с избор от 4 отговора за бърза проверка на знанията.\n"
            "• **Част Б (Кратък отговор):** 3-4 задачи/въпроса, изискващи дефиниция или кратко изчисление.\n"
            "• **Част В (Разширен отговор):** 1 по-сложна задача за пълно решение или кратка есеистична задача.\n\n"
            "💡 *Съвет: Разпределете точките предварително (напр. 40% за А, 40% за Б, 20% за В).*"
        )

    elif any(
        fuzz.partial_ratio(w, text) > 80
        for w in ["критерии", "оценка", "оценяване", "скала", "бележка"]
    ):
        return (
            "🎯 **Примерна скала за оценяване (в проценти):**\n\n"
            "• **Отличен (6):** 90% – 100%\n"
            "• **Много добър (5):** 75% – 89%\n"
            "• **Добър (4):** 60% – 74%\n"
            "• **Среден (3):** 40% – 59%\n"
            "• **Слаб (2):** под 40%"
        )

    elif any(
        fuzz.partial_ratio(w, text) > 80
        for w in ["ученик", "ученици", "оценки", "дневник", "справка", "среден"]
    ):
        num_lessons = len(st.session_state.lessons)
        num_grades = len(st.session_state.grades)
        if num_grades > 0:
            df_g = pd.DataFrame(st.session_state.grades)
            avg_all = df_g["Оценка"].mean()
            return (
                f"📊 **Текуща статистика в системата:**\n\n"
                f"• Въведени уроци: **{num_lessons}**\n"
                f"• Въведени оценки: **{num_grades}**\n"
                f"• Среден успех на всички въведени ученици: **{avg_all:.2f}**"
            )
        else:
            return f"📊 В момента имате въведени **{num_lessons}** урока и **0** оценки. Въведете оценки в таб 'Ученици и оценки', за да видите статистика."

    elif any(
        fuzz.partial_ratio(w, text) > 80
        for w in ["здравей", "здрасти", "привет", "добър ден"]
    ):
        return "Здравейте! С какво мога да ви помогна днес във връзка с уроците, оценките или планирането на часовете?"

    else:
        return (
            f"Разбрах вашия въпрос: **„{user_text}“**\n\n"
            "Ето какво мога да генерирам като асистент:\n"
            "• Напишете **'план'** за идея за структура на час.\n"
            "• Напишете **'тест'** за примерна структура на контролна работа.\n"
            "• Напишете **'критерии'** за примерна скала за оценяване.\n"
            "• Напишете **'справка'** за преглед на въведените от вас оценки и уроци."
        )


tab1, tab2, tab3 = st.tabs(["📚 Уроци", "🎓 Ученици и оценки", "🤖 Чатбот"])

# --- РАЗДЕЛ 1: УРОЦИ ---
with tab1:
    st.header("Въвеждане на уроци")

    with st.form("lesson_form", clear_on_submit=True):
        col1, col2 = st.columns(2)
        with col1:
            subject = st.text_input(
                "Предмет", placeholder="Напр. Математика, Информатика, История"
            )
            grade_level = st.text_input("Клас", placeholder="Напр. 9.а")
        with col2:
            topic = st.text_input(
                "Тема на урока", placeholder="Напр. Линейни функции"
            )
            lesson_date = st.date_input("Дата")

        notes = st.text_area(
            "Бележки / цели на урока",
            placeholder="Кратък план, домашна или важни акценти...",
        )
        submitted_lesson = st.form_submit_button("Запази урока")

        if submitted_lesson:
            if subject.strip() and topic.strip():
                st.session_state.lessons.append(
                    {
                        "Дата": str(lesson_date),
                        "Клас": grade_level.strip(),
                        "Предмет": subject.strip(),
                        "Тема": topic.strip(),
                        "Бележки": notes.strip(),
                    }
                )
                st.success("Урокът е добавен успешно!")
            else:
                st.warning("Моля, въведете поне предмет и тема на урока.")

    st.subheader("Списък с въведени уроци")
    if st.session_state.lessons:
        st.dataframe(
            pd.DataFrame(st.session_state.lessons), use_container_width=True
        )
    else:
        st.info("Все още няма въведени уроци.")

# --- РАЗДЕЛ 2: УЧЕНИЦИ И ОЦЕНКИ ---
with tab2:
    st.header("Въвеждане на ученици и оценки")

    lesson_options = [
        f"{item['Клас']} | {item['Предмет']} – {item['Тема']}"
        for item in st.session_state.lessons
    ]

    with st.form("grade_form", clear_on_submit=True):
        col1, col2, col3 = st.columns(3)
        with col1:
            student_name = st.text_input(
                "Име на ученика", placeholder="Напр. Иван Петров"
            )
        with col2:
            score = st.number_input(
                "Оценка (2.00 – 6.00)",
                min_value=2.0,
                max_value=6.0,
                value=5.5,
                step=0.25,
            )
        with col3:
            if lesson_options:
                selected_lesson = st.selectbox("Свързан урок", lesson_options)
            else:
                selected_lesson = st.text_input(
                    "Тема / изпитване", placeholder="Напр. Контролна работа №1"
                )

        comment = st.text_input("Коментар към оценката", placeholder="По избор...")
        submitted_grade = st.form_submit_button("Добави оценка")

        if submitted_grade:
            if student_name.strip():
                st.session_state.grades.append(
                    {
                        "Ученик": student_name.strip(),
                        "Урок / Изпитване": selected_lesson,
                        "Оценка": float(score),
                        "Коментар": comment.strip(),
                    }
                )
                st.success("Оценката е записана!")
            else:
                st.warning("Моля, въведете име на ученика.")

    st.subheader("Дневник с оценки")
    if st.session_state.grades:
        grades_df = pd.DataFrame(st.session_state.grades)
        st.dataframe(grades_df, use_container_width=True)

        avg_by_student = (
            grades_df.groupby("Ученик", as_index=False)["Оценка"]
            .mean()
            .round(2)
            .rename(columns={"Оценка": "Среден успех"})
        )
        st.subheader("Среден успех по ученик")
        st.dataframe(avg_by_student, use_container_width=True)
    else:
        st.info("Все още няма въведени оценки.")

# --- РАЗДЕЛ 3: ЧАТБОТ ---
with tab3:
    st.header("🤖 Чатбот помощник за учители (Без API ключ)")
    st.caption("Чатботът работи с локална Python библиотека за търсене на думи и теми.")

    for msg in st.session_state.chat_history:
        with st.chat_message(msg["role"]):
            st.write(msg["content"])

    user_prompt = st.chat_input("Попитайте за план, тест, критерии или статистика...")

    if user_prompt:
        st.session_state.chat_history.append({"role": "user", "content": user_prompt})
        with st.chat_message("user"):
            st.write(user_prompt)

        # Генериране на отговор без външно API
        bot_reply = get_bot_response(user_prompt)

        st.session_state.chat_history.append({"role": "assistant", "content": bot_reply})
        with st.chat_message("assistant"):
            st.write(bot_reply)
