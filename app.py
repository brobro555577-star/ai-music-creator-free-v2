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
        "Ты — внимательный автор песен. Пиши на русском языке. Создавай полностью "
        "оригинальный текст: не копируй существующие песни и не имитируй конкретных "
        "исполнителей. Сохраняй смысл личной истории, избегай банальных рифм и "
        "искусственных фраз. Не добавляй пояснений до или после текста."
    )
    user_prompt = f"""
Создай оригинальный текст песни по анкете.

ТЕМА: {topic}
НАСТРОЕНИЕ: {mood}
ИСТОРИЯ И ЛИЧНЫЕ ДЕТАЛИ: {story or "Не указаны. Не приписывай герою конкретных биографических фактов."}
МУЗЫКАЛЬНЫЙ ХАРАКТЕР: {character}

Структура:
- Название песни.
- [Куплет 1] — 8 строк.
- [Предприпев] — 2–4 строки, если он подходит.
- [Припев] — 4–6 строк, главная эмоциональная мысль песни.
- [Куплет 2] — 8 строк, развивающих историю.
- [Припев].
- [Бридж] — 2–4 строки, если он нужен.
- [Финальный припев].

Пиши естественно и удобно для пения. Не заполняй текст повторами ради объёма.
Не выдумывай имена, события и личные факты. Выведи только готовый текст.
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
            "temperature": 0.85,
            "max_tokens": 1800,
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

    data = response.json()
    try:
        result = data["choices"][0]["message"]["content"].strip()
    except (KeyError, IndexError, TypeError):
        raise RuntimeError("AI-сервис вернул неожиданный ответ. Попробуй ещё раз.")
    if not result:
        raise RuntimeError("ИИ вернул пустой ответ. Попробуй немного изменить описание.")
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
