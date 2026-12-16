import os
import re
import glob

ROOT_CATALOG = "list_books_of_books.txt"
ROOT_PATTERNS = ["learned_experience*.txt", "experience*.txt"]
LITERATURE_DIR = "literature"

def _read_text(path: str) -> str:
    if os.path.isfile(path):
        try:
            with open(path, "r", encoding="utf-8") as f:
                return f.read().strip()
        except Exception:
            pass
    return ""

def _find_all_archive_files() -> list[str]:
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

def extract_referenced_files(text: str) -> list[tuple[str, str]]:
    """
    Находит в тексте каталога или книги упоминания файлов вида `book_*.txt` или `learned_experience*.txt`
    вместе с их контекстом (описанием).
    """
    results = []
    lines = text.splitlines()
    for i, line in enumerate(lines):
        matches = re.findall(r"(book_[a-zA-Z0-9_]+\.txt|learned_experience(?:\s*\(\d+\))?\.txt)", line)
        for fname in matches:
            hint_lines = [line.strip()]
            if i + 1 < len(lines) and lines[i + 1].strip():
                hint_lines.append(lines[i + 1].strip())
            hint = " | ".join(hint_lines)
            if not any(fname == existing[0] for existing in results):
                results.append((fname, hint))
    return results

def navigate_three_files(query_text: str, processed_list: list[str]) -> tuple[list[tuple[str, str]], list[tuple[str, str]]]:
    """
    Выполняет навигацию по 3 файлам за такт:
    Файл 1: list_books_of_books.txt (главный каталог)
    Файл 2: наиболее релевантный book_of_books_*.txt (раздел науки/психологии)
    Файл 3: конкретная книга (book_*.txt) или целевой файл опыта (learned_experience*.txt)
    Возвращает (read_steps: [(fname, text), ...], missing_stubs: [(fname, hint), ...]).
    """
    read_steps = []
    missing_stubs = []
    q_words = set(re.findall(r"[а-яА-ЯёЁa-zA-Z]{4,}", query_text.lower()))

    # ШАГ 1: Читаем главный каталог list_books_of_books.txt
    cat_text = _read_text(ROOT_CATALOG)
    if not cat_text:
        return read_steps, missing_stubs
    read_steps.append((ROOT_CATALOG, cat_text))

    sections = extract_referenced_files(cat_text)
    best_section = None
    best_score = -1

    for sec_file, sec_hint in sections:
        if not os.path.isfile(sec_file):
            missing_stubs.append((sec_file, sec_hint))
            continue
        sec_words = set(re.findall(r"[а-яА-ЯёЁa-zA-Z]{4,}", sec_hint.lower()))
        score = len(q_words & sec_words)
        # Приоритет психологии по умолчанию, если пересечений 0
        if score == 0 and "Psychol" in sec_file:
            score = 1
        if score > best_score:
            best_score = score
            best_section = sec_file

    if not best_section:
        return read_steps, missing_stubs

    # ШАГ 2: Читаем выбранный book_of_books_*.txt
    sec_text = _read_text(best_section)
    if sec_text:
        read_steps.append((best_section, sec_text))

    books = extract_referenced_files(sec_text)
    existing_books = []
    for b_file, b_hint in books:
        if not os.path.isfile(b_file) or "резерв" in b_hint.lower() or "пока не создан" in b_hint.lower():
            missing_stubs.append((b_file, b_hint))
        else:
            b_words = set(re.findall(r"[а-яА-ЯёЁa-zA-Z]{4,}", b_hint.lower()))
            b_score = len(q_words & b_words)
            existing_books.append((b_score, b_file))

    # Дополнительно проверяем заглушки в остальных разделах book_of_books_*.txt, если в текущем их нет
    if not missing_stubs:
        for other_sec in sorted(glob.glob("book_of_books_*.txt")):
            o_text = _read_text(other_sec)
            for b_file, b_hint in extract_referenced_files(o_text):
                if not os.path.isfile(b_file) or "резерв" in b_hint.lower() or "пока не создан" in b_hint.lower():
                    missing_stubs.append((b_file, b_hint))

    # ШАГ 3: Открываем одну книгу (book_*.txt) или один непрочитанный файл опыта внутри неё
    existing_books.sort(key=lambda x: x[0], reverse=True)
    target_third = None

    for _, b_file in existing_books:
        b_text = _read_text(b_file)
        inner_files = extract_referenced_files(b_text)
        # Ищем внутри книги первый ещё не прочитанный файл опыта
        unseen_inner = [f for f, _ in inner_files if os.path.isfile(f) and f not in processed_list]
        if unseen_inner:
            target_third = unseen_inner[0]
            break
        if b_file not in processed_list:
            target_third = b_file
            break

    if not target_third:
        unseen_archive = [f for f in _find_all_archive_files() if f not in processed_list]
        if unseen_archive:
            target_third = unseen_archive[0]

    if not target_third and existing_books:
        target_third = existing_books[0][1]

    if target_third:

        t_text = _read_text(target_third)
        if t_text:
            read_steps.append((target_third, t_text))

    return read_steps[:3], missing_stubs

def list_sources(processed_list: list[str] | None = None, redundant_list: list[str] | None = None) -> list[str]:
    """Отображает состояние иерархии библиотеки в интерфейсе."""
    processed = processed_list or []
    redundant = redundant_list or []
    sources = [f"🗂️ Главный каталог: `{ROOT_CATALOG}` ({'активен' if os.path.isfile(ROOT_CATALOG) else 'не найден'})"]

    for path in sorted(glob.glob("book_of_books_*.txt")):
        sources.append(f"📚 Раздел: `{path}`")

    for path in _find_all_archive_files():
        if path in redundant:
            status = "🗑️ лишний"
        elif path in processed:
            status = "✅ в RAM"
        else:
            status = "⏳ в архиве"
        sources.append(f"📄 `{path}` — {status}")

    return sources
