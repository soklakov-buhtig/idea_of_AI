import re

MIN_TOKENS = 3
MAX_TOKENS = 30
ANCHOR_TOKENS = ["я", "существую", "во времени", "и пространстве"]

STOP_WORDS = {
    "и", "в", "во", "не", "что", "он", "на", "я", "с", "со", "как", "а", "то",
    "все", "она", "так", "его", "но", "да", "ты", "к", "у", "же", "вы", "за",
    "бы", "по", "только", "ее", "мне", "было", "вот", "от", "меня", "еще", "нет",
    "о", "из", "ему", "теперь", "когда", "даже", "ну", "вдруг", "ли", "если",
    "уже", "или", "ни", "быть", "был", "него", "до", "вас", "нибудь", "опять",
    "уж", "вам", "ведь", "там", "потом", "себя", "ничего", "ей", "может", "они",
    "тут", "где", "есть", "надо", "ней", "для", "мы", "тебя", "их", "чем", "была",
    "сам", "чтоб", "без", "будто", "чего", "раз", "тоже", "себе", "под", "будет",
    "ж", "тогда", "кто", "этот", "того", "потому", "этого", "какой", "совсем",
    "ним", "здесь", "этом", "один", "почти", "мой", "тем", "чтобы", "нее", "сейчас",
    "были", "куда", "зачем", "всех", "можно", "при", "наконец", "два", "об", "другой",
    "хоть", "после", "над", "больше", "тот", "через", "эти", "нас", "про", "всего",
    "них", "какая", "много", "разве", "три", "эту", "моя", "впрочем", "хорошо",
    "свою", "этой", "перед", "иногда", "лучше", "чуть", "том", "нельзя", "такой",
    "им", "более", "всегда", "конечно", "всю", "между", "это", "просто", "очень"
}

def init_box() -> list[str]:
    """Стартовый набор из 4 якорных токенов субъекта."""
    return list(ANCHOR_TOKENS)

def extract_salient_tokens(text: str, limit: int = 8) -> list[str]:
    """Извлекает значимые смысловые токены из реплики."""
    words = re.findall(r"[а-яА-ЯёЁa-zA-Z0-9_-]{3,}", text.lower())
    salient = []
    for w in words:
        if w not in STOP_WORDS and w not in salient:
            salient.append(w)
        if len(salient) >= limit:
            break
    return salient

def update_box(current_tokens: list[str], user_input: str, reply_text: str, attention_level: float, depth: float) -> list[str]:
    """
    Обновляет буфер активного внимания (строго от 3 до 30 токенов).
    Вместимость сужается при усталости и расширяется при глубоком фокусе.
    """
    if not current_tokens:
        current_tokens = init_box()

    # Динамический потолок от 3 до 30 токенов в зависимости от заряда и глубины
    energy_ratio = max(0.0, min(1.0, attention_level / 100.0))
    target_cap = int(round(MIN_TOKENS + (MAX_TOKENS - MIN_TOKENS) * (0.65 * energy_ratio + 0.35 * depth)))
    target_cap = max(MIN_TOKENS, min(MAX_TOKENS, target_cap))

    new_tokens = extract_salient_tokens(user_input, limit=6) + extract_salient_tokens(reply_text, limit=4)

    updated = list(current_tokens)
    for tok in new_tokens:
        if tok in updated:
            updated.remove(tok)  # освежаем позицию токена в фокусе
        updated.append(tok)

    # Вытесняем самые старые токены, сохраняя якорное ядро при сжатии
    if len(updated) > target_cap:
        anchors_present = [t for t in ANCHOR_TOKENS if t in updated]
        non_anchors = [t for t in updated if t not in ANCHOR_TOKENS]

        keep_anchors = anchors_present[:max(1, min(len(anchors_present), target_cap // 2))]
        slots_left = max(0, target_cap - len(keep_anchors))
        updated = keep_anchors + (non_anchors[-slots_left:] if slots_left > 0 else [])

    # Жёсткая гарантия: строго не меньше 3 токенов
    if len(updated) < MIN_TOKENS:
        for anc in ANCHOR_TOKENS:
            if anc not in updated:
                updated.append(anc)
            if len(updated) >= MIN_TOKENS:
                break

    return updated[:MAX_TOKENS]

def format_for_prompt(tokens: list[str]) -> str:
    """Форматирует текущий срез внимания для передачи в речевой центр."""
    active = tokens if tokens else init_box()
    return f"Активный буфер внимания ({len(active)}/{MAX_TOKENS} токенов): [{' | '.join(active)}]"
