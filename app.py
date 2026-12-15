import streamlit as st
import requests
import os
import base64


# ---------- IMAGE GENERATION FUNCTION ----------
def generate_image(prompt):
    account_id = os.getenv("CLOUDFLARE_ACCOUNT_ID")
    api_token = os.getenv("CLOUDFLARE_API_TOKEN")
    model_id = os.getenv(
        "CLOUDFLARE_MODEL_ID",
        "@cf/black-forest-labs/flux-2-klein-4b"
    )

    if not account_id or not api_token:
        raise ValueError("تنظیمات Cloudflare کامل نیست.")

    url = (
        f"https://api.cloudflare.com/client/v4/accounts/"
        f"{account_id}/ai/run/{model_id}"
    )

    headers = {
        "Authorization": f"Bearer {api_token}"
    }

    files = {
        "prompt": (None, prompt),
        "width": (None, "1024"),
        "height": (None, "768"),
    }

    response = requests.post(
        url,
        headers=headers,
        files=files,
        timeout=120
    )

    response.raise_for_status()
    data = response.json()

    if not data.get("success"):
        raise RuntimeError("تولید تصویر در Cloudflare ناموفق بود.")

    image_data = data["result"]["image"]
    return base64.b64decode(image_data)

# ---------- PAGE CONFIGURATION ----------

