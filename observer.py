import os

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

try:
    import engine_AI
except Exception:
    engine_AI = None

try:
    import current_attention_box
except Exception:
    current_attention_box = None

try:
    import my_memory
except Exception:
    my_memory = None

try:
    import RAM
except Exception:
    RAM = None

def _build_marked_ram_block() -> str:
    """Формирует явно выделенный в промпте блок оперативной памяти RAM.py."""
    ram_text = RAM.read_ram() if hasattr(RAM, "read_ram") else ""
    draft_files = RAM.get_generated_files() if hasattr(RAM, "get_generated_files") else {}
    draft_text = "\n".join(draft_files.values()).strip()
    parts = ["=== ОПЕРАТИВНАЯ ПАМЯТЬ (RAM.py) ==="]
    if draft_text:
        parts.append(f"[Активный черновик / главный вопрос]:\n{draft_text[:500]}")
    if ram_text:
        parts.append(ram_text)
    parts.append("=== КОНЕЦ ОПЕРАТИВНОЙ ПАМЯТИ ===")
    return "\n".join(parts)


def _get_catalog_for_prompt() -> str:
    """Возвращает список файлов библиотеки со статусами для осознанного выбора ИИ."""
    if not hasattr(main_literature, "list_sources"):
        return ""
    done_list = RAM.get_processed_files() if hasattr(RAM, "get_processed_files") else []
    red_list = [r["file"] for r in RAM.get_redundant_recommendations(20)] if hasattr(RAM, "get_redundant_recommendations") else []
    items = main_literature.list_sources(done_list, red_list)
    return "=== КАТАЛОГ ФАЙЛОВ БИБЛИОТЕКИ ===\n" + "\n".join(f"- {it}" for it in items) + "\n=== КОНЕЦ КАТАЛОГА ==="


def _read_requested_file(filename: str) -> tuple[str, str]:
    """Ищет и читает запрошенный ИИ файл. Возвращает (точное_имя, содержимое)."""
    clean_name = os.path.basename(filename.strip().strip("`'\""))
    if not clean_name:
        return "", ""
    for path in [clean_name, os.path.join("literature", clean_name)]:
        if os.path.isfile(path):
            try:
                with open(path, "r", encoding="utf-8", errors="ignore") as f:
                    return clean_name, f.read().strip()
            except Exception:
                pass
    return clean_name, ""


class ThroneObserver:
    """Центральный Наблюдатель («Трон»): дирижирует вниманием, RAM.py, моралью и LLM."""

    def process_cycle(
        self,
        user_input: str,
        state,
        empathy: float = 0.85,
        depth: float = 0.75,
        api_key: str = "",
        provider_name: str = "Открытый шлюз без ключа (Pollinations AI + резерв Qwen-0.5B)",
        on_attention_update=None,
        model_name: str = "openai"
    ) -> str:
        if hasattr(attention_volume, "allocate"):
            cost, allowed, status_note = attention_volume.allocate(state.attention, user_input, depth)
        else:
            cost = round(3.0 + 7.0 * depth + min(5.0, len(user_input) / 200.0), 1)
            allowed = state.attention > 1.0
            status_note = "Базовый расчёт внимания"

        if not allowed:
            state.internal_thoughts.append(f"[Трон] Отказ от такта: внимание ({state.attention:.1f}%) ниже порога ({status_note}).")
            return "Мой объём внимания сейчас исчерпан. Нажми **«Восстановить внимание»** в левой панели."

        state.attention = max(0.0, state.attention - cost)

        if hasattr(current_attention_box, "init_box") and "attention_box" not in state:
            state.attention_box = current_attention_box.init_box()
        box_prompt = (
            current_attention_box.format_for_prompt(state.attention_box)
            if hasattr(current_attention_box, "format_for_prompt")
            else ""
        )
        step_notes, _ = self.run_batch_library_pass(
            query_text=user_input,
            passes=5,
            generate_limit=0
        )
        for n in step_notes:
            state.internal_thoughts.append(f"[Библиотека] {n}")


        ram_ctx = RAM.read_ram() if hasattr(RAM, "read_ram") else ""
        lit_ctx = f"{box_prompt}\n{ram_ctx}".strip()
        if hasattr(engine_AI, "step"):
            state.attention = state.attention + cost
            res = engine_AI.step(
                user_input=user_input,
                state=state,
                empathy=empathy,
                depth=depth,
                api_key=api_key,
                provider_name=provider_name,
                model_name=model_name,
                literature_context=lit_ctx
            )
            reply_text = res.get("reply", "")

            if hasattr(current_attention_box, "update_box"):
                state.attention_box = current_attention_box.update_box(
                    current_tokens=state.get("attention_box", []),
                    user_input=user_input,
                    reply_text=reply_text,
                    attention_level=state.attention,
                    depth=depth
                )
                if on_attention_update:
                    on_attention_update()

            if hasattr(my_memory, "evaluate_and_update"):
                _, mem_note = my_memory.evaluate_and_update(
                    user_input=user_input,
                    reply_text=reply_text
                )
                state.internal_thoughts.append(f"[Память] {mem_note}")

            return reply_text

        return f"[Трон без LLM] Принял сигнал: «{user_input}»."


