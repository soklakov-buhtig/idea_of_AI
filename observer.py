import json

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


class ThroneObserver:
    """Центральный Наблюдатель («Трон»): дирижирует вниманием, RAM.py, моралью и LLM."""

    def run_three_file_cycle(self, query_text: str, provider_name: str, model_name: str, status_hook=None) -> tuple[list[str], str]:
        """Считывает строго 3 файла по каталогу, обновляет RAM и синтезирует до 2 файлов из заглушек."""
        notes = []
        if not (hasattr(RAM, "read_ram") and hasattr(main_literature, "navigate_three_files")):
            return notes, ""

        steps, missing_stubs = main_literature.navigate_three_files(query_text, RAM.get_processed_files())
        combined_chunk = ""

        for idx, (fname, ftext) in enumerate(steps, start=1):
            if status_hook:
                status_hook(idx, len(steps), fname, "читаю узел библиотеки...")
            RAM.mark_file_processed(fname)
            notes.append(f"[Шаг {idx}/3] Прочитан `{fname}`")
            if idx == len(steps) and idx >= 2:
                combined_chunk = ftext

        for m_file, m_hint in missing_stubs:
            if hasattr(RAM, "register_missing_file"):
                RAM.register_missing_file(m_file, m_hint)
        if combined_chunk:
            current_ram = RAM.read_ram()
            prompt = [
                {
                    "role": "system",
                    "content": (
                        "Ты — модуль консолидации памяти. Объедини текущую оперативную память и ключевые смыслы "
                        "из прочитанного узла библиотеки в компактную выжимку (5–7 коротких пунктов без повторов)."
                    )
                },
                {
                    "role": "user",
                    "content": f"Текущая RAM:\n{current_ram}\n\nНовый материал:\n{combined_chunk[:1500]}"
                }
            ]
            if hasattr(engine_AI, "run_embedded_llm"):
                try:
                    new_ram = engine_AI.run_embedded_llm(prompt)
                    if new_ram and len(new_ram.strip()) > 15:
                        RAM.write_ram(new_ram)
                        notes.append("RAM.py перезаписана по 3-файловому переходу")
                except Exception:
                    pass

        if hasattr(RAM, "get_missing_recommendations") and hasattr(engine_AI, "run_embedded_llm"):
            missing_map = RAM.get_missing_recommendations()
            for g_file, g_hint in list(missing_map.items())[:2]:
                if status_hook:
                    status_hook(3, 3, g_file, "синтезирую новый файл для библиотеки...")
                gen_prompt = [
                    {
                        "role": "system",
                        "content": (
                            "Ты — архитектор библиотеки знаний субъекта idea_of_AI. "
                            "Сформируй структурированный текстовый файл-оглавление (на русском языке, 4–6 кратких пунктов) "
                            "с базовыми понятиями и принципами по заданной теме, чтобы положить его в библиотеку."
                        )
                    },
                    {
                        "role": "user",
                        "content": f"Имя файла: {g_file}\nОписание из каталога: {g_hint}\nТекущая RAM:\n{RAM.read_ram()[:600]}"
                    }
                ]
                try:
                    gen_text = engine_AI.run_embedded_llm(gen_prompt)
                    if gen_text and len(gen_text.strip()) > 20:
                        header = f"=== АВТОСГЕНЕРИРОВАННЫЙ ФАЙЛ БИБЛИОТЕКИ: {g_file} ===\nКонтекст: {g_hint}\n\n"
                        RAM.save_generated_file(g_file, header + gen_text.strip())
                        notes.append(f"✨ Синтезирован новый файл: `{g_file}`")
                except Exception:
                    pass

        return notes, combined_chunk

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
        for pass_idx in range(1, 6):
            step_notes, _ = self.run_three_file_cycle(user_input, provider_name, model_name)
            for n in step_notes:
                state.internal_thoughts.append(f"[Цикл {pass_idx}/5] {n}")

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
    chunk_text = ""
    all_notes = []

    for pass_idx in range(1, 2):
        def _on_step(idx, total, fname, stage, p=pass_idx):
            if progress_callback:
                progress_callback(p, 5, fname, f"проход {p}/5, шаг {idx}/3 — {stage}")

        step_notes, last_text = throne.run_three_file_cycle(
            query_text="психология внимание наблюдатель память субъект",
            provider_name=provider_name,
            model_name=model_name,
            status_hook=_on_step
        )
        if last_text:
            chunk_text = last_text
        all_notes.extend(step_notes)
        for n in step_notes:
            state.internal_thoughts.append(f"[Старт {pass_idx}/5] {n}")

    step_notes = all_notes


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
        missing_map = RAM.get_missing_recommendations() if hasattr(RAM, "get_missing_recommendations") else {}
        rec_items = list(gen_files.keys()) + list(missing_map.keys())
        if rec_items:
            rec_lines = "\n".join(f"• `{f}`" for f in rec_items[:4])
            header = (
                f"📚 **Ревизия библиотеки познания:** в первую очередь рекомендую дополнить файлы:\n"
                f"{rec_lines}\n"
                f"*(Первые {len(gen_files)} уже сгенерированы — кнопки скачивания в левой панели)*\n\n"
            )
            reply_text = header + reply_text

        return reply_text

    return "Я на Троне. Трёхфайловый проход по библиотеке завершён. О чём подумаем?"
