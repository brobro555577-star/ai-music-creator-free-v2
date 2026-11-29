import os
import time

import requests
import streamlit as st


st.set_page_config(
    page_title="AI MUSIC CREATOR — генератор песен",
    page_icon="🎵",
    layout="centered",
    initial_sidebar_state="collapsed",
)

API_URL = "https://openrouter.ai/api/v1/chat/completions"
MODEL_DEFAULT = "openrouter/free"

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&display=swap');
    html, body, [class*="css"] { font-family: Manrope, sans-serif; }
    .stApp {
      background: radial-gradient(ellipse at 12% 0%, rgba(115,75,255,.20), transparent 34%),
                  radial-gradient(ellipse at 90% 18%, rgba(0,210,190,.12), transparent 30%),
                  #0b0c12;
      color: #f5f5fa;
    }
    .block-container { max-width: 820px; padding-top: 2.5rem; padding-bottom: 4rem; }
    .eyebrow {
      display:inline-block; padding:.38rem .75rem; border:1px solid #39364d;
      border-radius:999px; color:#c5b9ff; background:rgba(120,91,255,.10);
      font-size:.76rem; letter-spacing:.08em; font-weight:800;
    }
    .hero-title { font-size:clamp(2.35rem,7vw,4.35rem); line-height:1.03;
      letter-spacing:-.055em; font-weight:800; margin:1rem 0 .8rem; }
    .hero-title span { background:linear-gradient(90deg,#b9a5ff,#6ee7d8);
      -webkit-background-clip:text; background-clip:text; color:transparent; }
    .sub { color:#aaaabd; font-size:1.02rem; line-height:1.7; max-width:650px; }
    .panel {
      border:1px solid #292a38; border-radius:22px; padding:1.2rem 1.35rem;
      background:rgba(22,23,34,.82); margin:1rem 0;
    }
    .tiny { color:#9697aa; font-size:.82rem; }
    div[data-testid="stForm"] {
      border:1px solid #2d2d40; border-radius:22px; padding:1.25rem;
      background:rgba(19,20,30,.88);
    }
    .stTextInput input, .stTextArea textarea, .stSelectbox div[data-baseweb="select"] {
      background-color:#141522 !important; border-color:#34354a !important;
      color:#ffffff !important;
    }
    /* Белые подписи полей и читаемый текст внутри формы */
    div[data-testid="stWidgetLabel"] p,
    div[data-testid="stWidgetLabel"] label,
    .stTextInput label, .stTextArea label, .stSelectbox label {
      color:#ffffff !important;
    }
    .stTextInput input::placeholder, .stTextArea textarea::placeholder {
      color:#b9bac8 !important; opacity:1 !important;
    }
    .stSelectbox div[data-baseweb="select"] * {
      color:#ffffff !important;
    }
    .stButton > button, .stFormSubmitButton > button, .stDownloadButton > button {
      border:0; border-radius:12px; min-height:3rem; font-weight:800;
      background:linear-gradient(100deg,#8d70ff,#4fcbbb); color:#090a10;
    }
    .stButton > button:hover, .stFormSubmitButton > button:hover,
    .stDownloadButton > button:hover { border:0; color:#090a10; filter:brightness(1.08); }
    h1,h2,h3 { letter-spacing:-.025em; }
    [data-testid="stAlert"] { border-radius:14px; }
    footer { visibility:hidden; }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown('<div class="eyebrow">ТВОЯ ИСТОРИЯ → ТВОЯ ПЕСНЯ</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="hero-title">Преврати свою идею<br>в <span>текст песни</span></div>',
    unsafe_allow_html=True,
)
st.markdown(
    '<p class="sub">Опиши тему, настроение и свою историю — ИИ подготовит оригинальный '
    'текст с названием, куплетами и запоминающимся припевом. Музыкальное образование не требуется.</p>',
    unsafe_allow_html=True,
)
st.markdown(
    """
    <div class="panel">
      <b>Три простых шага</b><br><br>
      01 · Расскажи, о чём должна быть песня.<br>
      02 · Выбери настроение и музыкальный характер.<br>
      03 · Получи текст, скопируй его и доработай под себя.
    </div>
    """,
    unsafe_allow_html=True,
)


def get_secret(name: str, default: str = "") -> str:
    try:
        value = st.secrets.get(name, default)
    except Exception:
        value = os.getenv(name, default)
    return str(value).strip()


def generate_lyrics(topic: str, mood: str, story: str, character: str) -> str:
    api_key = get_secret("OPENROUTER_API_KEY")
    if not api_key:
        raise RuntimeError(
            "Генератор пока не подключён. Администратору нужно добавить "
            "OPENROUTER_API_KEY в Secrets приложения."
        )

    model = get_secret("OPENROUTER_MODEL", MODEL_DEFAULT) or MODEL_DEFAULT
    system_prompt = (
        "Ты — профессиональный русскоязычный автор песен, редактор поэтического текста "
        "и музыкальный драматург. Твоя задача — писать живые, цельные и легко исполнимые "
        "песни на естественном современном русском языке. "
        "Не копируй существующие песни, узнаваемые строки или авторские манеры конкретных исполнителей. "
        "Не используй бессмысленные слова, случайные образы, натянутые рифмы, канцелярит, "
        "неестественный порядок слов и грамматические ошибки. Каждая строка должна быть понятной "
        "и логично связанной с историей. Не жертвуй смыслом ради рифмы. "
        "Перед ответом молча перечитай весь текст как строгий редактор: исправь грамматику, "
        "ударения, повторы, слабые рифмы, нелогичные переходы и строки, которые трудно спеть. "
        "Выводи только окончательный текст песни, без комментариев и объяснений."
    )
    user_prompt = f"""
Напиши сильный, оригинальный и цельный текст песни по анкете. Это должна быть песня,
которую человеку захочется исполнить и запомнить, а не набор красивых, но случайных фраз.

ТЕМА: {topic}
НАСТРОЕНИЕ: {mood}
ИСТОРИЯ И ЛИЧНЫЕ ДЕТАЛИ: {story or "Не указаны. Не приписывай герою конкретных биографических фактов."}
МУЗЫКАЛЬНЫЙ ХАРАКТЕР: {character}

ГЛАВНЫЕ ПРАВИЛА:
1. Сначала определи центральную мысль и эмоциональную дугу песни. История должна развиваться от куплета к куплету.
2. Используй конкретные, уместные образы и детали из анкеты. Не добавляй события, имена, отношения и факты, которых пользователь не сообщал.
3. Пиши естественным разговорно-поэтическим русским языком. Не используй странные словосочетания только ради рифмы.
4. Соблюдай понятный ритм: строки внутри одной части должны быть примерно сопоставимы по длине и удобно произноситься вслух.
5. Рифмы должны звучать естественно. Чередуй точные и неточные рифмы; не повторяй одно и то же слово в конце соседних строк.
6. Припев — эмоциональный центр песни: простая, ясная, запоминающаяся главная мысль и сильная ключевая фраза. Не делай его абстрактным набором лозунгов.
7. Избегай штампов и избитых сочетаний. Не повторяй одну мысль разными словами ради заполнения объёма.
8. Не вставляй английские слова без необходимости. Не используй чрезмерно сложные метафоры.
9. Не упоминай музыкальный стиль внутри текста, если это не часть истории.
10. Если деталей мало, создай универсальный, но связный сюжет вокруг темы — не выдумывая биографию героя.
11. Избегай затёртых мотивационных клише и готовых формул: «свет в конце тоннеля», «из пепла», «огонь внутри», «каждый шаг — победа» и подобных оборотов. Не заменяй клише другими общими лозунгами. Используй образ только если он обоснован историей и звучит свежо.
12. Добавляй индивидуальность через точные детали, неожиданный, но понятный образ или конкретное признание героя. Если личных деталей мало, пиши просто и честно, а не имитируй глубину абстрактными фразами.

СТРУКТУРА:
[Название]
[Куплет 1] — 8 строк: завязка, ситуация и настроение.
[Предприпев] — 2–4 строки, только если он действительно усиливает переход.
[Припев] — 4–6 строк: главная мысль и запоминающийся рефрен.
[Куплет 2] — 8 строк: развитие истории, новые смыслы, не пересказ первого куплета.
[Припев] — повтори припев дословно.
[Бридж] — 2–4 строки, только если он добавляет новый эмоциональный поворот.
[Финальный припев] — повтори припев; допускается небольшое усиление последней строки.

ФИНАЛЬНАЯ ПРОВЕРКА ПЕРЕД ОТВЕТОМ:
- Все ли строки грамматически правильны и понятны?
- Нет ли случайных слов, нелепых образов и противоречий?
- Не ломается ли естественное ударение при пении?
- Не повторяются ли слова и мысли без художественной причины?
- Действительно ли припев можно запомнить после первого прочтения?

Если строка звучит неестественно — перепиши её. Выведи только готовый текст песни.
"""

    response = requests.post(
        API_URL,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "https://github.com/brobro555577-star/ai-music-creator-free",
            "X-Title": "AI MUSIC CREATOR Free",
        },
        json={
            "model": model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "temperature": 0.72,
            "max_tokens": 3600,
            "reasoning_effort": "none",
        },
        timeout=90,
    )

    if response.status_code == 429:
        raise RuntimeError("Достигнут лимит запросов или высокая нагрузка. Попробуй немного позже.")
    if response.status_code in (401, 403):
        raise RuntimeError("OpenRouter не принял API-ключ. Администратору нужно проверить Secrets.")
    if response.status_code == 402:
        raise RuntimeError("Модель сейчас недоступна бесплатно. Проверь настройки OPENROUTER_MODEL.")
    if response.status_code >= 400:
        raise RuntimeError(f"AI-сервис временно недоступен (ошибка {response.status_code}).")

    try:
        data = response.json()
    except ValueError:
        raise RuntimeError("AI-сервис вернул ответ в неожиданном формате. Попробуй ещё раз.")

    choices = data.get("choices") if isinstance(data, dict) else None
    if not isinstance(choices, list) or not choices:
        api_message = data.get("error", {}) if isinstance(data, dict) else {}
        if isinstance(api_message, dict):
            api_message = api_message.get("message", "")
        if api_message:
            raise RuntimeError(f"AI-сервис не смог создать текст: {str(api_message)[:240]}")
        raise RuntimeError("AI-сервис не вернул вариант песни. Попробуй ещё раз.")

    message = choices[0].get("message", {}) if isinstance(choices[0], dict) else {}
    content = message.get("content") if isinstance(message, dict) else None

    if isinstance(content, str):
        result = content.strip()
    elif isinstance(content, list):
        # Некоторые модели возвращают текст как список отдельных блоков.
        text_parts = [
            part.get("text", "")
            for part in content
            if isinstance(part, dict) and isinstance(part.get("text"), str)
        ]
        result = "\\n".join(part.strip() for part in text_parts if part.strip()).strip()
    else:
        result = ""

    if not result:
        finish_reason = choices[0].get("finish_reason", "не указан") if isinstance(choices[0], dict) else "не указан"
        message_fields = ", ".join(sorted(message.keys())) if isinstance(message, dict) else "нет"
        completion_tokens = data.get("usage", {}).get("completion_tokens", "не указано") if isinstance(data.get("usage"), dict) else "не указано"
        raise RuntimeError(
            "Модель не вернула готовый текст. "
            f"Диагностика: finish_reason={finish_reason}; поля ответа={message_fields}; "
            f"completion_tokens={completion_tokens}. "
            "Передайте эти данные администратору."
        )
    # Второй проход: отдельная редактура уже готового черновика.
    # Если редакторский запрос не сработает, сохраняем исходный текст.
    editor_system = (
        "Ты — профессиональный редактор песенных текстов на русском языке. "
        "Твоя задача — не просто улучшить звучание, а не допустить очевидных языковых и смысловых ошибок. "
        "Сохраняй сюжет, факты, настроение, точку зрения и авторский замысел. Не добавляй биографию, события и случайные образы. "
        "ПРОВЕРКА КАЖДОЙ СТРОКИ: грамматическое согласование, падежи, времена и управление; "
        "понятный смысл; естественный порядок слов; точное значение выражений; отсутствие противоречий. "
        "Не оставляй обрывочные или неграмматичные конструкции, случайные слова и фразы, которые звучат красиво, "
        "но ничего конкретного не означают. Если строка двусмысленна или непонятна, перепиши её простыми словами. "
        "МУЗЫКАЛЬНОСТЬ: сопоставляй длину и ритм строк внутри одной части; проверяй естественные словесные ударения; "
        "убирай перегруженные строки и места, где при чтении вслух приходится ломать произношение. "
        "Не выравнивай слоги механически и не подменяй смысл ради размера. "
        "РИФМЫ: используй только естественные созвучия. Не меняй грамматику, порядок слов или смысл ради рифмы. "
        "ПРИПЕВ: сохрани одну чёткую центральную мысль и короткую запоминающуюся фразу-хук. "
        "Хук должен звучать естественно, отличаться от типовых мотивационных лозунгов и легко произноситься. "
        "Не набивай припев параллельными конструкциями вроде «каждый шаг — ..., каждый вдох — ...». "
        "Убирай общие фразы, которые подошли бы любой песне; ищи точную формулировку именно этой истории. "
        "избегай длинных прозаических строк, повторов одной мысли и абстрактных лозунгов. "
        "Перед выдачей сделай два мысленных прохода: сначала прочитай текст как корректор, "
        "затем как певец вслух в ровном темпе. Исправь все найденные ошибки. "
        "Не переписывай удачные строки ради самого факта редактуры. "
        "Сохраняй названия частей и структуру. Верни только полный окончательный текст песни."
    )
    editor_user = (
        "Отредактируй песню полностью. Сначала проверь грамматику и точный смысл КАЖДОЙ строки. "
        "Особо проверь согласование подлежащего и сказуемого, управление глаголов, падежи и законченные конструкции. "
        "Не оставляй неверные формы глаголов, нарушенную логику и фразы, значение которых невозможно понять. "
        "Затем проверь певучесть: естественные ударения, длину строк, ритмическую ровность и удобство произнесения. "
        "Затем проверь рифмы и припев. Если строка не проходит хотя бы одну проверку — перепиши её естественно, "
        "сохранив исходный смысл. Не выдумывай детали и не усложняй язык. "
        "В конце ещё раз проверь весь исправленный текст на грамматику и смысл. "
        "Верни только готовую песню, без отчёта и пояснений.\\n\\n"
        "ТЕКСТ ДЛЯ РЕДАКТУРЫ:\\n" + result
    )
    try:
        edit_response = requests.post(
            API_URL,
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
                "HTTP-Referer": "https://github.com/brobro555577-star/ai-music-creator-free-v2",
                "X-Title": "AI MUSIC CREATOR Free — редактура",
            },
            json={
                "model": model,
                "messages": [
                    {"role": "system", "content": editor_system},
                    {"role": "user", "content": editor_user},
                ],
                "temperature": 0.28,
                "max_tokens": 2600,
                "reasoning_effort": "none",
            },
            timeout=90,
        )
        if edit_response.status_code < 400:
            edit_data = edit_response.json()
            edit_choices = edit_data.get("choices", [])
            if isinstance(edit_choices, list) and edit_choices:
                edit_message = edit_choices[0].get("message", {})
                edit_content = edit_message.get("content") if isinstance(edit_message, dict) else None
                if isinstance(edit_content, str) and edit_content.strip():
                    edited = edit_content.strip()
                    edit_finish = edit_choices[0].get("finish_reason")
                    if edit_finish != "length":
                        result = edited
    except (requests.RequestException, ValueError, TypeError, KeyError):
        # Не лишаем пользователя черновика, если второй проход временно недоступен.
        pass

    return result


with st.form("song_idea_form"):
    st.subheader("Расскажи свою историю")
    topic = st.text_input(
        "О чём будет песня? *",
        placeholder="Например: начать всё заново, первая любовь, семья, мечта",
        max_chars=140,
    )
    mood = st.selectbox(
        "Настроение",
        [
            "Вдохновляющее и сильное",
            "Тёплое и душевное",
            "Романтичное и нежное",
            "Грустное, но с надеждой",
            "Ностальгическое",
            "Энергичное и дерзкое",
            "Спокойное и атмосферное",
        ],
    )
    story = st.text_area(
        "История и личные детали",
        placeholder="Что произошло? Кто главный герой? Какие события или воспоминания важно сохранить?",
        max_chars=1200,
        height=135,
    )
    character = st.selectbox(
        "Музыкальный характер",
        [
            "Поп — мелодично и современно",
            "Поп-рок — живые инструменты и мощный припев",
            "Рэп / хип-хоп — ритмично и уверенно",
            "Лирическая баллада — эмоционально и проникновенно",
            "Кинематографичный поп — постепенное нарастание и эпичный финал",
            "Электронная музыка — современно и энергично",
            "Акустика — тепло и камерно",
        ],
    )
    submitted = st.form_submit_button("✨ Создать текст песни", use_container_width=True)

if submitted:
    if not topic.strip():
        st.warning("Сначала напиши, о чём будет песня.")
    else:
        last_request = st.session_state.get("last_request_at", 0.0)
        wait_left = 12 - (time.time() - last_request)
        if wait_left > 0:
            st.info(f"Подожди ещё {int(wait_left) + 1} сек. перед следующим запросом.")
        else:
            st.session_state["last_request_at"] = time.time()
            with st.spinner("Собираю твою историю в песню..."):
                try:
                    st.session_state["generated_lyrics"] = generate_lyrics(
                        topic.strip(), mood, story.strip(), character
                    )
                except requests.Timeout:
                    st.error("Сервис отвечает слишком долго. Попробуй ещё раз.")
                except requests.RequestException:
                    st.error("Не удалось связаться с AI-сервисом. Попробуй позже.")
                except RuntimeError as exc:
                    st.error(str(exc))

if st.session_state.get("generated_lyrics"):
    lyrics = st.session_state["generated_lyrics"]
    st.markdown("---")
    st.subheader("Твой текст песни")
    st.caption("Нажми значок копирования в правом верхнем углу блока или скачай файл.")
    st.code(lyrics, language="text")
    st.download_button(
        "⬇️ Скачать текст (.txt)",
        data=lyrics,
        file_name="moya-pesnya.txt",
        mime="text/plain",
        use_container_width=True,
    )
    st.caption("Это первый вариант. Его можно доработать: уточнить историю, усилить припев или поменять настроение.")

st.markdown("---")
st.markdown(
    """
    <div class="panel">
      <div class="eyebrow">СЛЕДУЮЩИЙ ШАГ</div>
      <h3>Текст — только начало.</h3>
      <p>В AI MUSIC CREATOR 1.0 ты проходишь путь от идеи до готовой песни:
      дорабатываешь текст, подбираешь звучание, создаёшь музыкальную версию и улучшаешь результат.</p>
      <p><b>Пошагово. Для начинающих. С нуля.</b></p>
    </div>
    """,
    unsafe_allow_html=True,
)
course_url = get_secret("COURSE_URL")
if course_url.startswith(("https://", "http://")):
    st.link_button("Узнать о курсе AI MUSIC CREATOR 1.0", course_url, use_container_width=True)
else:
    st.info("Информация о курсе AI MUSIC CREATOR 1.0 скоро появится здесь.")

st.markdown(
    '<p class="tiny" style="text-align:center;margin-top:2rem;">AI MUSIC CREATOR FREE · '
    'Твои идеи. Твои слова. Твоя песня.</p>',
    unsafe_allow_html=True,
)
