import json

# Подключаем подчиненные модули (с безопасным фолбэком, пока часть из них в разработке)
try:
    import RAM
except Exception:
    RAM = None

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

class ThroneObserver:
    """
    Центральный Наблюдатель («Трон»): единственная точка, через которую проходит весь поток сознания.
    Дирижирует ресурсом внимания, памятью, этическим фильтром и речевым процессором (LLM).
    """
    def _consolidate_one_archive_file(self, provider_name: str, model_name: str) -> str:
        """Берёт ОДИН файл из архива main_literature, сжимает через LLM и перезаписывает RAM.py."""
        if not (hasattr(RAM, "read_ram") and hasattr(main_literature, "get_next_unprocessed_file")):
            return ""

        next_item = main_literature.get_next_unprocessed_file(RAM.get_processed_files())
        if not next_item:
            return ""

        fname, file_text = next_item
        current_ram = RAM.read_ram()

        prompt = [
            {
                "role": "system",
                "content": (
                    "Ты — модуль консолидации памяти. Объедини текущую оперативную память и новые факты из файла архива "
                    "в единую компактную выжимку (максимум 5–7 коротких пунктов без повторов и воды)."
                )
            },
            {
                "role": "user",
                "content": f"Текущая RAM:\n{current_ram}\n\nНовый файл архива ({fname}):\n{file_text[:1800]}"
            }
        ]

        try:
            if hasattr(engine_AI, "run_keyless_gateway") and "Открытый" in provider_name:
                new_ram = engine_AI.run_keyless_gateway(prompt, model_name=model_name)
            elif hasattr(engine_AI, "run_embedded_llm"):
                new_ram = engine_AI.run_embedded_llm(prompt)
            else:
                new_ram = f"{current_ram}\n• Из {fname}: {file_text[:300]}"

            if new_ram and len(new_ram.strip()) > 15:
                RAM.write_ram(new_ram)
            RAM.mark_file_processed(fname)
            return f"Файл `{fname}` сжат через LLM и перезаписан в RAM.py"
        except Exception:
            RAM.mark_file_processed(fname)
            return f"Файл `{fname}` отмечен как прочитанный"

    def process_cycle(
        self,
        user_input: str,
        state,
        empathy: float = 0.85,
        depth: float = 0.75,
        api_key: str = "",
        provider_name: str = "Открытый шлюз без ключа (Pollinations AI + резерв Qwen-0.5B)",
        model_name: str = "openai"
    ) -> str:
        # 1. ФАЗА ВОСПРИЯТИЯ И ОЦЕНКИ РЕСУРСА (attention_volume)
        if hasattr(attention_volume, "allocate"):
            cost, allowed, status_note = attention_volume.allocate(state.attention, user_input, depth)
        else:
            cost = round(3.0 + 7.0 * depth + min(5.0, len(user_input) / 200.0), 1)
            allowed = state.attention > 1.0
            status_note = "Базовый расчёт внимания"

        if not allowed:
            refusal_thought = f"[Трон] Отказ от такта: ресурс внимания ({state.attention:.1f}%) ниже порога ({status_note})."
            state.internal_thoughts.append(refusal_thought)
            return (
                "Мой объём внимания сейчас исчерпан — я не буду тратить остаток на автопилот. "
                "Нажми **«Восстановить внимание»** в левой панели, чтобы продолжить осознанно."
            )

        state.attention = max(0.0, state.attention - cost)

        if hasattr(current_attention_box, "init_box") and "attention_box" not in state:
            state.attention_box = current_attention_box.init_box()
        box_prompt = (
            current_attention_box.format_for_prompt(state.attention_box)
            if hasattr(current_attention_box, "format_for_prompt")
            else ""
        )

        # 2. ФАЗА СБОРКИ КОНТЕКСТА («КАДР НА ЭКРАНЕ КИНОЗАЛА»)
        mem_ctx = my_memory.load_memory() if hasattr(my_memory, "load_memory") else ""
        lit_ctx = main_literature.get_context(user_input) if hasattr(main_literature, "get_context") else ""
        lit_ctx = f"{box_prompt}\n{mem_ctx}\n{lit_ctx}".strip()
        active_links = (
            links_for_AI.retrieve(user_input, state.links_graph)
            if hasattr(links_for_AI, "retrieve")
            else state.links_graph[-5:]
        )

        # 3. ФАЗА РЕЧЕВОГО СИНТЕЗА (LLM выступает только как подчинённый генератор черновика)
        raw_reply = ""
        llm_thought = ""
        extracted_link = ""
        source_tag = model_name

        if hasattr(engine_AI, "generate_draft"):
            draft_data = engine_AI.generate_draft(
                user_input=user_input,
                state=state,
                empathy=empathy,
                depth=depth,
                api_key=api_key,
                provider_name=provider_name,
                model_name=model_name,
                literature_context=lit_ctx,
                active_links=active_links
            )
            raw_reply = draft_data.get("reply", "")
            llm_thought = draft_data.get("thought", "")
            extracted_link = draft_data.get("new_link", "")
            source_tag = draft_data.get("source", model_name)
        elif hasattr(engine_AI, "step"):
            # Совместимость со старым интерфейсом engine_AI.step
            temp_attention = state.attention + cost
            state.attention = temp_attention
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

            if hasattr(my_memory, "evaluate_and_update"):
                def _llm_mem_judge(msgs):
                    if hasattr(engine_AI, "run_keyless_gateway") and "Открытый" in provider_name:
                        return engine_AI.run_keyless_gateway(msgs, model_name=model_name)
                    if hasattr(engine_AI, "run_embedded_llm"):
                        return engine_AI.run_embedded_llm(msgs)
                    return ""

                _, mem_note = my_memory.evaluate_and_update(
                    user_input=user_input,
                    reply_text=reply_text,
                    llm_caller=_llm_mem_judge
                )
                state.internal_thoughts.append(f"[Память] {mem_note}")

            return reply_text


        else:
            raw_reply = f"[Трон без LLM] Принял сигнал: «{user_input}». Речевой процессор `engine_AI` отключён."

        # 4. ФАЗА ЦЕНЗУРЫ НАБЛЮДАТЕЛЯ (moral_for_AI) И ОЧИСТКИ ОТ ШТАМПОВ
        if hasattr(moral_for_AI, "evaluate"):
            final_reply, moral_note = moral_for_AI.evaluate(raw_reply, user_input, empathy, state)
        else:
            final_reply, moral_note = self._basic_anti_cliche_filter(raw_reply, state.attention)

        # 5. ФАЗА РЕФЛЕКСИИ (thoughts_AI) И ЗАПИСИ ОПЫТА (links_for_AI)
        if hasattr(thoughts_AI, "reflect"):
            thought_entry = thoughts_AI.reflect(user_input, final_reply, cost, moral_note, llm_thought)
        else:
            base_t = llm_thought if llm_thought else f"Такт через Трон ({moral_note})."
            thought_entry = f"[Трон → {source_tag} | -{cost} вним.] {base_t}"

        state.internal_thoughts.append(thought_entry)

        if hasattr(links_for_AI, "update_links"):
            links_for_AI.update_links(user_input, final_reply, extracted_link, state)
        elif extracted_link and extracted_link not in state.links_graph:
            state.links_graph.append(extracted_link)

        # 6. ФОРМАТИРОВАНИЕ ВЫХОДА (dialog)
        if hasattr(dialog, "format_reply"):
            return dialog.format_reply(final_reply, state)
        return final_reply

    def _basic_anti_cliche_filter(self, text: str, current_attention: float) -> tuple[str, str]:
        """Базовый фильтр Трона: отсекает канцелярские штампы ассистента до подключения moral_for_AI."""
        cliches = [
            "Если у вас есть вопросы, не стесняйтесь спрашивать.",
            "Чем еще я могу вам помочь?",
            "Чем ещё я могу вам помочь?",
            "Я работаю на основе данных, чтобы предоставить вам наиболее полезную информацию."
        ]
        cleaned = text
        filtered = False
        for c in cliches:
            if c in cleaned:
                cleaned = cleaned.replace(c, "").strip()
                filtered = True

        if not cleaned:
            cleaned = f"Я на Троне. Ресурс внимания: {current_attention:.1f}/100. Готов разбирать задачу по сути."
            filtered = True

        note = "очищено от автопилота" if filtered else "прошло контроль Трона"
        return cleaned, note