st.set_page_config(
    page_title="AURA | AI Image Generator",
    page_icon="🎨",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ---------- SESSION STATE ----------

if "messages" not in st.session_state:
    st.session_state.messages = []

if "page" not in st.session_state:
    st.session_state.page = "home"

if "selected_idea" not in st.session_state:
    st.session_state.selected_idea = ""

if "image_prompt" not in st.session_state:
    st.session_state.image_prompt = ""

if "generated_image" not in st.session_state:
    st.session_state.generated_image = None


# ---------- CUSTOM STYLE ----------

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Vazirmatn:wght@300;400;500;600;700;800&display=swap');

:root {
    --bg: #09090f;
    --panel: #11111b;
    --panel2: #171725;
    --purple: #9b5cff;
    --purple2: #7138d8;
    --text: #f5f2ff;
    --muted: #aaa4bd;
    --border: rgba(170,130,255,0.18);
}

html, body, [class*="css"], p, span, label, div {
    font-family: 'Vazirmatn', sans-serif;
}

.stApp {
    background: radial-gradient(ellipse at 50% 0%, #211239 0%, #0c0b14 45%, #08080d 100%);
    color: var(--text);
}

header[data-testid="stHeader"] {
    background: transparent !important;
}

.stApp, .stApp p, .stApp label, .stApp span {
    color: var(--text);
}

[data-testid="stSidebar"] {
    background: #0e0d17;
    border-right: 1px solid var(--border);
}

[data-testid="stSidebar"] * {
    color: #eee9ff !important;
}

h1, h2, h3, h4 {
    color: #ffffff !important;
    font-weight: 700 !important;
}

p, label, .stMarkdown, .stCaption {
    color: #ded8ef !important;
}

input, textarea,
[data-baseweb="input"],
[data-baseweb="textarea"] {
    background-color: #171522 !important;
    color: #ffffff !important;
    border: 1px solid #554078 !important;
    border-radius: 12px !important;
    -webkit-text-fill-color: #ffffff !important;
}

input::placeholder, textarea::placeholder {
    color: #aaa0bd !important;
    -webkit-text-fill-color: #aaa0bd !important;
}

[data-baseweb="input"] > div,
[data-baseweb="textarea"] > div {
    background-color: #171522 !important;
}

.stTextInput input,
.stTextArea textarea {
    color: #ffffff !important;
    caret-color: #b58aff !important;
}

.stButton > button,
.stFormSubmitButton > button {
    background: linear-gradient(135deg, #9b5cff, #7138d8) !important;
    color: #ffffff !important;
    border: 1px solid #b58aff !important;
    border-radius: 12px !important;
    font-weight: 700 !important;
    min-height: 44px;
    transition: 0.2s ease;
}

.stButton > button:hover,
.stFormSubmitButton > button:hover {
    box-shadow: 0 0 22px rgba(155,92,255,0.4);
    border-color: #d1b5ff !important;
}

[data-testid="stForm"] {
    background: #14121f !important;
    border: 1px solid #65449a !important;
    border-radius: 18px !important;
    padding: 22px !important;
}

[data-testid="stChatInput"] {
    background: #171522 !important;
    border: 1px solid #7650aa !important;
    border-radius: 16px !important;
}

[data-testid="stChatInput"] textarea {
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;

}

[data-testid="stChatMessage"] {
    background: #151321 !important;
    border: 1px solid var(--border);
    border-radius: 16px;
    padding: 12px;
}

[data-testid="stAlert"] {
    background: #201735 !important;
    color: #ffffff !important;
    border: 1px solid #7650aa !important;
}

hr {
    border-color: var(--border) !important;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 4rem;
    max-width: 1200px;
}

.aura-brand {
    font-size: 25px;
    font-weight: 800;
    letter-spacing: 4px;
    color: #c49aff;
}

.aura-subtitle {
    color: #aaa0bd;
    font-size: 12px;
    letter-spacing: 2px;
}

.hero {
    text-align: center;
    padding: 65px 15px 25px 15px;
}

.hero h1 {
    font-size: clamp(30px, 5vw, 48px);
    background: linear-gradient(90deg, #ffffff, #c49aff, #9b5cff);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}

.hero p {
    color: #bcb3ce !important;
    font-size: 16px;
}

.section-title {
    color: #ffffff;
    font-size: 18px;
    font-weight: 700;
    margin: 20px 0 12px 0;
}

.idea-card {
    background: linear-gradient(145deg, #1d1830, #12111d);
    border: 1px solid #503776;
    border-radius: 16px;
    padding: 18px;
    min-height: 115px;
    color: #f5f0ff;
}

.idea-card p {
    color: #c8bddb !important;
    font-size: 13px;
}

.topbar {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 12px 0 22px 0;
    border-bottom: 1px solid var(--border);
    margin-bottom: 25px;
}

.muted {
    color: #aaa0bd !important;
    font-size: 13px;
}
</style>
""", unsafe_allow_html=True)


# ---------- SIDEBAR ----------

with st.sidebar:

    st.markdown(
        '<div class="aura-brand">AURA</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="aura-subtitle">AI IMAGE GENERATOR</div>',
        unsafe_allow_html=True
    )

    st.divider()

    if st.button("＋  خلق تصویر جدید", use_container_width=True):
        st.session_state.page = "home"
        st.session_state.messages = []
        st.session_state.selected_idea = ""
        st.session_state.image_prompt = ""
        st.session_state.generated_image = None
        st.rerun()

    st.markdown("### گفت‌وگوها")

    if st.session_state.messages:
        st.markdown("گفت‌وگوی فعلی")
    else:
        st.markdown(
            '<p class="muted">هنوز گفت‌وگویی شروع نشده است.</p>',
            unsafe_allow_html=True
        )

    st.divider()

    st.markdown(
        '<p class="muted">AURA · فضایی برای خلق ایده‌ها</p>',
        unsafe_allow_html=True
    )


# ---------- TOP BAR ----------

st.markdown("""
<div class="topbar">
    <div>
        <span style="color:#ffffff;font-weight:700;">AURA</span>
        <span style="color:#a99bbf;font-size:13px;"> / فضای خلق تصاویر</span>
    </div>
    <div style="color:#b58aff;font-size:13px;">
        ✦ AI CREATIVE STUDIO
    </div>
</div>
""", unsafe_allow_html=True)


# ---------- WELCOME PAGE ----------

if st.session_state.page == "home":

    st.markdown("""
    <div class="hero">
        <h1>امروز چی خلق کنیم؟</h1>
        <p>ایده‌ات رو توصیف کن؛ AURA کمک می‌کنه به یک تصویر تبدیلش کنیم.</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown(
        '<div class="section-title">برای شروع ایده بگیر ✨</div>',
        unsafe_allow_html=True
    )

    col1, col2, col3 = st.columns(3)

    ideas = [
        ("🌌", "جهان خیالی", "یک شهر رویایی در میان ابرها"),
        ("👑", "پرتره هنری", "پرتره سینمایی با نور بنفش"),
        ("🏙️", "معماری آینده", "شهری مدرن در شب با نورهای نئونی")
    ]

    for col, idea in zip([col1, col2, col3], ideas):

        with col:

            st.markdown(f"""
            <div class="idea-card">
                <div style="font-size:27px;">{idea[0]}</div>
                <div style="font-size:16px;font-weight:700;color:#fff;margin-top:8px;">
                    {idea[1]}
                </div>
                <p>{idea[2]}</p>
            </div>
            """, unsafe_allow_html=True)

            if st.button(
                "استفاده از ایده",

key="idea_" + idea[1],
                use_container_width=True
            ):
                st.session_state.selected_idea = idea[2]
                st.rerun()

    st.markdown("<br>", unsafe_allow_html=True)

    st.markdown(
        '<div class="section-title">✦ شروع خلق تصویر</div>',
        unsafe_allow_html=True
    )

    with st.form("prompt_form"):

        prompt = st.text_area(
            "توصیف تصویر",
            value=st.session_state.selected_idea,
            placeholder="مثلاً: یک قلعه باشکوه روی کوهستان، زیر آسمان پرستاره با نور بنفش...",
            height=130,
            label_visibility="collapsed"
        )

        submitted = st.form_submit_button(
            "✦ شروع خلق تصویر",
            use_container_width=True
        )

      if submitted:

    if prompt.strip():

        clean_prompt = prompt.strip()
        st.session_state.image_prompt = clean_prompt

        try:
            with st.spinner("AURA در حال ساخت تصویر است..."):

                image = generate_image(clean_prompt)

                st.session_state.generated_image = image

                st.session_state.messages.append({
                    "role": "user",
                    "content": clean_prompt
                })

                st.session_state.page = "chat"
                st.session_state.selected_idea = ""

            st.rerun()

        except Exception as e:
            st.error(f"ساخت تصویر ناموفق بود: {e}")

    else:
        st.warning("اول ایده یا توضیحت رو بنویس.")
# ---------- CHAT PAGE ----------

elif st.session_state.page == "chat":

    st.markdown(
        '<h2 style="text-align:center;">گفت‌وگوی خلاقانه</h2>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<p class="muted" style="text-align:center;">ایده‌ات رو کامل‌تر کن و برای ساخت تصویر آماده شو.</p>',
        unsafe_allow_html=True
    )

    if st.session_state.image_prompt:
        st.write("ایده شما:", st.session_state.image_prompt)

    for message in st.session_state.messages:

        with st.chat_message(message["role"]):
            st.write(message["content"])

    if st.session_state.generated_image:

        st.image(
            st.session_state.generated_image,
            caption="تصویر ساخته‌شده توسط AURA"
        )

        st.download_button(
            "دانلود تصویر",
            data=st.session_state.generated_image,
            file_name="AURA.png",
            mime="image/png"
        )

    user_prompt = st.chat_input("ایده‌ات رو اینجا بنویس...")

    if user_prompt:

        st.session_state.messages.append({
            "role": "user",
            "content": user_prompt
        })

        st.rerun()

    st.info(
        "مرحله بعد: اتصال مدل زبانی و مدل تولید تصویر به AURA. "
        "در حال حاضر این نسخه رابط کاربری و ثبت متن ایده را نمایش می‌دهد."
    )