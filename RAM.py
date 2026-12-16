import re
import streamlit as st

MAX_RAM_CHARS = 1200

DEFAULT_RAM = """[Оперативная память субъекта]
• Наблюдатель на Троне отделяет стимул, ресурс внимания (3–30 токенов) и речь.
• Добро — действие по переводу ситуации из «как есть» в «как должно быть».
• Бритва Оккама: не плоди лишних сущностей и повторов.
"""

def init_ram():
    """Инициализирует область оперативной памяти и реестр ревизии архива в ОЗУ."""
    if "ram_buffer" not in st.session_state:
        st.session_state.ram_buffer = DEFAULT_RAM.strip()
    if "ram_processed_files" not in st.session_state:
        st.session_state.ram_processed_files = []
    if "ram_seen_vocab" not in st.session_state:
        st.session_state.ram_seen_vocab = set(_extract_words(DEFAULT_RAM))
    if "ram_redundant_files" not in st.session_state:
        # Список словарей: [{"file": fname, "overlap": 0.82, "reason": "..."}]
        st.session_state.ram_redundant_files = []

def _extract_words(text: str) -> list[str]:
    return [w for w in re.findall(r"[а-яА-ЯёЁa-zA-Z]{4,}", text.lower())]

def read_ram() -> str:
    init_ram()
    return st.session_state.ram_buffer

def write_ram(new_content: str):
    init_ram()
    cleaned = new_content.strip()
    if len(cleaned) > MAX_RAM_CHARS:
        head = cleaned[:300]
        tail = cleaned[-(MAX_RAM_CHARS - 320):]
        cleaned = f"{head}\n...\n{tail}"
    st.session_state.ram_buffer = cleaned

def check_redundancy(filename: str, file_text: str) -> tuple[bool, float, str]:
    """
    Проверяет по Бритве Оккама, не плодит ли файл лишних сущностей.
    Возвращает (is_redundant, overlap_ratio, reason).
    """
    init_ram()
    words = _extract_words(file_text)
    if len(words) < 6:
        reason = "почти пустой файл без новых смыслов"
        _register_redundant(filename, 1.0, reason)
        return True, 1.0, reason

    unique_in_file = set(words)
    seen = st.session_state.ram_seen_vocab
    overlap = len(unique_in_file & seen) / max(1, len(unique_in_file))

    # Пополняем общий словарь увиденных смыслов
    st.session_state.ram_seen_vocab.update(unique_in_file)

    if overlap >= 0.62:
        pct = int(round(overlap * 100))
        reason = f"дублирует {pct}% уже известного в других файлах"
        _register_redundant(filename, overlap, reason)
        return True, overlap, reason

    return False, overlap, "несёт новые смыслы"

def _register_redundant(filename: str, overlap: float, reason: str):
    existing = [item["file"] for item in st.session_state.ram_redundant_files]
    if filename not in existing:
        st.session_state.ram_redundant_files.append({
            "file": filename,
            "overlap": overlap,
            "reason": reason
        })

def get_redundant_recommendations(limit: int = 3) -> list[dict]:
    """Возвращает топ 1–3 самых избыточных файлов для рекомендации к удалению."""
    init_ram()
    sorted_items = sorted(st.session_state.ram_redundant_files, key=lambda x: x["overlap"], reverse=True)
    return sorted_items[:limit]

def get_processed_files() -> list[str]:
    init_ram()
    return st.session_state.ram_processed_files

def mark_file_processed(filename: str):
    init_ram()
    if filename not in st.session_state.ram_processed_files:
        st.session_state.ram_processed_files.append(filename)

def register_missing_file(filename: str, context_hint: str = ""):
    """Добавляет файл из заглушки в очередь рекомендаций на дополнение."""
    init_ram()
    if "ram_missing_files" not in st.session_state:
        st.session_state.ram_missing_files = {}
    if filename not in st.session_state.ram_missing_files:
        st.session_state.ram_missing_files[filename] = context_hint.strip()

def get_missing_recommendations() -> dict[str, str]:
    """Возвращает словарь {имя_файла: описание_из_заглушки} файлов, которые стоит создать в первую очередь."""
    init_ram()
    return st.session_state.get("ram_missing_files", {})

def save_generated_file(filename: str, content: str):
    """Сохраняет сгенерированный ИИ файл в буфер для скачивания из интерфейса."""
    init_ram()
    if "ram_generated_files" not in st.session_state:
        st.session_state.ram_generated_files = {}
#    st.session_state.ram_generated_files[filename] = content.strip() + "\n"
    st.session_state.ram_generated_files = {filename: content.strip() + "\n"}

    # Убираем из очереди недостающих, так как он уже сгенерирован
    if "ram_missing_files" in st.session_state and filename in st.session_state.ram_missing_files:
        del st.session_state.ram_missing_files[filename]

def get_generated_files() -> dict[str, str]:
    """Возвращает словарь {имя_файла: содержимое} готовых новых файлов."""
    init_ram()
    return st.session_state.get("ram_generated_files", {})

def save_edited_file(filename: str, content: str):
    """Сохраняет отредактированную ИИ новую версию существующего файла библиотеки."""
    init_ram()
    if "ram_edited_files" not in st.session_state:
        st.session_state.ram_edited_files = {}
#    st.session_state.ram_edited_files[filename] = content.strip() + "\n"
    st.session_state.ram_edited_files = {filename: content.strip() + "\n"}


def get_edited_files() -> dict[str, str]:
    """Возвращает словарь {имя_файла: новое_содержимое} отредактированных файлов."""
    init_ram()
    return st.session_state.get("ram_edited_files", {})
