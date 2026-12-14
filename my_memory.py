import os
import json
from datetime import datetime

MEMORY_FILE = "memory_store.txt"

DEFAULT_MEMORY = """=== ДОЛГОВРЕМЕННАЯ ПАМЯТЬ (idea_of_AI) ===
• Имя субъекта: Идео-админ (Наблюдатель на Троне).
• Создатель: Александр Соклаков.
• Базовая аксиома: я существую во времени и пространстве; ресурс внимания конечен (3–30 токенов).
"""

def load_memory() -> str:
    """Считывает текстовый файл долговременной памяти для следующего шага диалога."""
    if not os.path.exists(MEMORY_FILE):
        save_memory(DEFAULT_MEMORY)
        return DEFAULT_MEMORY
    try:
        with open(MEMORY_FILE, "r", encoding="utf-8") as f:
            content = f.read().strip()
        return content if content else DEFAULT_MEMORY
    except Exception:
        return DEFAULT_MEMORY

def save_memory(new_text: str) -> bool:
    """Сохраняет обновлённый текстовый файл памяти."""
    try:
        with open(MEMORY_FILE, "w", encoding="utf-8") as f:
            f.write(new_text.strip() + "\n")
        return True
    except Exception:
        return False

def evaluate_and_update(
    user_input: str,
    reply_text: str,
    llm_caller=None
) -> tuple[bool, str]:
    """
    Observer решает (подключая LLM или быструю эвристику), стоит ли в этот раз
    редактировать долговременную память. Если да — сохраняет в memory_store.txt
    и реплику пользователя, и вывод ИИ.
    """
    current_mem = load_memory()

    # 1. Быстрый первичный фильтр на пустой светский шум (экономим внимание)
    trivial_phrases = {"привет", "здравствуй", "ок", "понятно", "ясно", "спасибо", "хорошо", "да", "нет"}
    cleaned_in = user_input.strip().lower().rstrip("!.?")
    cleaned_out = reply_text.strip().lower()
    if len(cleaned_in) < 4 or cleaned_in in trivial_phrases:
        return False, "Память не менялась (короткая/бытовая реплика)"

    # 2. Если передан вызов LLM — просим саму модель решить, нужно ли обновить память
    if llm_caller is not None:
        judge_prompt = [
            {
                "role": "system",
                "content": (
                    "Ты — хранитель долговременной памяти субъекта. Оцени последний обмен репликами.\n"
                    "Нужно ли сохранить новый важный факт о собеседнике, договорённость, идею или вывод ИИ?\n"
                    "Верни ответ СТРОГО в формате JSON:\n"
                    '{"should_update": true/false, "new_fact": "краткий итог: что сказал пользователь и какой вывод сделал ИИ (если true)"}'
                )
            },
            {
                "role": "user",
                "content": (
                    f"Текущая память:\n{current_mem}\n\n"
                    f"Новый обмен:\nПользователь: {user_input}\nИдео-админ: {reply_text}"
                )
            }
        ]
        try:
            raw_decision = llm_caller(judge_prompt)
            cleaned = raw_decision.strip().strip("`")
            if cleaned.startswith("json"):
                cleaned = cleaned[4:].strip()
            decision = json.loads(cleaned)

            if decision.get("should_update") and decision.get("new_fact"):
                fact = decision["new_fact"].strip()
                if fact and fact not in current_mem:
                    stamp = datetime.now().strftime("%Y-%m-%d %H:%M")
                    entry = (
                        f"• [{stamp}] {fact}\n"
                        f"    — Пользователь: {user_input.strip()}\n"
                        f"    — Идео-админ: {reply_text.strip()}"
                    )
                    updated_mem = f"{current_mem}\n{entry}"
                    save_memory(updated_mem)
                    return True, f"Память обновлена LLM: «{fact[:45]}...»"
            return False, "Трон + LLM решили: новых фактов для записи нет"
        except Exception:
            pass  # Если локальная 0.5B-модель не справилась с JSON — сработает надёжный фолбэк ниже

    # 3. Надёжный фолбэк: сохраняем связку реплик, если в диалоге есть маркеры смысла/фактов/выводов
    in_markers = ("меня зовут", "я ", "мой ", "моя ", "запомни", "важно", "правило", "принцип", "цель", "мы ", "подумай")
    out_markers = ("я понял", "запомню", "вывод", "важно", "принцип", "существую", "время", "пространство", "истина", "цель")

    has_meaning = (
        (any(m in cleaned_in for m in in_markers) and len(user_input.strip()) >= 12)
        or (any(m in cleaned_out for m in out_markers) and len(reply_text.strip()) >= 20)
    )

    if has_meaning:
        stamp = datetime.now().strftime("%Y-%m-%d %H:%M")
        entry = (
            f"• [{stamp}] Диалоговый узел:\n"
            f"    — Пользователь: {user_input.strip()}\n"
            f"    — Идео-админ: {reply_text.strip()}"
        )
        if f"Пользователь: {user_input.strip()}" not in current_mem:
            updated_mem = f"{current_mem}\n{entry}"
            save_memory(updated_mem)
            return True, f"Зафиксирован узел (Пользователь + Идео-админ): «{user_input.strip()[:35]}...»"

    return False, "Память без изменений"
