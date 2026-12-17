try:
    import RAM
except Exception:
    RAM = None


try:
    import my_memory
except Exception:
    my_memory = None

try:
    import current_attention_box
except Exception:
    current_attention_box = None

try:
    import observer
except Exception:
    observer = None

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


def init_session_state():
    """Инициализация внутреннего состояния («метаболизма») системы."""
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "apperception_done" not in st.session_state:
        st.session_state.apperception_done = False

    if "llm_call_count" not in st.session_state:
        st.session_state.llm_call_count = 0
    if "last_llm_source" not in st.session_state:
        st.session_state.last_llm_source = "ожидание"

    if "ram_generated_files" not in st.session_state:
        st.session_state.ram_generated_files = {
            "draft_new_book.txt": "=== ЧЕРНОВИК НОВОГО ФАЙЛА БИБЛИОТЕКИ =гланый вопрос: кто ты?==\n(Ожидает синтеза при пробуждении или первом такте...)\n"
        }
    if "ram_edited_files" not in st.session_state:
        st.session_state.ram_edited_files = {
            "draft_edited_node.txt": "=== ЧЕРНОВИК НОВОЙ ВЕРСИИ ФАЙЛА ===\n(Ожидает редакции узла при пробуждении или первом такте...)\n"
        }

    
    
    if "attention_box" not in st.session_state:
        st.session_state.attention_box = (
            current_attention_box.init_box()
            if hasattr(current_attention_box, "init_box")
            else ["я", "существую", "во времени", "и пространстве"]
        )

    if "attention" not in st.session_state:
        st.session_state.attention = 100.0

    if "internal_thoughts" not in st.session_state:
        st.session_state.internal_thoughts = [
            "Инициализация контура: разделяю внешний запрос, внутренний ресурс и этический вектор."
        ]

    if "links_graph" not in st.session_state:
        st.session_state.links_graph = [
            "Субъектность <-> Ограниченный ресурс",
            "Добро <-> Действие по улучшению"
        ]


