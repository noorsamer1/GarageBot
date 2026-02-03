# GarageBot

**Car damage detection and AI assistant for Jordan.**

GarageBot is a web app where you log in, upload car photos for damage detection (YOLOv8), chat with a bilingual (Arabic/English) car assistant (OpenRouter/DeepSeek), and get workshop recommendations in Amman based on detected damage.

---

## Features

- **Bilingual chat** — Arabic and English; language is auto-detected from your input.
- **Car image analysis** — Upload a photo; YOLOv8 detects and annotates damaged parts (door, window, headlight, mirror, dent, hood, bumper, windshield) with Arabic or English labels.
- **AI car assistant** — Streaming chat via OpenRouter (DeepSeek); uses your damage report and recommended workshops as context.
- **Workshop recommendations** — Suggests workshops in Amman from `app/assets/workshops_amman.json` based on detected damage types.
- **Multi-session chat** — Create, switch, and delete chat sessions; session history and damage reports are stored in SQLite.

---

## Tech stack

| Layer | Technologies |
|-------|--------------|
| **App** | Python 3, [Streamlit](https://streamlit.io) |
| **AI** | [OpenRouter](https://openrouter.ai) API (e.g. DeepSeek) for chat and title generation |
| **Vision** | [YOLOv8](https://github.com/ultralytics/ultralytics) (Ultralytics), OpenCV, Pillow; Arabic labels via `arabic_reshaper` and `python-bidi` |
| **Data** | SQLAlchemy + SQLite (`data/garagebot.db`) for sessions, chat history, and damage reports |

---

## Project structure

```
app.py                    # Streamlit entry point (login, chat UI, image upload, OpenRouter streaming)
titleGenretor.py          # Generates chat titles via OpenRouter (EN/AR)
.env.example              # Template for .env (copy to .env and add OPENROUTER_API_KEY)
app/
  __init__.py             # DB init
  paths.py                # Central path constants (assets, model, data, uploads)
  components/
    dp.py                 # SQLAlchemy models and DB helpers (sessions, messages, damage reports)
    yolo_utils.py         # Load YOLOv8 model, run inference, draw boxes and EN/AR labels
    arabicLabels.py       # Arabic translations for damage labels
  assets/                 # Fonts, images, workshops_amman.json
  components/yolo/Damaged-Car-parts-prediction-using-YOLOv8/   # YOLOv8 project and best.pt model
data/                     # Runtime data (gitignored except .gitkeep)
  uploads/                # Uploaded car images
  garagebot.db            # SQLite database
scripts/
  test.py                 # Optional: Hugging Face BLIP test script
```

---

## Prerequisites

- **Python 3.10+**
- **[OpenRouter API key](https://openrouter.ai)** for chat and title generation

---

## Installation

1. Clone the repo and go into the project folder:
   ```bash
   git clone <your-repo-url>
   cd garageBotProject
   ```

2. Create and activate a virtual environment:
   ```bash
   python -m venv venv
   # Windows
   venv\Scripts\activate
   # macOS/Linux
   source venv/bin/activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
   Key packages: `streamlit`, `requests`, `python-dotenv`, `langdetect`, `ultralytics`, `opencv-python`, `Pillow`, `arabic-reshaper`, `python-bidi`, `SQLAlchemy`.

   If `pip install -r requirements.txt` fails (e.g. encoding), re-save `requirements.txt` as UTF-8 or regenerate with `pip freeze > requirements.txt`.

---

## Environment variables

Copy `.env.example` to `.env` and add your keys:

```bash
cp .env.example .env
```

Edit `.env`:

```env
OPENROUTER_API_KEY=your_key_here
```

Do not commit `.env`; it is listed in `.gitignore`.

---

## How to run

From the project root:

```bash
streamlit run app.py
```

Open the URL shown in the terminal (e.g. `http://localhost:8501`).

---

## Usage

- **Login** — Enter your name or email to start.
- **Chat** — Type in Arabic or English; the bot responds with car advice and can use your damage context and workshop suggestions.
- **Damage detection** — Upload a car image (JPG/PNG) to get YOLO damage detection and an annotated image; results are saved and used in later replies.
- **Sidebar** — Create new chats, switch between past conversations, or delete chats.

---

## Screenshots

*Screenshots can be added here (e.g. login, chat, damage result).*

---

## YOLO model

The app uses a pre-trained YOLOv8 model (`best.pt`) for 8 damage classes. Training details and dataset info are in [app/components/yolo/Damaged-Car-parts-prediction-using-YOLOv8/README.md](app/components/yolo/Damaged-Car-parts-prediction-using-YOLOv8/README.md).

---

## Push to a new GitHub repo

1. **Prepare locally** (from project root):
   ```bash
   git init
   git add .
   git status   # confirm .env, venv, and data/ are not staged
   git commit -m "Initial commit: GarageBot app and README"
   ```

2. **Create the repo on GitHub**: New repository, no README/.gitignore/license.

3. **Connect and push** (replace with your repo URL):
   ```bash
   git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO_NAME.git
   git branch -M main
   git push -u origin main
   ```

4. For GitHub Actions or deployment, add `OPENROUTER_API_KEY` under **Settings → Secrets**.

---

## License

MIT (or add your preferred license).
