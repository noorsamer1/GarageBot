import streamlit as st
import requests
import os
import json
import base64
import sys
import torch
from dotenv import load_dotenv
from titleGenretor import generate_chat_title
from app.components.dp import (
    init_db, create_chat_session, get_latest_session_id,
    add_message_to_session, get_session_history, get_user_sessions,
    get_damage_reports, save_damage_report,
    clear_user_sessions,delete_session,update_session_title
)
from app.components.yolo_utils import analyze_image_and_annotate
from app.paths import WORKSHOPS_JSON_STR, ASSETS_DIR_STR, UPLOAD_DIR_STR
from langdetect import detect  # pip install langdetect

sys.modules["torch.classes"] = None

# Load workshops
with open(WORKSHOPS_JSON_STR, "r", encoding="utf-8") as f:
    WORKSHOPS = json.load(f)
def detect_language(text: str) -> str:
    """if st.button("Start New Chat"):
    first_message = next((m["content"] for m in history if m["role"] == "user"), "")
    lang = detect_language(first_message) if first_message else "en"
    title = generate_chat_title(first_message, lang) if first_message else ("New Chat" if lang == "en" else "محادثة جديدة")
    st.session_state.session_id = create_chat_session(st.session_state.username, session_name=title)
    st.rerun()
    Detects whether the input text is Arabic or English based on character content.
    
    Returns:
        "ar" if Arabic characters dominate, "en" otherwise.
    """
    arabic_chars = sum(1 for c in text if '\u0600' <= c <= '\u06FF')
    english_chars = sum(1 for c in text if 'a' <= c.lower() <= 'z')
    
    if arabic_chars > english_chars:
        return "ar"
    return "en"
def recommend_workshops(damage_parts):
    recommendations = []
    for w in WORKSHOPS:
        if any(part in w["specialties"] for part in damage_parts):
            recommendations.append(w)
    return recommendations[:5]  # Limit to top 5

load_dotenv()

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")

st.set_page_config(page_title="GarageBot", page_icon="🔨", layout="wide")

# Background styling
def get_base64_bg(file_path):
    with open(file_path, "rb") as image_file:
        encoded = base64.b64encode(image_file.read()).decode()
    return f"data:image/png;base64,{encoded}"

bg_img = get_base64_bg(os.path.join(ASSETS_DIR_STR, "garagbot2.png"))

# Apply blur ONLY on home page (after login)
if st.session_state.get("logged_in"):
    # Solid black background for logged-in home page
    st.markdown("""
        <style>
        .stApp {
            background-color: #000000 !important;
            background-image: none !important;
        }
        </style>
    """, unsafe_allow_html=True)
else:
    # Background for login screen
    st.markdown(f"""
        <style>
        .stApp {{
            background: url("{bg_img}") no-repeat center center fixed;
            background-size: cover;
        }}
        </style>
    """, unsafe_allow_html=True)




# Session state
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "username" not in st.session_state:
    st.session_state.username = ""
if "session_id" not in st.session_state:
    st.session_state.session_id = None

# Login
if not st.session_state.logged_in:
    st.title("🔐 GarageBot Login")
    username_input = st.text_input("Enter your name or email to start:")
    if st.button("Start Chat"):
        if username_input.strip():
            st.session_state.username = username_input.strip()
            st.session_state.logged_in = True
            st.session_state.session_id = create_chat_session(st.session_state.username)
            st.rerun()
        else:
            st.warning("Please enter a valid name or email.")
    st.stop()