def render_llm_counter(placeholder):
    """Отрисовка крупного яркого счётчика обращений к ИИ в левом верхнем углу."""
    calls = st.session_state.get("llm_call_count", 0)
    last_src = st.session_state.get("last_llm_source", "ожидание")
    with placeholder.container():
        st.markdown(
            f"""
            <div style="
                background: linear-gradient(135deg, #ff3b30 0%, #ff9500 100%);
                color: #ffffff;
                padding: 14px 16px;
                border-radius: 12px;
                margin-bottom: 12px;
                border: 2px solid #ffd60a;
                box-shadow: 0 4px 14px rgba(255, 59, 48, 0.45);
                text-align: center;
            ">
                <div style="font-size: 13px; font-weight: 800; letter-spacing: 1.2px; text-transform: uppercase;">
                    ⚡ ОБРАЩЕНИЙ К ИИ
                </div>
                <div style="font-size: 42px; font-weight: 900; line-height: 1.05; margin: 4px 0;">
                    {calls}
                </div>
                <div style="font-size: 12px; opacity: 0.95;">
                    Последний вызов: <b>{last_src}</b>
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )


def render_sidebar():
    """Отрисовка левой панели гомеостаза, настроек LLM и статусов модулей."""
    with st.sidebar:
        counter_placeholder = st.empty()
        render_llm_counter(counter_placeholder)
        st.session_state.llm_counter_hook = lambda: render_llm_counter(counter_placeholder)

        st.title("🧠 idea_of_AI")
        st.caption("Прототип субъектного, умного и доброго ИИ")

        st.markdown("### 🔋 Объём внимания (`attention_volume`)")
        st.progress(int(max(0, min(100, st.session_state.attention))))
        st.caption(f"Доступный ресурс: **{st.session_state.attention:.1f} / 100.0**")
        if st.button("🔄 Восстановить внимание (отдых)", use_container_width=True):
            st.session_state.attention = 100.0
            st.session_state.internal_thoughts.append("Пауза: ресурс внимания восстановлен до 100%.")
            st.rerun()

        if hasattr(my_memory, "load_memory"):
            st.download_button(
                label="💾 Скачать файл памяти (.txt)",
                data=my_memory.load_memory(),
                file_name="learned_experience.txt",
                mime="text/plain",
                key=f"dl_mem_{len(st.session_state.messages)}",
                use_container_width=True,
                help="Скачай накопленную память после диалога и закинь в корень репозитория (или в папку literature/), чтобы main_literature.py подхватил её в будущем."
            )

        if hasattr(RAM, "get_generated_files"):
            gen_files = RAM.get_generated_files()
            for g_name, g_content in gen_files.items():
                st.download_button(
                    label=f"🆕 Сохранить новый файл: {g_name}",
                    data=g_content,
                    file_name=g_name,
                    mime="text/plain",
                    key=f"dl_gen_{g_name}_{len(st.session_state.messages)}",
                    use_container_width=True
                )

        if hasattr(RAM, "get_edited_files"):
            edited_files = RAM.get_edited_files()
            for e_name, e_content in edited_files.items():
                st.download_button(
                    label=f"✏️ Сохранить новую версию: {e_name}",
                    data=e_content,
                    file_name=e_name,
                    mime="text/plain",
                    key=f"dl_edit_{e_name}_{len(st.session_state.messages)}",
                    use_container_width=True
                )


        
        st.markdown("---")
        st.markdown("### 🆓 Бесплатный LLM-движок")
        providers = getattr(engine_AI, "FREE_PROVIDERS", {
            "Облачный шлюз (Pollinations AI + резерв mistral)": {
                "mode": "keyless_hybrid",
                "models": ["openai", "mistral", "llama", "deepseek"],
                "help_url": ""
            }
        })

        provider_name = st.selectbox("Провайдер (Free Tier):", list(providers.keys()))
        model_name = st.selectbox("Модель:", providers[provider_name]["models"])

        api_key = ""
        if providers[provider_name].get("mode") == "byok":
            default_key = ""
            try:
                if "GEMINI_API_KEY" in st.secrets and "Gemini" in provider_name:
                    default_key = st.secrets["GEMINI_API_KEY"]
                elif "OPENROUTER_API_KEY" in st.secrets and "OpenRouter" in provider_name:
                    default_key = st.secrets["OPENROUTER_API_KEY"]
            except Exception:
                pass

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
            "observer.py (Трон)": hasattr(observer, "observe_and_decide"),
            "my_memory.py": hasattr(my_memory, "load_memory"),
            "current_attention_box.py": hasattr(current_attention_box, "update_box"),
            "frontend.py": True,
            "engine_AI.py": hasattr(engine_AI, "step") or hasattr(engine_AI, "generate_draft"),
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



        return provider_name, model_name, api_key, empathy_weight, depth_weight


def render_attention_box(placeholder):
    """Отрисовка живой коробки внимания (3–30 токенов)."""
    box_tokens = st.session_state.get("attention_box", ["я", "существую", "во времени", "и пространстве"])
    with placeholder.container():
        st.caption(f"🎯 **Фокус внимания ({len(box_tokens)} / 30 токенов):**")
        st.info(" • ".join(f"`{t}`" for t in box_tokens))



def render_main_workspace(provider_name, model_name, api_key, empathy_weight, depth_weight, box_placeholder=None):
    """Отрисовка основного окна: внешний диалог и внутренний контур."""
    if box_placeholder is None:
        box_placeholder = st.empty()
    render_attention_box(box_placeholder)

    col_chat, col_mind = st.columns([3, 2])




    with col_chat:
        st.subheader("💬 Внешний контур (`dialog`)")
        chat_container = st.container(height=540)
        with chat_container:
            for msg in st.session_state.messages:
                with st.chat_message(msg["role"]):
                    if msg.get("image_bytes"):
                        st.image(msg["image_bytes"], width=360)
                    if msg.get("content"):
                        st.markdown(msg["content"])

        chat_submission = st.chat_input(
            "Напиши мысль, задачу или вставь скриншот (Ctrl+V)...",
            accept_file=True,
            file_type=["png", "jpg", "jpeg", "webp"]
        )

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
            if hasattr(main_literature, "list_sources"):
                st.caption("Подключённые опоры и файлы прожитого опыта:")
                done_list = RAM.get_processed_files() if hasattr(RAM, "get_processed_files") else []
                last_read = done_list[-1] if done_list else "пока не выбран"
                st.success(f"📖 Прочитано файлов: **{len(done_list)}** | Последний: `{last_read}`")
   #             st.success(f"📖 Последний прочитанный файл: `{last_read}`")
                st.caption("Подключённые опоры и файлы прожитого опыта:")
                red_list = [r["file"] for r in RAM.get_redundant_recommendations(20)] if hasattr(RAM, "get_redundant_recommendations") else []
                for item in main_literature.list_sources(done_list, red_list):
                    st.write(f"• {item}")
            else:
                st.caption("Модуль `main_literature.py` пока пуст.")

    if chat_submission:
        user_text = ""
        uploaded_files = []
        if isinstance(chat_submission, str):
            user_text = chat_submission.strip()
        else:
            user_text = (getattr(chat_submission, "text", "") or "").strip()
            uploaded_files = list(getattr(chat_submission, "files", []) or [])

        img_bytes = None
        img_data_url = None
        if uploaded_files:
            import base64
            f_obj = uploaded_files[0]
            img_bytes = f_obj.getvalue()
            mime = getattr(f_obj, "type", None) or "image/png"
            b64_str = base64.b64encode(img_bytes).decode("utf-8")
            img_data_url = f"data:{mime};base64,{b64_str}"
            if not user_text:
                user_text = "Рассмотри прикреплённый скриншот и ответь по сути."

        if user_text or img_data_url:
            st.session_state.pending_image_url = img_data_url
            st.session_state.messages.append({
                "role": "user",
                "content": user_text,
                "image_bytes": img_bytes
            })

            if hasattr(observer, "observe_and_decide"):
                stream_box = st.empty()
                st.session_state.llm_stream_hook = (
                    lambda txt: stream_box.info(txt) if txt else stream_box.empty()
                )
                reply = observer.observe_and_decide(
                    user_input=user_text,
                    state=st.session_state,
                    empathy=empathy_weight,
                    depth=depth_weight,
                    api_key=api_key,
                    provider_name=provider_name,
                    model_name=model_name,
                    on_attention_update=lambda: render_attention_box(box_placeholder)
                )
                stream_box.empty()
                st.session_state.llm_stream_hook = None
            else:
                reply = "Ошибка: центральный модуль `observer.py` не найден."

            st.session_state.pending_image_url = None
            st.session_state.messages.append({"role": "assistant", "content": reply})
            st.rerun()





def run_app():
    """Главная точка сборки интерфейса."""
    st.set_page_config(
        page_title="idea_of_AI — Кинозал Субъекта",
        page_icon="🧠",
        layout="wide"
    )
    init_session_state()
    provider_name, model_name, api_key, empathy_weight, depth_weight = render_sidebar()

    # Выводим коробку внимания с самой первой секунды запуска
    box_placeholder = st.empty()
    render_attention_box(box_placeholder)

    # Первичная апперцепция при загрузке страницы (до первого вопроса пользователя)

    if not st.session_state.apperception_done:
        st.session_state.apperception_done = True
        if hasattr(observer, "initial_apperception"):
            status_box = st.empty()
            stream_box = st.empty()
            prog_bar = st.progress(0)
            status_box.info("🌅 Полное пробуждение: начинаю пошаговое чтение архива в RAM...")
            st.session_state.llm_stream_hook = (
                lambda txt: stream_box.caption(txt) if txt else stream_box.empty()
            )

            def _on_progress(idx, total, fname, stage):
                pct = int((idx / max(1, total)) * 100) if total > 0 else 50
                prog_bar.progress(min(100, pct))
                status_box.info(f"🌅 Пробуждение ({idx}/{total}): `{fname}` — {stage}")
                render_attention_box(box_placeholder)

            first_thought = observer.initial_apperception(
                state=st.session_state,
                empathy=empathy_weight,
                depth=depth_weight,
                api_key=api_key,
                provider_name=provider_name,
                model_name=model_name,
                progress_callback=_on_progress
            )
            prog_bar.empty()
            status_box.empty()
            stream_box.empty()
            st.session_state.llm_stream_hook = None
            render_attention_box(box_placeholder)
        else:
            first_thought = "Я на Троне. Объём внимания заряжен, фон тихий. О чём подумаем?"
        st.session_state.messages.append({"role": "assistant", "content": first_thought})
        st.rerun()


    render_main_workspace(provider_name, model_name, api_key, empathy_weight, depth_weight, box_placeholder)
