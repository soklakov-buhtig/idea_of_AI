import os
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
    Записывает каждый такт диалога (реплику пользователя и ответ Идео-админа)
    в файл memory_store.txt без фильтров.
    """
    current_mem = load_memory()
    stamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    entry = (
        f"• [{stamp}] Такт диалога:\n"
        f"    — Пользователь: {user_input.strip()}\n"
        f"    — Идео-админ: {reply_text.strip()}"
    )

    updated_mem = f"{current_mem}\n{entry}"
    save_memory(updated_mem)
    return True, f"Записан такт [{stamp}]"
