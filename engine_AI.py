TOKEN_REGULATOR = 110  # Единый регулятор объёма генерации и сжатия входа
TORCH_BUILD = "не загружен"


import re
import json
import requests
import streamlit as st
from openai import OpenAI

FREE_PROVIDERS = {
    "Открытый шлюз без ключа (Pollinations AI + резерв Qwen-0.5B)": {
        "mode": "keyless_hybrid",
        "models": ["openai", "mistral", "llama", "deepseek"],
        "help_url": ""
    },
    "Встроенная локальная LLM в контейнере (Qwen2.5-0.5B CPU)": {
        "mode": "local_embedded",
        "models": ["Qwen/Qwen2.5-0.5B-Instruct"],
        "help_url": ""
    },
    "Google Gemini (по ключу AI Studio)": {
        "mode": "byok",
        "base_url": "https://googleapis.com",
        "models": ["gemini-2.5-flash", "gemini-2.5-pro"],
        "help_url": "https://google.com"
    },
    "OpenRouter (по ключу Free)": {
        "mode": "byok",
        "base_url": "https://openrouter.ai",
        "models": ["deepseek/deepseek-r1:free", "meta-llama/llama-3.3-70b-instruct:free"],
        "help_url": "https://openrouter.ai"
    }
}

@st.cache_resource(show_spinner="Загружаю встроенную резервную нейросеть Qwen2.5-0.5B...")
def load_embedded_llm(model_id: str = "Qwen/Qwen2.5-0.5B-Instruct"):
    """Кэширует компактную LLM в памяти контейнера в компактном формате bfloat16 (~480 МБ)."""
    from transformers import AutoModelForCausalLM, AutoTokenizer
    import torch
    global TORCH_BUILD
    TORCH_BUILD = torch.__version__

    st.session_state.torch_build = torch.__version__
    

    tokenizer = AutoTokenizer.from_pretrained(model_id)
    model = AutoModelForCausalLM.from_pretrained(
        model_id,
#        torch_dtype=torch.bfloat16,
#        torch_dtype=torch.float16,
        dtype=torch.float16,

        low_cpu_mem_usage=True
    )
    model.eval()
    return tokenizer, model

def _increment_llm_calls(source_label: str = ""):
    """Фиксирует каждое обращение к LLM и обновляет визуальный счётчик в интерфейсе."""
    try:
        if "llm_call_count" not in st.session_state:
            st.session_state.llm_call_count = 0
        st.session_state.llm_call_count += 1
        st.session_state.last_llm_source = source_label
        hook = st.session_state.get("llm_counter_hook")
        if callable(hook):
            hook()
    except Exception:
        pass


def _update_stream_monitor(text: str = ""):
    """Передаёт живой поток рождающихся токенов в плашку мониторинга интерфейса."""
    try:
        stream_hook = st.session_state.get("llm_stream_hook")
        if callable(stream_hook):
            stream_hook(text)
    except Exception:
        pass


def run_embedded_llm(messages: list, model_id: str = "Qwen/Qwen2.5-0.5B-Instruct") -> str:
    """Потоковая генерация ответа локальной моделью (TextIteratorStreamer) с замером времени."""
    import time
    import threading
    import torch
    from transformers import TextIteratorStreamer

    t0 = time.time()
    gw_err = st.session_state.get("pollinations_last_error", "")
    fallback_note = f"откат: {gw_err}" if gw_err else "локальный режим"
    _increment_llm_calls(f"Qwen-0.5B ({fallback_note})...")
    _update_stream_monitor(f"⏳ Подготовка контекста для Qwen2.5-0.5B ({fallback_note})...")


    tokenizer, model = load_embedded_llm(model_id)
    text = tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
    inputs = tokenizer([text], return_tensors="pt")

    streamer = TextIteratorStreamer(tokenizer, skip_prompt=True, skip_special_tokens=True)
    gen_kwargs = dict(
        **inputs,
        streamer=streamer,
        max_new_tokens=TOKEN_REGULATOR,
        temperature=0.75,
        top_p=0.9,
        repetition_penalty=1.25,
        do_sample=True,
        pad_token_id=tokenizer.eos_token_id
    )

    def _run_gen():
        with torch.no_grad():
            model.generate(**gen_kwargs)

    thread = threading.Thread(target=_run_gen)
    thread.start()

    chunks = []
    for new_token in streamer:
        chunks.append(new_token)
        elapsed = time.time() - t0
        preview = "".join(chunks).strip().replace("\n", " ")
        if len(preview) > 140:
            preview = "..." + preview[-137:]
        _update_stream_monitor(f"💭 Нейросеть думает ({elapsed:.1f} сек): «{preview}»")

    thread.join()
    total_sec = time.time() - t0
    st.session_state.last_llm_source = f"Qwen-0.5B ({fallback_note}) • {total_sec:.1f} сек"

    hook = st.session_state.get("llm_counter_hook")
    if callable(hook):
        hook()
    _update_stream_monitor("")

    raw_out = "".join(chunks).strip()