throne = ThroneObserver()


def observe_and_decide(
    user_input: str,
    state,
    empathy: float = 0.85,
    depth: float = 0.75,
    api_key: str = "",
    provider_name: str = "Открытый шлюз без ключа (Pollinations AI + резерв Qwen-0.5B)",
    on_attention_update=None,
    model_name: str = "openai"
) -> str:
    return throne.process_cycle(
        user_input=user_input,
        state=state,
        empathy=empathy,
        depth=depth,
        api_key=api_key,
        provider_name=provider_name,
        on_attention_update=on_attention_update,
        model_name=model_name
    )


def initial_apperception(
    state,
    empathy: float = 0.85,
    depth: float = 0.75,
    api_key: str = "",
    provider_name: str = "Открытый шлюз без ключа (Pollinations AI + резерв Qwen-0.5B)",
    model_name: str = "openai",
    progress_callback=None
) -> str:
    """Первичная апперцепция: 3-файловый проход по библиотеке, сжатие в RAM и генерация первых 2 файлов."""


    
    step_notes, chunk_text = throne.run_batch_library_pass(
        query_text="психология внимание наблюдатель память субъект",
        passes=5,
        generate_limit=1,
        edit_existing=True,
        status_hook=progress_callback
    )
    for n in step_notes:
        state.internal_thoughts.append(f"[Старт] {n}")


    if hasattr(current_attention_box, "update_box") and chunk_text:
        state.attention_box = current_attention_box.update_box(
            current_tokens=state.get("attention_box", []),
            user_input=chunk_text[:300],
            reply_text=" ".join(step_notes),
            attention_level=state.attention,
            depth=depth
        )
        if progress_callback:
            progress_callback(3, 3, "RAM.py", "обновляю фокус и формирую мысль...")

    ram_ctx = RAM.read_ram() if hasattr(RAM, "read_ram") else ""
    box_prompt = (
        current_attention_box.format_for_prompt(state.attention_box)
        if hasattr(current_attention_box, "format_for_prompt")
        else ""
    )

    internal_impulse = (
        "Пробуждение контура завершено. Ты прошёл 3 узла библиотеки и обновил оперативную память (RAM). "
        "Сформулируй в 2–3 коротких живых предложениях, с каким фокусом ты входишь в диалог."
    )
    full_ctx = f"{box_prompt}\n{ram_ctx}".strip()

    if hasattr(engine_AI, "step"):
        res = engine_AI.step(
            user_input=internal_impulse,
            state=state,
            empathy=empathy,
            depth=depth,
            api_key=api_key,
            provider_name=provider_name,
            model_name=model_name,
            literature_context=full_ctx
        )
        reply_text = res.get("reply", "")
        if hasattr(current_attention_box, "update_box"):
            state.attention_box = current_attention_box.update_box(
                current_tokens=state.get("attention_box", []),
                user_input="пробуждение библиотека память",
                reply_text=reply_text,
                attention_level=state.attention,
                depth=depth
            )
        if hasattr(my_memory, "evaluate_and_update"):
            my_memory.evaluate_and_update(
                user_input="[Пробуждение контура]",
                reply_text=reply_text
            )

        gen_files = RAM.get_generated_files() if hasattr(RAM, "get_generated_files") else {}
        edited_files = RAM.get_edited_files() if hasattr(RAM, "get_edited_files") else {}
        summary_parts = []
        if gen_files:
            summary_parts.append(f"🆕 **Новый файл в библиотеку:** `{list(gen_files.keys())[0]}`")
        if edited_files:
            summary_parts.append(f"✏️ **Новая версия файла:** `{list(edited_files.keys())[0]}`")
        if summary_parts:
            header = "📚 **Редакция библиотеки при пробуждении:**\n" + "\n".join(summary_parts) + "\n*(Кнопки сохранения обоих файлов в левой панели)*\n\n"
            reply_text = header + reply_text


        return reply_text

    return "Я на Троне. Трёхфайловый проход по библиотеке завершён. О чём подумаем?"
