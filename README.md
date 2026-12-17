# Student Learning Plan Verification Portal

A simple, professional, and mobile-friendly web application built with **Python + Streamlit** that lets students verify their learning plan registration and completion status using an Excel workbook as the database.

---

## Project Structure

```
skill/
├── app.py            ← Streamlit application
├── requirements.txt  ← Python dependencies
├── AC.xlsx           ← Student records workbook (AL + ACA sheets)
└── README.md
```

---

## Prerequisites

- **Python 3.9 or higher** installed on your machine.  
  Download from: https://www.python.org/downloads/

---

## Setup & Run

### Step 1 — Set your QR Code URLs

Open `app.py` in any text editor and replace the two placeholder URLs near the top of the file:

```python
AL_URL  = "https://yourlink.com/al-learning-plan"   # ← Paste your AL URL here
ACA_URL = "https://yourlink.com/aca-learning-plan"  # ← Paste your ACA URL here
```

Save the file.

---

### Step 2 — Place the Excel file

Make sure `AC.xlsx` is in the **same folder** as `app.py`.

---

### Step 3 — Create a virtual environment (recommended)

```bash
# Windows (PowerShell)
python -m venv venv
venv\Scripts\activate

# macOS / Linux
python3 -m venv venv
source venv/bin/activate
```

---

### Step 4 — Install dependencies

```bash
pip install -r requirements.txt
```

---

### Step 5 — Run the application

```bash
streamlit run app.py
```

Streamlit will start the server and automatically open the portal in your default browser at:

```
http://localhost:8501
```

---

## How It Works

| Step | What happens |
|------|-------------|
| 1 | Student enters their email and clicks **Verify**. |
| 2 | The app searches the **AL** sheet first; if not found, it searches **ACA**. |
| 3 | Email matching is **case-insensitive** and trims accidental spaces. |
| 4 | The `Transcript status` column is checked: `Completed` or `In Progress`. |
| 5 | The correct result card and QR code (if needed) are displayed. |

### Result Cases

| Scenario | Displayed |
|----------|-----------|
| Registered + Completed | ✅ Green status card + congratulations message |
| Registered + In Progress | ⏳ Orange status card + QR code for the student's stream |
| Not registered | ❌ Error message + **both** QR codes (AL and ACA) |
| Invalid / empty email | ⚠️ Validation message |

---

## Stopping the Server

Press `Ctrl + C` in the terminal where Streamlit is running.

---

## Troubleshooting

| Problem | Fix |
|---------|-----|
| `FileNotFoundError: AC.xlsx` | Make sure `AC.xlsx` is in the same folder as `app.py`. |
| `ModuleNotFoundError` | Run `pip install -r requirements.txt` again (with the virtual environment active). |
| QR code shows placeholder URL | Edit `AL_URL` and `ACA_URL` in `app.py` before running. |
| Port 8501 already in use | Run `streamlit run app.py --server.port 8502` to use a different port. |