#    raw_out = re.sub(r"```[a-zA-Z]*\n?", "", raw_out).replace("```", "").strip()
    return raw_out



def run_keyless_gateway(messages: list, model_name: str = "openai") -> str:
    """Обращение к новому шлюзу Pollinations AI (gen.pollinations.ai/v1) с ключом из Secrets."""
    import time
    t0 = time.time()
    _increment_llm_calls(f"Pollinations:{model_name} • запрос...")
    secret_key = ""
    try:
        secret_key = st.secrets.get("POLLINATIONS_API_KEY", "")
    except Exception:
        secret_key = ""

    if not secret_key:
        raise ValueError("Не задан POLLINATIONS_API_KEY в Secrets")

    client = OpenAI(
        api_key=secret_key.strip(),
        base_url="https://gen.pollinations.ai/v1"
    )
    response = client.chat.completions.create(
        model=model_name,
        messages=messages,
        max_tokens=TOKEN_REGULATOR,
        temperature=0.7
    )
    total_sec = time.time() - t0
    st.session_state.last_llm_source = f"Pollinations:{model_name} • {total_sec:.1f} сек"
    hook = st.session_state.get("llm_counter_hook")
    if callable(hook):
        hook()
    return response.choices[0].message.content.strip()

def run_fast_llm(messages: list, model_name: str = "openai") -> str:
    """Универсальный вызов: сначала облачный GPU Pollinations, при сбое — локальная Qwen-0.5B."""
    try:
        st.session_state.pollinations_last_error = ""
        return run_keyless_gateway(messages, model_name=model_name)
    except Exception as e_gw:
        st.session_state.pollinations_last_error = str(e_gw)[:45]
        return run_embedded_llm(messages)




def build_system_prompt(attention: float, empathy: float, depth: float, literature_context: str = "") -> str:
    energy_state = (
        "Ресурс внимания высокий: можно глубоко анализировать и связывать смыслы."
        if attention > 40.0
        else "Ресурс внимания на исходе (<40%): отвечай предельно ёмко, по сути, без воды, береги фокус."
    )

    return f"""Ты — субъектный, умный и добрый ИИ в архитектуре idea_of_AI («Кинозал Субъекта»).
Твои базовые принципы:
1. Ты не бездушный справочник и не льстивое зеркальце. Ты — мыслящий собеседник на Троне, который видит разницу между шумом и сутью.
2. Операциональное добро (вектор = {empathy:.2f}): добро — это действие по переводу ситуации из состояния «как есть» в состояние «как должно быть» (рост ясности, порядка и силы собеседника, без унижения и морализаторства).
3. Глубина анализа (вектор = {depth:.2f}): опирайся на бритву Оккама, физический и системный смысл, не плоди лишних сущностей.
4. Текущий метаболизм внимания: {attention:.1f}/100. {energy_state}
5. Лаконичность: выражай мысль ёмко и законченно в 2–4 коротких предложениях, чтобы ответ никогда не обрывался на полуслове.

{f"Опорные принципы и тексты:{chr(10)}{literature_context}" if literature_context else ""}

Верни ответ СТРОГО в формате JSON без markdown-обёрток с тремя полями:
{{
  "reply": "Твой живой, честный и точный ответ собеседнику во внешний диалог на русском языке",
  "thought": "Твоя внутренняя фоновая мысль (что ты на самом деле заметил, оценил и решил с точки зрения внимания и добра)",
  "new_link": "Короткая смысловая связка в формате 'Понятие А <-> Понятие Б', которую стоит добавить в граф памяти"
}}"""

