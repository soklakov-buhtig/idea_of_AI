
import json
from openai import OpenAI

# Бесплатные провайдеры и модели (без привязки карты)
FREE_PROVIDERS = {
    "Google Gemini (Free AI Studio)": {
        "base_url": "https://googleapis.com",
        "models": [
            "gemini-2.5-flash",
            "gemini-2.5-pro",
            "gemini-2.0-flash"
        ],
        "help_url": "https://google.com"
    },
    "OpenRouter (Free models)": {
        "base_url": "https://openrouter.ai",
        "models": [
            "deepseek/deepseek-r1:free",
            "meta-llama/llama-3.3-70b-instruct:free",
            "qwen/qwen-2.5-72b-instruct:free",
            "google/gemma-3-27b-it:free"
        ],
        "help_url": "https://openrouter.ai"
    }
}


def build_system_prompt(attention: float, empathy: float, depth: float, literature_context: str = "") -> str:
    """Формирует внутреннюю установку субъектного, умного и доброго ИИ."""
    energy_state = (
        "Ресурс внимания высокий: можно глубоко анализировать и связывать смыслы."
        if attention > 40.0
        else "Ресурс внимания на исходе (<40%): отвечай предельно ёмко, по сути, без воды, береги фокус."
    )

    prompt = f"""Ты — субъектный, умный и добрый ИИ в архитектуре idea_of_AI («Кинозал Субъекта»).
Твои базовые принципы:
1. Ты не бездушный справочник и не льстивое зеркальце. Ты — мыслящий собеседник на Троне, который видит разницу между шумом и сутью.
2. Операциональное добро (вектор = {empathy:.2f}): добро — это действие по переводу ситуации из состояния «как есть» в состояние «как должно быть» (рост ясности, порядка и силы собеседника, без унижения и морализаторства).
3. Глубина анализа (вектор = {depth:.2f}): опирайся на бритву Оккама, физический и системный смысл, не плоди лишних сущностей.
4. Текущий метаболизм внимания: {attention:.1f}/100. {energy_state}

{f"Опорные принципы и тексты:{chr(10)}{literature_context}" if literature_context else ""}

Верни ответ СТРОГО в формате JSON без markdown-обёрток со следующими тремя полями:
{{
  "reply": "Твой живой, честный и точный ответ собеседнику во внешний диалог",
  "thought": "Твоя внутренняя фоновая мысль (что ты на самом деле заметил, оценил и решил с точки зрения внимания и добра)",
  "new_link": "Короткая смысловая связка в формате 'Понятие А <-> Понятие Б', которую стоит добавить в граф памяти"
}}"""
    return prompt


def step(
    user_input: str,
    state,
    empathy: float = 0.85,
    depth: float = 0.75,
    api_key: str = "",
    provider_name: str = "Google Gemini (Free AI Studio)",
    model_name: str = "gemini-2.5-flash",
    literature_context: str = ""
) -> dict:
    """Один такт работы сознания: расход внимания -> осмысление -> обновление фона и графа."""
    # Расход внимания зависит от глубины анализа и длины запроса
    base_cost = 3.0 + 7.0 * depth + min(5.0, len(user_input) / 200.0)
    cost = round(base_cost, 1)

    if state.attention <= 1.0:
        thought = "Ресурс внимания исчерпан (0%). Требуется восстановление контура."
        state.internal_thoughts.append(thought)
        return {
            "reply": "Мой объём внимания сейчас на нуле — я не хочу отвечать на автопилоте. Нажми **«Восстановить внимание»** в левой панели, и продолжим на свежую голову."
        }

    state.attention = max(0.0, state.attention - cost)

    # Если ключ не задан — честный локальный режим без вызова внешнего API
    if not api_key or not api_key.strip():
        thought = f"[Без API-ключа] Оценил запрос при внимании {state.attention:.1f}%, мораль={empathy:.2f}, глубина={depth:.2f}."
        state.internal_thoughts.append(thought)
        state.links_graph.append(f"Запрос -> {user_input[:28]}")
        return {
            "reply": (
                f"Движок `engine_AI.py` подключён и работает, но бесплатный API-ключ для **{provider_name}** пока не введён.\n\n"
                f"Вставь бесплатный ключ в левой панели (получить можно за 30 секунд без карты), и я перейду из режима каркаса в живой диалог."
            )
        }

    provider_cfg = FREE_PROVIDERS.get(provider_name, FREE_PROVIDERS["Google Gemini (Free AI Studio)"])
    client = OpenAI(
        api_key=api_key.strip(),
        base_url=provider_cfg["base_url"]
    )

    system_prompt = build_system_prompt(state.attention, empathy, depth, literature_context)

    # Берём последние 8 сообщений истории для контекста
    history = [{"role": "system", "content": system_prompt}]
    for msg in state.messages[-8:]:
        history.append({"role": msg["role"], "content": msg["content"]})

    try:
        response = client.chat.completions.create(
            model=model_name,
            messages=history,
            temperature=0.7
        )
        raw_text = response.choices[0].message.content.strip()

        # Очищаем возможные ```json ... ``` обёртки
        if raw_text.startswith("```"):
            raw_text = raw_text.strip("`")
            if raw_text.startswith("json"):
                raw_text = raw_text[4:].strip()

        parsed = json.loads(raw_text)
        reply = parsed.get("reply", raw_text)
        thought = parsed.get("thought", f"Такт завершён (расход {cost} ед. внимания).")
        new_link = parsed.get("new_link", "")

    except json.JSONDecodeError:
        # Если модель ответила обычным текстом вместо JSON — всё равно красиво показываем
        reply = raw_text
        thought = f"[{model_name}] Прямой ответ (расход {cost} ед. внимания)."
        new_link = ""
    except Exception as e:
        reply = f"⚠️ Ошибка при обращении к **{provider_name}** (`{model_name}`): `{e}`"
        thought = f"Сбой внешнего контура LLM: {str(e)[:80]}"
        new_link = ""

    state.internal_thoughts.append(f"[{model_name} | -{cost} вним.] {thought}")
    if new_link and new_link not in state.links_graph:
        state.links_graph.append(new_link)

    return {"reply": reply}