# Navigation and Chat Options
st.markdown(f"""
    <h1 style='text-align: center; color: white; font-family: "Cairo", sans-serif;'>
        🚗 GarageBot - Welcome, {st.session_state.username}!
    </h1>
""", unsafe_allow_html=True)
# Get session chat history
session_id = st.session_state.session_id or get_latest_session_id(st.session_state.username)
history = get_session_history(session_id) if session_id else []
col1, col2 = st.columns([1, 2])
with col1:
    with st.sidebar:
                # Sidebar title
        st.title("📂 Your Chats")

        # ➕ New Chat + 🗑️ Delete Current Chat (same row)
        new_col, del_col = st.columns([1, 1])
        first_col,sec_col = st.columns([2,2])
        with new_col:
            if st.button("➕ New Chat"):
                first_message = next((m["content"] for m in history if m["role"] == "user"), "")
                lang = detect_language(first_message) if first_message else "en"
                title = generate_chat_title(first_message, lang) if first_message else "New Chat"
                st.session_state.session_id = create_chat_session(st.session_state.username, session_name="Untitled Chat")
                st.rerun()
        with del_col:
            if "confirm_delete_all" not in st.session_state:
                st.session_state.confirm_delete_all = False

            if not st.session_state.confirm_delete_all:
                if st.button("🗑️ Delete All Chats"):
                    st.session_state.confirm_delete_all = True
            else:
                st.warning("⚠️ Are you sure you want to delete ALL chats?")

                # Simulate button row using Streamlit's workaround
                confirm = st.button("✅ Yes, delete all", key="confirm_del_all")
                cancel = st.button("❌ Cancel", key="cancel_del_all")

                if confirm:
                    clear_user_sessions(st.session_state.username)
                    st.session_state.session_id = None
                    st.session_state.confirm_delete_all = False
                    st.rerun()

                if cancel:
                    st.session_state.confirm_delete_all = False


        # Divider
        st.markdown("---")

        # Previous saved chats
        sessions = get_user_sessions(st.session_state.username)
        if not sessions:
            st.write("No saved conversations yet.")
        else:
            st.markdown("### 💬 Past Conversations")
            for sess in sessions:
                chat_col, icon_col = st.columns([8, 1])
                with chat_col:
                    if st.button(f"{sess.session_name} - {sess.created_at.strftime('%H:%M %d/%m')}", key=f"load_{sess.id}"):
                        st.session_state.session_id = sess.id
                        st.rerun()
                with icon_col:
                    if st.button("🗑️", key=f"delete_{sess.id}"):
                        delete_session(sess.id)
                        if st.session_state.session_id == sess.id:
                            st.session_state.session_id = None
                        st.rerun()
        

    if st.button("🔓 Logout"):
        st.session_state.logged_in = False
        st.session_state.username = ""
        st.session_state.session_id = None
        st.rerun()

# Image Upload
uploaded_file = st.file_uploader("Upload a photo of your car", type=["jpg", "jpeg", "png"])

# Chat input
user_input = st.chat_input("Describe your issue or ask about your car...")



# LLM streaming function
def stream_openrouter(user_messages):
    url = "https://openrouter.ai/api/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json"
    }

    # Get damage info
    reports = get_damage_reports(st.session_state.username)
    damage_parts = [r.part for r in reports]

    # Detect language of the latest user message
    latest_user_input = ""
    for msg in reversed(user_messages):
        if msg["role"] == "user":
            latest_user_input = msg["content"]
            break

    lang = "ar"
    try:
        lang = detect_language(latest_user_input)
    except:
        pass  # default to Arabic if detection fails
    print("userlang :: ",lang)
    if lang == "en":
        print("i am here in user lang en")
        damage_summary = (
            "\n".join([f"- {r.part} ({r.confidence:.2f})" for r in reports])
            if reports else "No damage reports found."
        )
        formatted_workshops = (
            "\n".join(
                [f"{w['name']} - {w['location']} ({', '.join(w['specialties'])})" for w in recommend_workshops(damage_parts)]
            ) or "No specialized workshops found."
        )
        system_prompts = [
            {
                "role": "system",
                "content": (
                    "You are GarageBot, an expert car assistant in Jordan. "
                    "You respond to car problems, maintenance tips, and diagnostics in a friendly tone. "
                    "Your answers are clear, helpful, and based on Jordanian context when necessary."
                )
            },
            {
                "role": "system",
                "content": (
                    f"Latest damage report:\n{damage_summary}\n"
                    f"Recommended workshops in Amman:\n{formatted_workshops}\n"
                    "If you want directions to a workshop, please send your location."
                   
                )
            },
            {
                "role":"user",
                "content":( 
                    f"you must asnwer to the user query depond on the user lang whic is{lang}"
                        )
            }
        ]
    else:
        # Default to Arabic
        damage_summary = (
            "\n".join([f"- {r.part} ({r.confidence:.2f})" for r in reports])
            if reports else "لا يوجد سجل أضرار حتى الآن."
        )
        formatted_workshops = (
            "\n".join(
                [f"{w['name']} - {w['location']} ({', '.join(w['specialties'])})" for w in recommend_workshops(damage_parts)]
            ) or "لم يتم العثور على ورش متخصصة حتى الآن."
        )
        system_prompts = [
            {
                "role": "system",
                "content": (
                    "أنت GarageBot، خبير سيارات متخصص في الأردن. "
                    "تتحدث باللهجة الأردنية، وتجاوب على جميع الأسئلة المتعلقة بمشاكل السيارات، الصيانة، التشخيص والنصائح. "
                    "ردودك دائماً ودية وتحتوي على لمسة محلية مألوفة للأردنيين، "
                    "واستخدم اللهجة المحلية عند الحاجة، لكن تأكد أن المعلومات الفنية واضحة ودقيقة."
                )
            },
            {
                "role": "system",
                "content": (
                    f"تفاصيل سجل الأضرار الأخيرة:\n{damage_summary}\n"
                    f"ورش مقترحة في عمّان بناءً على الأضرار:\n{formatted_workshops}\n"
                    "إذا كنت تريد الاتجاهات لأي ورشة، أرسل موقعك الحالي وسأرشدك."
                )
            },
            {
                "role":"user",
                "content":( 
                    f"you must asnwer to the user query depond on the user lang which is{lang}"
                        )
            }
        ]

    payload = {
        "model": "deepseek/deepseek-chat-v3-0324:free",
        "messages": system_prompts + user_messages,
        "stream": True
    }

    try:
        with requests.post(url, headers=headers, json=payload, stream=True, timeout=60) as response:
            if response.status_code != 200:
                error_text = response.text
                raise RuntimeError(f"OpenRouter API returned status {response.status_code}: {error_text}")

            for line in response.iter_lines():
                if not line:
                    continue
                try:
                    decoded_line = line.decode("utf-8").strip()
                    if not decoded_line.startswith("data:"):
                        continue

                    data_str = decoded_line.removeprefix("data:").strip()
                    if data_str == "[DONE]":
                        break

                    data_json = json.loads(data_str)
                    choice = data_json.get("choices", [{}])[0]
                    if "error" in choice:
                        raise RuntimeError(f"API error: {choice['error']['message']}")
                    
                    token = choice.get("delta", {}).get("content", "")
                    if token:
                        yield token

                except json.JSONDecodeError as e:
                    print(f"[Warning] JSON decode error: {e} - Line: {decoded_line}")
                except Exception as e:
                    print(f"[Warning] Error during stream: {e}")

    except requests.RequestException as e:
        raise RuntimeError(f"Network error: {e}") from e