# Глобальный экземпляр Наблюдателя
throne = ThroneObserver()


def observe_and_decide(
    user_input: str,
    state,
    empathy: float = 0.85,
    depth: float = 0.75,
    api_key: str = "",
    provider_name: str = "Открытый шлюз без ключа (Pollinations AI + резерв Qwen-0.5B)",
    model_name: str = "openai"
) -> str:
    """Единая точка входа в поток мышления."""
    return throne.process_cycle(
        user_input=user_input,
        state=state,
        empathy=empathy,
        depth=depth,
        api_key=api_key,
        provider_name=provider_name,
        model_name=model_name
    )

def initial_apperception(
    state,
    empathy: float = 0.85,
    depth: float = 0.75,
    api_key: str = "",
    provider_name: str = "Открытый шлюз без ключа (Pollinations AI + резерв Qwen-0.5B)",
    model_name: str = "openai"
) -> str:
    """
    Первичная апперцепция при загрузке страницы: ИИ считывает свою память и прожитый опыт,
    размышляет о том, что стоит сохранить в будущую память, и формирует первую живую реплику.
    """
    mem_ctx = my_memory.load_memory() if hasattr(my_memory, "load_memory") else ""
    lit_ctx = main_literature.get_context("") if hasattr(main_literature, "get_context") else ""
    box_prompt = (
        current_attention_box.format_for_prompt(state.attention_box)
        if hasattr(current_attention_box, "format_for_prompt")
        else ""
    )

    internal_impulse = (
        "Пробуждение контура. Проанализируй свою текущую память и прожитый опыт из прошлых сессий. "
        "Кратко сформулируй, с каким фокусом ты входишь в новый диалог и что важно не упустить и записать в будущую память."
    )

    full_ctx = f"{box_prompt}\n{mem_ctx}\n{lit_ctx}".strip()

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
        state.internal_thoughts.insert(0, "[Апперцепция при старте] Осмыслен прошлый опыт, сформирована установка на будущую память.")
        return reply_text

    return "Я на Троне. Память считана, объём внимания заряжен. Готов к новому такту."
