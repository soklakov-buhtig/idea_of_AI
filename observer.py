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
        """
        За один такт считывает строго 3 файла (Главный каталог -> Книга книг -> Книга/Опыт),
        обновляет RAM, фиксирует заглушки к дополнению и генерирует до 2 новых файлов.
        """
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
            # В RAM сжимаем только содержательный 3-й файл (или 2-й, если 3-го ещё нет)
            if idx == len(steps) and idx >= 2:
                combined_chunk = ftext

        # Регистрируем найденные заглушки в очередь рекомендаций
        for m_file, m_hint in missing_stubs:
            if hasattr(RAM, "register_missing_file"):
                RAM.register_missing_file(m_file, m_hint)

        # Сжимаем целевой узел в RAM.py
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
                        notes.append("RAM.py перезаписана на основе 3-файлового перехода")
                except Exception:
                    pass

        # Генерируем до 2 новых файлов для обнаруженных заглушек
        if hasattr(RAM, "get_missing_recommendations") and hasattr(engine_AI, "run_embedded_llm"):
            missing_map = RAM.get_missing_recommendations()
            to_generate = list(missing_map.items())[:2]
            for g_file, g_hint in to_generate:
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

        # Консолидируем 1 файл из архива в RAM.py и подаём ТОЛЬКО лёгкий контекст RAM
        ram_note, _ = self.consolidate_one_archive_file(provider_name, model_name)
        if ram_note:
            state.internal_thoughts.append(f"[RAM] {ram_note}")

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
    """Полное пробуждение: переваривает архив в RAM.py и вживую обновляет бокс внимания."""
    total_files = len(main_literature._find_all_archive_files()) if hasattr(main_literature, "_find_all_archive_files") else 0
    processed_count = 0

    while True:
        current_idx = processed_count + 1

        def _on_start(fname, stage):
            if progress_callback:
                progress_callback(current_idx, total_files, fname, stage)

        note, chunk_text = throne.consolidate_one_archive_file(provider_name, model_name, status_hook=_on_start)
        if not note:
            break

        processed_count += 1
        state.internal_thoughts.append(f"[RAM {processed_count}/{total_files}] {note}")

        # Обновляем токены в боксе внимания прямо на каждом прочитанном файле
        if hasattr(current_attention_box, "update_box") and chunk_text:
            state.attention_box = current_attention_box.update_box(
                current_tokens=state.get("attention_box", []),
                user_input=chunk_text[:300],
                reply_text=note,
                attention_level=state.attention,
                depth=depth
            )

        if progress_callback:
            progress_callback(processed_count, total_files, note, "готово")

    if progress_callback:
        progress_callback(total_files, total_files, "RAM.py", "формирую стартовую мысль...")

    ram_ctx = RAM.read_ram() if hasattr(RAM, "read_ram") else ""
    box_prompt = (
        current_attention_box.format_for_prompt(state.attention_box)
        if hasattr(current_attention_box, "format_for_prompt")
        else ""
    )

    internal_impulse = (
        "Пробуждение контура завершено. Весь архив опыта сжат в оперативную память (RAM). "
        "Сформулируй в 2–3 коротких живых предложениях, с каким фокусом и выводами ты входишь в новый диалог."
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
                user_input="пробуждение память будущее",
                reply_text=reply_text,
                attention_level=state.attention,
                depth=depth
            )
        state.internal_thoughts.insert(
            0, f"[Полная апперцепция] Переварено файлов архива в RAM: {processed_count}/{total_files}."
        )
        if hasattr(my_memory, "evaluate_and_update"):
            my_memory.evaluate_and_update(
                user_input="[Пробуждение контура]",
                reply_text=reply_text
            )
        recs = RAM.get_redundant_recommendations(limit=3) if hasattr(RAM, "get_redundant_recommendations") else []
        if recs:
            rec_lines = "\n".join(f"• `{r['file']}` — {r['reason']}" for r in recs)
            prune_header = (
                f"🧹 **Ревизия долговременной памяти (Бритва Оккама):** рекомендую удалить из архива:\n"
                f"{rec_lines}\n\n"
            )
            reply_text = prune_header + reply_text

        return reply_text

    return f"Я на Троне. Переварено файлов в RAM: {processed_count}/{total_files}. О чём подумаем?"