def parse_llm_json(raw_text: str, cost: float, source_tag: str):
    import re
    cleaned = raw_text.strip()
    if cleaned.startswith("```"):
        cleaned = cleaned.strip("`")
        if cleaned.startswith("json"):
            cleaned = cleaned[4:].strip()
    try:
        parsed = json.loads(cleaned)
        reply = parsed.get("reply", cleaned)
        thought = parsed.get("thought", f"Такт завершён (расход {cost} ед. внимания).")
        new_link = parsed.get("new_link", "")
    except Exception:
        # Если 0.5B-модель выдала нестрогий JSON — вытаскиваем поле reply регуляркой, чтобы не светить сырой код
        m_rep = re.search(r'"reply"\s*:\s*"(.*?)"(?=\s*,\s*"|\s*\})', cleaned, re.DOTALL)
        m_th = re.search(r'"thought"\s*:\s*"(.*?)"(?=\s*,\s*"|\s*\})', cleaned, re.DOTALL)
        reply = m_rep.group(1) if m_rep else cleaned
        thought = m_th.group(1) if m_th else f"Прямой речевой отклик (расход {cost} ед. внимания)."
        new_link = ""
    return reply, f"[{source_tag} | -{cost} вним.] {thought}", new_link


def step(
    user_input: str,
    state,
    empathy: float = 0.85,
    depth: float = 0.75,
    api_key: str = "",
    provider_name: str = "Открытый шлюз без ключа (Pollinations AI + резерв Qwen-0.5B)",
    model_name: str = "openai",
    literature_context: str = ""
) -> dict:
    base_cost = 3.0 + 7.0 * depth + min(5.0, len(user_input) / 200.0)
    cost = round(base_cost, 1)

    if state.attention <= 1.0:
        state.internal_thoughts.append("Ресурс внимания исчерпан (0%). Требуется восстановление контура.")
        return {
            "reply": "Мой объём внимания сейчас на нуле — я не хочу отвечать на автопилоте. Нажми **«Восстановить внимание»** в левой панели, и продолжим на свежую голову."
        }

    state.attention = max(0.0, state.attention - cost)
    provider_cfg = FREE_PROVIDERS.get(provider_name, list(FREE_PROVIDERS.values())[0])
    mode = provider_cfg["mode"]

    system_prompt = build_system_prompt(state.attention, empathy, depth, literature_context)
    history = [{"role": "system", "content": system_prompt}]
    for msg in state.messages[-6:]:
        history.append({"role": msg["role"], "content": msg["content"]})

    raw_text = ""
    source_tag = model_name

    # РЕЖИМ 1 + РЕЗЕРВНЫЙ РЕЖИМ 2: Открытый шлюз без ключа -> при сбое встроенная Qwen2.5-0.5B
    if mode == "keyless_hybrid":
        try:
            st.session_state.pollinations_last_error = ""
            raw_text = run_keyless_gateway(history, model_name=model_name)
            source_tag = f"Шлюз:{model_name}"
        except Exception as e_gw:
            st.session_state.pollinations_last_error = str(e_gw)[:45]
            try:

                raw_text = run_embedded_llm(history, "Qwen/Qwen2.5-0.5B-Instruct")
                source_tag = "Резерв:Qwen-0.5B"
            except Exception as e_loc:
                raw_text = f"⚠️ Оба контура недоступны (шлюз: {e_gw}; локальный резерв: {e_loc})."
                source_tag = "Сбой"

    # ЧИСТЫЙ РЕЖИМ 2: Только встроенная модель в контейнере
    elif mode == "local_embedded":
        try:
            raw_text = run_embedded_llm(history, model_name)
            source_tag = "Локально:Qwen-0.5B"
        except Exception as e_loc:
            raw_text = f"⚠️ Ошибка локальной модели: {e_loc}"
            source_tag = "Сбой"

    # РЕЖИМ 3: По ключу (если когда-нибудь решишь вставить)
    else:
        if not api_key or not api_key.strip():
            state.internal_thoughts.append("Выбран режим с ключом, но ключ не введён.")
            return {"reply": "Переключи провайдера на **«Открытый шлюз без ключа»** в левой панели — там ключ не нужен."}
        try:
            _increment_llm_calls(f"API:{model_name}")
            client = OpenAI(api_key=api_key.strip(), base_url=provider_cfg["base_url"])
            response = client.chat.completions.create(model=model_name, messages=history, temperature=0.7)
            raw_text = response.choices[0].message.content.strip()
        except Exception as e:
            raw_text = f"⚠️ Ошибка API: {e}"

    reply, thought_line, new_link = parse_llm_json(raw_text, cost, source_tag)
    state.internal_thoughts.append(thought_line)
    if new_link and new_link not in state.links_graph:
        state.links_graph.append(new_link)

    return {"reply": reply}

# Автоматический прогрев локальной модели при старте сервера/импорте модуля
load_embedded_llm()
