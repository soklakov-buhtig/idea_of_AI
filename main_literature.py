import os
import glob

ROOT_PATTERNS = ["learned_experience*.txt", "experience*.txt"]
LITERATURE_DIR = "literature"

def _find_all_archive_files() -> list[str]:
    """Находит все файлы долговременного архива в корне и в папке literature/."""
    found = []
    for pattern in ROOT_PATTERNS:
        for path in sorted(glob.glob(pattern)):
            if os.path.isfile(path) and path not in found:
                found.append(path)

    if os.path.isdir(LITERATURE_DIR):
        for path in sorted(glob.glob(os.path.join(LITERATURE_DIR, "*.*"))):
            if path.endswith((".txt", ".md")) and path not in found:
                found.append(path)
    return found

def get_next_unprocessed_file(processed_list: list[str]) -> tuple[str, str] | None:
    """
    Возвращает (имя_файла, содержимое) для ОДНОГО ещё не обработанного файла архива.
    Если все файлы уже переварены в RAM — возвращает None.
    """
    for path in _find_all_archive_files():
        if path not in processed_list:
            try:
                with open(path, "r", encoding="utf-8") as f:
                    text = f.read().strip()
                if text:
                    return path, text
            except Exception:
                continue
    return None

def list_sources(processed_list: list[str] | None = None, redundant_list: list[str] | None = None) -> list[str]:
    """Возвращает список файлов архива с отметкой статуса в RAM и кандидатов на удаление."""
    processed = processed_list or []
    redundant = redundant_list or []
    sources = ["Оперативная область `RAM.py` (активна в ОЗУ)"]

    for path in _find_all_archive_files():
        size_kb = max(1, round(os.path.getsize(path) / 1024))
        if path in redundant:
            status = "🗑️ лишний (можно удалить)"
        elif path in processed:
            status = "✅ в RAM"
        else:
            status = "⏳ в очереди"
        sources.append(f"📄 `{path}` (~{size_kb} КБ) — {status}")

    return sources

