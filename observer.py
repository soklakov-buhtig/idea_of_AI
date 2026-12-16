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
    def run_batch_library_pass(
        self,
        query_text: str,
        passes: int = 5,
        generate_limit: int = 0,
        edit_existing: bool = False,
        status_hook=None
    ) -> tuple[list[str], str]:
        """
        Выполняет `passes` 3-файловых проходов по библиотеке быстрым Python-кодом,
        делает ОДНО пакетное сжатие в RAM.py и (опционально) синтезирует до `generate_limit` файлов.
        """
        notes = []
        if not (hasattr(RAM, "read_ram") and hasattr(main_literature, "navigate_three_files")):
            return notes, ""

        collected_chunks = []
        last_chunk = ""
        last_target_fname = ""
        

        # Фаза 1: быстрый сбор узлов без вызова нейросети
        for p in range(1, passes + 1):
            steps, missing_stubs = main_literature.navigate_three_files(query_text, RAM.get_processed_files())
            if not steps:
                break

            for m_file, m_hint in missing_stubs:
                if hasattr(RAM, "register_missing_file"):
                    RAM.register_missing_file(m_file, m_hint)

            for idx, (fname, ftext) in enumerate(steps, start=1):
                if status_hook:
                    status_hook(p, passes, fname, f"проход {p}/{passes}, шаг {idx}/3 — читаю узел...")
                RAM.mark_file_processed(fname)

            target_fname, target_text = steps[-1]
            last_target_fname = target_fname
            notes.append(f"[Проход {p}/{passes}] Прочитан `{target_fname}`")

            if len(steps) >= 2 and target_text:
                last_chunk = target_text
                block = f"--- Из {target_fname} ---\n{target_text[:600]}"
                if block not in collected_chunks:
                    collected_chunks.append(block)

        # Фаза 2: ОДИН вызов LLM для сжатия всех собранных узлов в RAM.py
        if collected_chunks and (hasattr(engine_AI, "run_fast_llm") or hasattr(engine_AI, "run_embedded_llm")):

#        if collected_chunks and hasattr(engine_AI, "run_embedded_llm"):
            if status_hook:
                status_hook(passes, passes, "RAM.py", "сжимаю собранный пакет в память...")
            current_ram = RAM.read_ram()
            merged_text = "\n\n".join(collected_chunks)
            draft_files = RAM.get_generated_files() if hasattr(RAM, "get_generated_files") else {}
            draft_ctx = "\n".join(draft_files.values())[:600]
            prompt = [
                {
                    "role": "system",
                    "content": (
                        "Ты — модуль консолидации памяти. Объедини главный вопрос субъекта, текущую оперативную память "
                        "и ключевые смыслы из пакета прочитанных узлов в единую компактную выжимку (5–7 коротких пунктов без повторов)."
                    )
                },
                {
                    "role": "user",
                    "content": f"Главный вопрос / черновик:\n{draft_ctx}\n\nТекущая RAM:\n{current_ram}\n\nПакет новых материалов:\n{merged_text[:3500]}"
                }
            ]

            try:
                caller = engine_AI.run_fast_llm if hasattr(engine_AI, "run_fast_llm") else engine_AI.run_embedded_llm
                new_ram = caller(prompt)

   #             new_ram = engine_AI.run_embedded_llm(prompt)

                if new_ram and len(new_ram.strip()) > 15:
                    RAM.write_ram(new_ram)
                    notes.append(f"RAM.py обновлена за 1 вызов ({len(collected_chunks)} узлов)")
            except Exception:
                pass

        # Фаза 3: синтез новых файлов из заглушек (только если generate_limit > 0)
        if generate_limit > 0 and hasattr(RAM, "get_missing_recommendations") and (hasattr(engine_AI, "run_fast_llm") or hasattr(engine_AI, "run_embedded_llm")):

#        if generate_limit > 0 and hasattr(RAM, "get_missing_recommendations") and hasattr(engine_AI, "run_embedded_llm"):
            missing_map = RAM.get_missing_recommendations()
            for g_file, g_hint in list(missing_map.items())[:generate_limit]:
                if status_hook:
                    status_hook(passes, passes, g_file, "синтезирую новый файл для библиотеки...")
                gen_prompt = [
                    {
                        "role": "system",
                        "content": (
                            "Ты — архитектор библиотеки знаний субъекта idea_of_AI. "
                            "Сформируй структурированный текстовый файл-оглавление (на русском языке, 4–6 кратких пунктов) "
                            "с базовыми понятиями и принципами по заданной теме."
                        )
                    },
                    {
                        "role": "user",
                        "content": f"Имя файла: {g_file}\nОписание: {g_hint}\nТекущая RAM:\n{RAM.read_ram()[:600]}"
                    }
                ]
                try:
                    caller = engine_AI.run_fast_llm if hasattr(engine_AI, "run_fast_llm") else engine_AI.run_embedded_llm
                    gen_text = caller(gen_prompt)

 #                   gen_text = engine_AI.run_embedded_llm(gen_prompt)
                    if gen_text and len(gen_text.strip()) > 20:
                        header = f"=== АВТОСГЕНЕРИРОВАННЫЙ ФАЙЛ БИБЛИОТЕКИ: {g_file} ===\nКонтекст: {g_hint}\n\n"
                        RAM.save_generated_file(g_file, header + gen_text.strip())
                        notes.append(f"✨ Синтезирован файл: `{g_file}`")
                except Exception:
                    pass

        # Фаза 4: редактирование существующего файла библиотеки (если edit_existing=True)
        if edit_existing and last_target_fname and last_chunk and hasattr(RAM, "save_edited_file") and (hasattr(engine_AI, "run_fast_llm") or hasattr(engine_AI, "run_embedded_llm")):

#        if edit_existing and last_target_fname and last_chunk and hasattr(RAM, "save_edited_file") and hasattr(engine_AI, "run_embedded_llm"):
            if status_hook:
                status_hook(passes, passes, last_target_fname, "редактирую существующий файл библиотеки...")
            edit_prompt = [
                {
                    "role": "system",
                    "content": (
                        "Ты — редактор библиотеки знаний субъекта idea_of_AI. "
                        "Сохрани исходную структуру файла, но дополни его 1–2 точными выводами из текущей оперативной памяти (RAM) "
                        "без повторов и воды."
                    )
                },
                {
                    "role": "user",
                    "content": f"Файл: {last_target_fname}\nТекущее содержимое:\n{last_chunk[:900]}\n\nОперативная память (RAM):\n{RAM.read_ram()[:500]}"
                }
            ]
            try:
                caller = engine_AI.run_fast_llm if hasattr(engine_AI, "run_fast_llm") else engine_AI.run_embedded_llm
                edited_text = caller(edit_prompt)

  #              edited_text = engine_AI.run_embedded_llm(edit_prompt)
                if edited_text and len(edited_text.strip()) > 20:
                    RAM.save_edited_file(last_target_fname, edited_text.strip())
                    notes.append(f"✏️ Подготовлена новая версия файла: `{last_target_fname}`")
            except Exception:
                pass

        
        return notes, last_chunk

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
