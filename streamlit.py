import streamlit as st
import time

# Пытаемся импортировать модули по мере их заполнения (пока пустые — работают заглушки)
try:
    import engine_AI
except Exception:
    engine_AI = None

try:
    import attention_volume
except Exception:
    attention_volume = None

try:
    import moral_for_AI
except Exception:
    moral_for_AI = None

try:
    import intellegence_for_AI
except Exception:
    intellegence_for_AI = None

try:
    import thoughts_AI
except Exception:
    thoughts_AI = None

try:
    import links_for_AI
except Exception:
    links_for_AI = None

try:
    import main_literature
except Exception:
    main_literature = None

try:
    import dialog
except Exception:
    dialog = None


st.set_page_config(
    page_title="idea_of_AI — Кинозал Субъекта",
    page_icon="🧠",
    layout="wide"
)

# --- ИНИЦИАЛИЗАЦИЯ ВНУТРЕННЕГО СОСТОЯНИЯ («МЕТАБОЛИЗМ» СИСТЕМЫ) ---
if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "assistant", "content": "Я на Троне. Объём внимания заряжен, фон тихий. О чём подумаем?"}
    ]

if "attention" not in st.session_state:
    st.session_state.attention = 100.0  # Единицы внимания (ограниченный ресурс)

if "internal_thoughts" not in st.session_state:
    st.session_state.internal_thoughts = [
        "Инициализация контура: разделяю внешний запрос, внутренний ресурс и этический вектор."
    ]

if "links_graph" not in st.session_state:
    st.session_state.links_graph = ["Субъектность <-> Ограниченный ресурс", "Добро <-> Действие по улучшению"]


# --- ЛЕВАЯ ПАНЕЛЬ: ГОМЕОСТАЗ, ВНИМАНИЕ И МОРАЛЬНЫЙ КОМПАС ---
with st.sidebar:
    st.title("🧠 idea_of_AI")
    st.caption("Прототип субъектного, умного и доброго ИИ")

    st.markdown("### 🔋 Объём внимания (`attention_volume`)")
    st.progress(int(max(0, min(100, st.session_state.attention))))
    st.caption(f"Доступный ресурс: **{st.session_state.attention:.1f} / 100.0**")
    if st.button("🔄 Восстановить внимание (отдых)", use_container_width=True):
        st.session_state.attention = 100.0
        st.session_state.internal_thoughts.append("Пауза: ресурс внимания восстановлен до 100%.")
        st.rerun()

    st.markdown("---")
    st.markdown("### 🧭 Настройки контура")
    empathy_weight = st.slider("Вектор добра (`moral_for_AI`)", 0.0, 1.0, 0.85, 0.05)
    depth_weight = st.slider("Глубина анализа (`intellegence_for_AI`)", 0.0, 1.0, 0.75, 0.05)
    api_key = st.text_input("LLM API Key (опционально для движка)", type="password")

    st.markdown("---")
    st.markdown("### 🧩 Статус модулей")
    modules_status = {
        "engine_AI.py": hasattr(engine_AI, "step"),
        "attention_volume.py": hasattr(attention_volume, "allocate"),
        "moral_for_AI.py": hasattr(moral_for_AI, "evaluate"),
        "intellegence_for_AI.py": hasattr(intellegence_for_AI, "reason"),
        "thoughts_AI.py": hasattr(thoughts_AI, "reflect"),
        "links_for_AI.py": hasattr(links_for_AI, "update_links"),
        "main_literature.py": hasattr(main_literature, "get_context"),
        "dialog.py": hasattr(dialog, "format_reply"),
    }
    for mod_name, is_ready in modules_status.items():
        icon = "🟢" if is_ready else "⚪"
        st.text(f"{icon} {mod_name}")


# --- ОСНОВНОЕ ОКНО: ДИАЛОГ СЛЕВА, ВНУТРЕННИЙ МИР СПРАВА ---
col_chat, col_mind = st.columns([3, 2])

with col_chat:
    st.subheader("💬 Внешний контур (`dialog`)")
    chat_container = st.container(height=520)
    with chat_container:
        for msg in st.session_state.messages:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])

    user_input = st.chat_input("Напиши мысль, задачу или вопрос...")

with col_mind:
    st.subheader("👁️ Внутренний контур (`thoughts_AI` & `links`)")
    tab_thoughts, tab_links, tab_lit = st.tabs(["Поток мыслей", "Связи (`links`)", "Опоры (`literature`)"])

    with tab_thoughts:
        for t in reversed(st.session_state.internal_thoughts[-10:]):
            st.info(t)

    with tab_links:
        for link in st.session_state.links_graph:
            st.write(f"• {link}")

    with tab_lit:
        if hasattr(main_literature, "get_context"):
            st.write(main_literature.get_context())
        else:
            st.caption("Модуль `main_literature.py` пока пуст. Сюда подключим базовые принципы и тексты.")


# --- ОБРАБОТКА ШАГА МЫШЛЕНИЯ ---
if user_input:
    st.session_state.messages.append({"role": "user", "content": user_input})

    # Если подключён реальный движок engine_AI.step — вызываем его, иначе работает базовый каркас
    if hasattr(engine_AI, "step"):
        result = engine_AI.step(
            user_input=user_input,
            state=st.session_state,
            empathy=empathy_weight,
            depth=depth_weight,
            api_key=api_key
        )
        reply = result.get("reply", "")
    else:
        cost = round(3.0 + 7.0 * depth_weight, 1)
        st.session_state.attention = max(0.0, st.session_state.attention - cost)
        thought = (
            f"[Фон] Запрос: «{user_input[:40]}...» | Затрачено внимания: {cost} | "
            f"Мораль={empathy_weight}, Глубина={depth_weight}."
        )
        st.session_state.internal_thoughts.append(thought)
        st.session_state.links_graph.append(f"Запрос -> {user_input[:25]}")
        reply = (
            f"**[Каркас `streamlit.py` активен]** Принял: *{user_input}*.\n\n"
            f"Сейчас подключён базовый контур метаболизма (осталось **{st.session_state.attention:.1f}** ед. внимания). "
            f"Следующим шагом оживим `attention_volume.py`, `moral_for_AI.py` и `engine_AI.py`."
        )

    st.session_state.messages.append({"role": "assistant", "content": reply})
    st.rerun()

