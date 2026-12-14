import os
import glob

EXPERIENCE_FILES = ["learned_experience.txt", "experience.txt"]
LITERATURE_DIR = "literature"

BASE_AXIOMS = """[Опорные принципы субъекта]
1. Наблюдатель на Троне отделяет внешний стимул, ресурс внимания (3–30 токенов) и речевой генератор.
2. Добро — это действие по переводу ситуации из «как есть» в «как должно быть» (рост ясности и силы).
3. Бритва Оккама: не плоди лишних сущностей и канцелярских штампов.
"""

def get_context(user_input: str = "") -> str:
    """
    Собирает базовые аксиомы и все подгруженные в проект файлы прожитого опыта
    (из корня или папки literature/*.txt) для передачи в observer.py.
    """
    blocks = [BASE_AXIOMS.strip()]

    # 1. Проверяем файлы опыта в корне репозитория
    for fname in EXPERIENCE_FILES:
        if os.path.exists(fname):
            try:
                with open(fname, "r", encoding="utf-8") as f:
                    text = f.read().strip()
                if text:
                    blocks.append(f"=== Опыт из {fname} ===\n{text}")
            except Exception:
                pass

    # 2. Проверяем все .txt и .md файлы в папке literature/ (если она создана)
    if os.path.isdir(LITERATURE_DIR):
        for path in sorted(glob.glob(os.path.join(LITERATURE_DIR, "*.*"))):
            if path.endswith((".txt", ".md")):
                try:
                    with open(path, "r", encoding="utf-8") as f:
                        text = f.read().strip()
                    if text:
                        blocks.append(f"=== Опора: {os.path.basename(path)} ===\n{text}")
                except Exception:
                    pass

    return "\n\n".join(blocks)

def list_sources() -> list[str]:
    """Возвращает только список подключённых файлов опыта для вывода в интерфейс."""
    sources = ["Базовые аксиомы субъекта (встроенные)"]

    for fname in EXPERIENCE_FILES:
        if os.path.exists(fname):
            size_kb = max(1, round(os.path.getsize(fname) / 1024))
            sources.append(f"📄 `{fname}` (~{size_kb} КБ)")

    if os.path.isdir(LITERATURE_DIR):
        for path in sorted(glob.glob(os.path.join(LITERATURE_DIR, "*.*"))):
            if path.endswith((".txt", ".md")):
                size_kb = max(1, round(os.path.getsize(path) / 1024))
                sources.append(f"📁 `literature/{os.path.basename(path)}` (~{size_kb} КБ)")

    return sources
