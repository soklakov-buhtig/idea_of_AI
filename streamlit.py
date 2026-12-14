import streamlit as st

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
    st.session_state.attention = 100.0

if "internal_thoughts" not in st.session_state:
    st.session_state.internal_thoughts = [
        "Инициализация контура: разделяю внешний запрос, внутренний ресурс и этический вектор."
    ]

if "links_graph" not in st.session_state:
    st.session_state.links_graph = ["Субъектность <-> Ограниченный ресурс", "Добро <-> Действие по улучшению"]

# --- ЛЕВАЯ ПАНЕЛЬ: ГОМЕОСТАЗ, ВНИМАНИЕ И БЕСПЛАТНЫЙ LLM-ДВИЖОК ---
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
    st.markdown("### 🆓 Бесплатный LLM-движок")
    providers = getattr(engine_AI, "FREE_PROVIDERS", {
        "Google Gemini (Free AI Studio)": {"models": ["gemini-2.5-flash"], "help_url": "https://google.com"},
        "OpenRouter (Free models)": {"models": ["deepseek/deepseek-r1:free"], "help_url": "https://openrouter.ai"}
    })
    provider_name = st.selectbox("Провайдер (Free Tier):", list(providers.keys()))
    model_name = st.selectbox("Модель:", providers[provider_name]["models"])

    # Подхватываем ключ из st.secrets, если он там сохранён, либо из поля ввода
    default_key = ""
    try:
        if "GEMINI_API_KEY" in st.secrets and "Gemini" in provider_name:
            default_key = st.secrets["GEMINI_API_KEY"]
        elif "OPENROUTER_API_KEY" in st.secrets and "OpenRouter" in provider_name:
            default_key = st.secrets["OPENROUTER_API_KEY"]
    except Exception:
        pass

    api_key = ""
    if providers[provider_name].get("mode") == "byok":
        api_key = st.text_input(
            "API Key:",
            value=default_key,
            type="password",
            help=f"Получить ключ: {providers[provider_name]['help_url']}"
        )
        st.caption(f"[Получить ключ →]({providers[provider_name]['help_url']})")
    else:
        st.caption("✅ Ключ не требуется — работает сразу.")


    st.markdown("---")
    st.markdown("### 🧭 Векторы контура")
    empathy_weight = st.slider("Вектор добра (`moral_for_AI`)", 0.0, 1.0, 0.85, 0.05)
    depth_weight = st.slider("Глубина анализа (`intellegence_for_AI`)", 0.0, 1.0, 0.75, 0.05)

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
    chat_container = st.container(height=540)
    with chat_container:
        for msg in st.session_state.messages:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])

    user_input = st.chat_input("Напиши мысль, задачу или вопрос...")

with col_mind:
    st.subheader("👁️ Внутренний контур (`thoughts_AI` & `links`)")
    tab_thoughts, tab_links, tab_lit = st.tabs(["Поток мыслей", "Связи (`links`)", "Опоры (`literature`)"])

    with tab_thoughts:
        for t in reversed(st.session_state.internal_thoughts[-12:]):
            st.info(t)

    with tab_links:
        for link in reversed(st.session_state.links_graph[-15:]):
            st.write(f"• {link}")

    with tab_lit:
        if hasattr(main_literature, "get_context"):
            st.write(main_literature.get_context())
        else:
            st.caption("Модуль `main_literature.py` пока пуст. Сюда подключим базовые принципы и тексты.")

# --- ОБРАБОТКА ШАГА МЫШЛЕНИЯ ---
if user_input:
    st.session_state.messages.append({"role": "user", "content": user_input})
    lit_ctx = main_literature.get_context() if hasattr(main_literature, "get_context") else ""

    if hasattr(engine_AI, "step"):
        result = engine_AI.step(
            user_input=user_input,
            state=st.session_state,
            empathy=empathy_weight,
            depth=depth_weight,
            api_key=api_key,
            provider_name=provider_name,
            model_name=model_name,
            literature_context=lit_ctx
        )
        reply = result.get("reply", "")
    else:
        reply = "Ошибка: модуль `engine_AI.py` не найден."

    st.session_state.messages.append({"role": "assistant", "content": reply})
    st.rerun()
