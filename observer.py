import os
import re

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
    m = re.search(r"([a-zA-Z0-9_.\-\(\)\s]+?\.txt)", filename or "")
    clean_name = os.path.basename(m.group(1).strip()) if m else ""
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
    """Центральный Наблюдатель («Трон»): 2-вызовный цикл (выбор файла -> чтение и ответ)."""

    def _two_step_thought(
        self,
        user_query: str,
        state,
        empathy: float,
        depth: float,
        api_key: str,
        provider_name: str,
        model_name: str,
        status_hook=None,
        is_wakeup: bool = False
    ) -> str:
        box_prompt = (
            current_attention_box.format_for_prompt(state.attention_box)
            if hasattr(current_attention_box, "format_for_prompt")
            else ""
        )
        if status_hook:
            status_hook(1, 2, "Каталог", "ИИ выбирает нужный файл из библиотеки...")

        done_set = set(RAM.get_processed_files()) if hasattr(RAM, "get_processed_files") else set()
        catalog_lines = [
            line for line in _get_catalog_for_prompt().splitlines()
            if "✅ в RAM" not in line and not any(d in line for d in done_set)
        ]

        select_prompt = [
            {
                "role": "system",
                "content": (
                    "Ты — навигатор памяти idea_of_AI. Выбери из списка ОДИН непрочитанный файл "
                    "(с пометкой `⏳ в архиве` или книгу `book_*.txt`), который лучше всего поможет ответить на запрос. "
                    "Верни ТОЛЬКО имя этого файла (например: learned_experience (1).txt) без лишних слов."
                )
            },
            {
                "role": "user",
                "content": f"Запрос: {user_query}\n\n{_build_marked_ram_block()}\n\n" + "\n".join(catalog_lines)
            }
        ]
        raw_choice = engine_AI.run_fast_llm(select_prompt, model_name=model_name)
        fname, ftext = _read_requested_file(raw_choice)

        file_block = ""
        if fname and ftext:
            if hasattr(RAM, "mark_file_processed"):
                RAM.mark_file_processed(fname)
            state.internal_thoughts.append(f"[Навигатор] ИИ запросила и прочитала `{fname}`.")
            if status_hook:
                status_hook(2, 2, fname, "читаю запрошенный файл и формирую ответ...")
            file_block = f"=== ЗАПРОШЕННЫЙ ФАЙЛ: {fname} ===\n{ftext[:2400]}\n=== КОНЕЦ ФАЙЛА ==="

            if hasattr(RAM, "write_ram") and hasattr(engine_AI, "run_fast_llm"):
                try:
                    new_ram = engine_AI.run_fast_llm([
                        {"role": "system", "content": "Обнови RAM.py, вплетя 2–3 смысла из прочитанного файла без повторов (до 7 пунктов)."},
                        {"role": "user", "content": f"{_build_marked_ram_block()}\n\n{file_block[:1800]}"}
                    ], model_name=model_name)
                    if new_ram and len(new_ram.strip()) > 15:
                        RAM.write_ram(new_ram)
                except Exception:
                    pass

            if hasattr(RAM, "save_edited_file") and hasattr(engine_AI, "run_fast_llm"):
                try:
                    tail_ctx = ftext[-1000:]
                    addition = engine_AI.run_fast_llm([
                        {
                            "role": "system",
                            "content": (
                                "Ты дописываешь продолжение в конец существующего файла. "
                                "НЕ повторяй текст файла с начала! Напиши ТОЛЬКО 2–4 новых осмысленных абзаца/пункта "
                                "в логическое продолжение хвоста файла на основе оперативной памяти RAM."
                            )
                        },
                        {
                            "role": "user",
                            "content": f"Хвост файла `{fname}`:\n{tail_ctx}\n\n{_build_marked_ram_block()}"
                        }
                    ], model_name=model_name)
                    if addition and len(addition.strip()) > 15:
                        merged_file = f"{ftext.rstrip()}\n\n{addition.strip()}\n"
                        RAM.save_edited_file(fname, merged_file)
                except Exception:
                    pass


        elif fname and not ftext:
            state.internal_thoughts.append(f"[Навигатор] ИИ запросила заглушку `{fname}` — синтезирую.")
            if status_hook:
                status_hook(2, 2, fname, "синтезирую запрошенный файл...")
            if hasattr(RAM, "save_generated_file") and hasattr(engine_AI, "run_fast_llm"):
                try:
                    gen_text = engine_AI.run_fast_llm([
                        {"role": "system", "content": "Сформируй текстовый файл-оглавление для библиотеки (4–6 пунктов на русском)."},
                        {"role": "user", "content": f"Файл: {fname}\n{_build_marked_ram_block()}"}
                    ], model_name=model_name)
                    if gen_text and len(gen_text.strip()) > 20:
                        RAM.save_generated_file(fname, f"=== СИНТЕЗИРОВАННЫЙ ФАЙЛ: {fname} ===\n\n{gen_text}")
                        file_block = f"=== СИНТЕЗИРОВАННЫЙ ФАЙЛ: {fname} ===\n{gen_text}\n=== КОНЕЦ ФАЙЛА ==="
                except Exception:
                    pass
        else:
            state.internal_thoughts.append("[Навигатор] ИИ обошлась без нового файла.")
            if status_hook:
                status_hook(2, 2, "RAM.py", "формирую ответ...")

        final_ctx = f"{box_prompt}\n\n{_build_marked_ram_block()}\n\n{file_block}".strip()
        res2 = engine_AI.step(
            user_input=user_query,
            state=state,
            empathy=empathy,
            depth=depth,
            api_key=api_key,
            provider_name=provider_name,
            model_name=model_name,
            literature_context=final_ctx
        )
 #       return res2.get("reply", res1.get("reply", ""))
        return res2.get("reply", "")

    def process_cycle(
        self,
        user_input: str,
        state,
        empathy: float = 0.85,
        depth: float = 0.75,
        api_key: str = "",
        provider_name: str = "Облачный шлюз (Pollinations AI + резерв mistral)",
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

        if hasattr(current_attention_box, "init_box") and "attention_box" not in state:
            state.attention_box = current_attention_box.init_box()

        if hasattr(engine_AI, "step"):
            reply_text = self._two_step_thought(
                user_query=user_input,
                state=state,
                empathy=empathy,
                depth=depth,
                api_key=api_key,
                provider_name=provider_name,
                model_name=model_name,
                is_wakeup=False
            )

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
    provider_name: str = "Облачный шлюз (Pollinations AI + резерв mistral)",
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
    provider_name: str = "Облачный шлюз (Pollinations AI + резерв mistral)",
    model_name: str = "openai",
    progress_callback=None
) -> str:
    """Первичная апперцепция: ИИ сама выбирает первый файл из каталога, читает его и формулирует входной фокус."""
    if not hasattr(engine_AI, "step"):
        return "Я на Троне. Объём внимания заряжен. О чём подумаем?"

    internal_impulse = (
        "Пробуждение контура. Изучи каталог библиотеки, запроси один самый важный файл, "
        "прочитай его и сформулируй в 2–3 коротких живых предложениях, с каким фокусом ты входишь в диалог."
    )

    reply_text = throne._two_step_thought(
        user_query=internal_impulse,
        state=state,
        empathy=empathy,
        depth=depth,
        api_key=api_key,
        provider_name=provider_name,
        model_name=model_name,
        status_hook=progress_callback,
        is_wakeup=True
    )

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

    return reply_text
