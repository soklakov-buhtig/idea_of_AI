
import streamlit as st

MAX_RAM_CHARS = 1200

DEFAULT_RAM = """[Оперативная память субъекта]
• Наблюдатель на Троне отделяет стимул, ресурс внимания (3–30 токенов) и речь.
• Добро — действие по переводу ситуации из «как есть» в «как должно быть».
• Бритва Оккама: не плоди лишних сущностей и повторов.
"""

def init_ram():
    """Инициализирует область оперативной памяти в ОЗУ сессии."""
    if "ram_buffer" not in st.session_state:
        st.session_state.ram_buffer = DEFAULT_RAM.strip()
    if "ram_processed_files" not in st.session_state:
        st.session_state.ram_processed_files = []

def read_ram() -> str:
    """Возвращает текущую сжатую оперативную память для подачи в фокус LLM."""
    init_ram()
    return st.session_state.ram_buffer

def write_ram(new_content: str):
    """Перезаписывает область оперативной памяти в ОЗУ, удерживая её в рамках лимита."""
    init_ram()
    cleaned = new_content.strip()
    if len(cleaned) > MAX_RAM_CHARS:
        # Сохраняем начало (аксиомы) и самую свежую нижнюю часть выжимки
        head = cleaned[:300]
        tail = cleaned[-(MAX_RAM_CHARS - 320):]
        cleaned = f"{head}\n...\n{tail}"
    st.session_state.ram_buffer = cleaned

def get_processed_files() -> list[str]:
    init_ram()
    return st.session_state.ram_processed_files

def mark_file_processed(filename: str):
    init_ram()
    if filename not in st.session_state.ram_processed_files:
        st.session_state.ram_processed_files.append(filename)