# Chat logic
if user_input and session_id:
    add_message_to_session(session_id, "user", user_input)
    # If the session still has default title, generate a real one now
    sessions = get_user_sessions(st.session_state.username)
    current_session = next((s for s in sessions if s.id == session_id), None)

    if current_session and (current_session.session_name == "Untitled Chat" or current_session.session_name.startswith("New Chat")):
        lang = detect_language(user_input)
        title = generate_chat_title(user_input, lang)
        update_session_title(session_id, title)
        
    full_history = get_session_history(session_id)
    st.chat_message("user").write(user_input)

    with st.chat_message("assistant") as chat_msg:
        placeholder = st.empty()
        full_response = ""

        try:
            for token in stream_openrouter(full_history):
                full_response += token
                placeholder.markdown(full_response)
        except Exception as e:
            placeholder.markdown(f"**Error in bot response:** {e}")

        add_message_to_session(session_id, "assistant", full_response)

# Display previous messages
# Fallback to Arabic if detection fails
user_lang = "ar"
try:
    user_input_for_lang = ""
    for msg in reversed(history):
        if msg["role"] == "user":
            user_input_for_lang = msg["content"]
            break
    user_lang = detect_language(user_input_for_lang)
except:
    pass
reports = get_damage_reports(st.session_state.username)
session_images = [r.image_path for r in reports if r.session_id == session_id and r.image_path]

# if session_images:
#     for image_path in session_images:
#         if os.path.exists(image_path):
#             st.image(image_path, caption="📸 Previous uploaded car image", width=600)
history = sorted(history, key=lambda m: m.get("timestamp", 0))  # oldest first


# Loop over history normally (newest last), the CSS will reverse it
for msg in history:
    with st.chat_message(msg["role"]):
        st.markdown(f"<div style='color:white;'>{msg['content']}</div>", unsafe_allow_html=True)

st.markdown("</div>", unsafe_allow_html=True)


# Image analysis logic
if uploaded_file and session_id:
    st.subheader("📸 Car Image" if user_lang == "en" else "📸 صورة السيارة")
    image_bytes = uploaded_file.read()
    os.makedirs(UPLOAD_DIR_STR, exist_ok=True)
    image_path = os.path.join(UPLOAD_DIR_STR, uploaded_file.name)
    with open(image_path, "wb") as f:
        f.write(image_bytes)

    with st.spinner("Analyzing image..." if user_lang == "en" else "جارٍ تحليل الصورة..."):
        try:
            annotated_img, detections = analyze_image_and_annotate(image_bytes)
            st.image(annotated_img, caption="Detected Damages" if user_lang == "en" else "الأضرار المكتشفة", use_column_width=False, width=600)

            st.subheader("🤖 Diagnosis Results" if user_lang == "en" else "🤖 نتائج التشخيص")
            for d in detections:
                # label = d["label"]
                label = d["label_en"] if user_lang == "en" else d["label"]
                st.write(f"🔧 {label} — {d['confidence']:.2f}")
                save_damage_report(
                    session_id=session_id,
                    username=st.session_state.username,
                    part=label,
                    confidence=d["confidence"],
                    image_path=image_path
                )
        except Exception as e:
            st.error("Failed to analyze image." if user_lang == "en" else "فشل في تحليل الصورة.")
            st.exception(e)