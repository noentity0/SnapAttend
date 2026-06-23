# SnapAttend 📸🎤

> **AI-Powered Attendance System** — Mark attendance using Face Recognition & Voice Biometrics. No roll calls. No paperwork. Just look at the camera.

![Python](https://img.shields.io/badge/Python-3.10+-blue?logo=python)
![Streamlit](https://img.shields.io/badge/Streamlit-1.x-red?logo=streamlit)
![Supabase](https://img.shields.io/badge/Supabase-Postgres-green?logo=supabase)

---

## Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Database Schema](#database-schema)
- [Installation & Setup](#installation--setup)
- [Configuration](#configuration)
- [Running the App](#running-the-app)
- [How It Works](#how-it-works)
  - [Face Recognition Pipeline](#face-recognition-pipeline)
  - [Voice Recognition Pipeline](#voice-recognition-pipeline)
  - [Screens & Navigation](#screens--navigation)
  - [Components](#components)
- [Session State Reference](#session-state-reference)
- [Known Limitations](#known-limitations)

---

## Overview

SnapAttend replaces traditional roll calls with biometric intelligence. It supports two user roles:

- **Students** — register once by looking at the camera. After that, a single photo logs them in instantly.
- **Teachers** — log in with a username and password, then take attendance for an entire classroom by uploading one or more photos, or by recording classroom audio and letting AI identify who spoke.

All face embeddings and voice embeddings are stored in Supabase (Postgres), and recognition happens locally using a trained SVM classifier — no third-party AI API calls at runtime.

---

## Features

### Student Side
- 🔐 **Passwordless Face Login** — A single camera capture identifies the student using a locally-trained face classifier
- 📝 **Self-Registration** — New students register by capturing their face + entering their name
- 🎤 **Optional Voice Enrollment** — Students can optionally record their voice during registration to enable voice-based attendance
- 📚 **Subject Dashboard** — View all enrolled subjects with attendance statistics (total classes, attended classes)
- ➕ **Subject Enrollment** — Enroll in a subject using a code shared by the teacher
- ❌ **Unenroll** — Remove yourself from a subject at any time

### Teacher Side
- 🔑 **Username + Password Login** with bcrypt hashing
- 📋 **Subject Management** — Create subjects with a name, code, and section
- 🔗 **Share Subject Code** — Share an enrollment code with students
- 📷 **AI Face Attendance** — Upload one or more classroom photos; the system detects and identifies every enrolled student across all photos
- 🎙️ **Voice Attendance** — Record classroom audio; AI segments speech and identifies each speaker by voice print
- 📊 **Attendance Records** — View full attendance history grouped by session with present/absent counts

---

## Tech Stack

| Layer | Technology | Purpose |
|---|---|---|
| **Frontend / App** | Streamlit | UI framework, routing, session state |
| **Database** | Supabase (Postgres) | Stores all data: users, subjects, embeddings, logs |
| **Face Detection** | dlib | HOG-based frontal face detector + 68-point shape predictor |
| **Face Embedding** | dlib ResNet (128-dim) | Converts face to 128-dimensional vector |
| **Face Classification** | scikit-learn SVC | Linear SVM trained on all registered student embeddings |
| **Voice Embedding** | Resemblyzer | Encodes voice into 256-dim speaker embedding |
| **Audio Processing** | librosa | Loads, resamples, and segments audio into speech chunks |
| **Voice Activity** | webrtcvad-wheels | Filters silence from audio (used by Resemblyzer) |
| **Deep Learning** | PyTorch | Required by Resemblyzer for inference |
| **Auth** | bcrypt | Password hashing for teacher accounts |
| **Image Processing** | Pillow | Image loading and conversion |
| **Data** | pandas, numpy | Data manipulation and array operations |

---

## Project Structure

```
SnapAttend/
│
├── app.py                               # Entry point — routing logic
├── requirements.txt                     # All Python dependencies
├── README.md                            # This file
├── DESIGN.md                            # UI/UX architecture documentation
│
├── .streamlit/
│   └── secrets.toml                     # Supabase credentials (not committed)
│
└── src/
    ├── screens/                         # Full-page screen components
    │   ├── home_screen.py               # Landing page (Student / Teacher portal buttons)
    │   ├── student_screen.py            # Student login, registration, and dashboard
    │   └── teacher_screen.py            # Teacher login, registration, and dashboard
    │
    ├── components/                      # Reusable UI components & dialogs
    │   ├── header.py                    # header_home() and header_dashboard()
    │   ├── subject_card.py              # Reusable subject card with stats + action button
    │   ├── dialog_add_photo.py          # Multi-photo upload dialog for attendance
    │   ├── dialog_attendance_results.py # Attendance results table + DB log dialog
    │   ├── dialog_create_subject.py     # Create new subject form dialog
    │   ├── dialog_enroll.py             # Student enrollment by subject code
    │   ├── dialog_share_subject.py      # Teacher shares subject join code
    │   ├── dialog_voice_attendance.py   # Voice attendance recording + analysis
    │   └── dialog_auto_enroll.py        # (WIP) Auto-enroll via URL join code
    │
    ├── pipelines/                       # AI inference logic
    │   ├── face_pipeline.py             # dlib face detection + SVC classification
    │   └── voice_pipeline.py            # Resemblyzer voice embedding + speaker ID
    │
    ├── database/
    │   ├── config.py                    # Supabase client initialization
    │   └── db.py                        # All database query functions
    │
    └── ui/
        └── base_layout.py               # Global CSS, fonts, background styles
```

---

## Database Schema

All tables are hosted on **Supabase (Postgres)**.

### `students`
| Column | Type | Description |
|---|---|---|
| `student_id` | int (PK) | Auto-generated student ID |
| `name` | text | Student full name |
| `face_embedding` | json | 128-dim dlib face vector stored as array |
| `voice_embedding` | json | 256-dim Resemblyzer voice vector (optional) |

### `teachers`
| Column | Type | Description |
|---|---|---|
| `teacher_id` | int (PK) | Auto-generated teacher ID |
| `username` | text (unique) | Login username |
| `password` | text | bcrypt-hashed password |
| `name` | text | Teacher display name |

### `subjects`
| Column | Type | Description |
|---|---|---|
| `subject_id` | int (PK) | Auto-generated subject ID |
| `name` | text | Subject name e.g. Data Structures |
| `subject_code` | text | Short join code e.g. CS301 |
| `section` | text | Section identifier e.g. A |
| `teacher_id` | int (FK → teachers) | Owner teacher |

### `subject_students`
| Column | Type | Description |
|---|---|---|
| `id` | int (PK) | Auto-generated |
| `student_id` | int (FK → students) | Enrolled student |
| `subject_id` | int (FK → subjects) | Subject enrolled in |

### `attendance_logs`
| Column | Type | Description |
|---|---|---|
| `id` | int (PK) | Auto-generated |
| `student_id` | int (FK → students) | Student being logged |
| `subject_id` | int (FK → subjects) | Subject of the session |
| `timestamp` | text | ISO timestamp of attendance session |
| `is_present` | bool | true = Present, false = Absent |

---

## Installation & Setup

### Prerequisites

- Python 3.10+
- A Supabase project with the schema above created
- `cmake` installed — required by dlib on Windows (install from cmake.org)
- `ffmpeg` installed and on PATH — required by librosa for audio decoding

### Steps

**1. Clone the repository**
```bash
git clone https://github.com/noentity0/SnapAttend.git
cd SnapAttend
```

**2. Create a virtual environment**
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate
```

**3. Install dependencies**
```bash
pip install -r requirements.txt
```

> Note: `dlib-bin` is a pre-compiled wheel for Windows. On macOS/Linux replace it with `dlib` in requirements.txt which requires cmake and build tools.

**4. Configure Supabase credentials** — see Configuration section below.

**5. Set up your Supabase database** by creating the five tables listed in the Database Schema section using the Supabase SQL editor.

---

## Configuration

Create the file `.streamlit/secrets.toml` in the project root:

```toml
SUPABASE_URL = "https://your-project-id.supabase.co"
SUPABASE_KEY = "your-anon-public-key"
```

These values are found in your Supabase project under Settings → API.

> Never commit `secrets.toml` to version control. It is already listed in `.gitignore`.

---

## Running the App

```bash
streamlit run app.py
```

The app will open at `http://localhost:8501` in your browser.

---

## How It Works

### Face Recognition Pipeline

**File:** `src/pipelines/face_pipeline.py`

#### Model Loading
Three dlib models are loaded via `load_dlib_models()` and cached with `@st.cache_resource` so they only load once per server session:
- **HOG Face Detector** — detects face bounding boxes in an image
- **68-Point Shape Predictor** — maps facial landmarks for alignment
- **128-dim Face Recognition Model** — converts an aligned face into a 128-dimensional embedding vector

#### Embedding Extraction
`get_face_embeddings(image_np)` accepts a numpy image array, detects all faces, and returns a list of 128-dim numpy arrays, one per detected face.

#### Classifier Training
`get_trained_model()` fetches all students from Supabase and trains a **Linear SVM (SVC)** on their stored embeddings. The trained model is cached. When a new student registers, `train_classifier()` clears the entire cache and forces a full retrain so the new student is immediately recognizable.

#### Prediction
`predict_attendance(image_np)` processes each detected face:
1. Extracts 128-dim embedding
2. Predicts student ID using SVC (or direct match if only 1 student registered)
3. Computes **Euclidean distance** between query embedding and the stored embedding for the predicted student
4. Distance ≤ **0.6** → student marked **Present**, otherwise not matched
5. Returns: matched student IDs dict, all student IDs list, total face count

---

### Voice Recognition Pipeline

**File:** `src/pipelines/voice_pipeline.py`

#### Model Loading
`load_voice_encoder()` loads the **Resemblyzer VoiceEncoder** (GE2E-trained LSTM model), cached with `@st.cache_resource`.

#### Single Voice Enrollment (Registration)
`get_voice_embedding(audio_bytes)` is used when a student optionally records their voice during registration:
- Loads and resamples audio to 16kHz using librosa
- Preprocesses with Resemblyzer's `preprocess_wav`
- Returns a **256-dim embedding** as a Python list stored in Supabase as JSON

#### Bulk Classroom Identification (Attendance)
`process_bulk_audio(audio_bytes, candidates_dict)` is used during voice attendance:
- Splits recorded classroom audio into individual speech segments using `librosa.effects.split(top_db=30)`
- Skips any segment shorter than **0.5 seconds** to avoid noise fragments
- For each valid segment: embeds it → computes **cosine similarity** against every enrolled student's stored voice embedding
- Similarity ≥ **0.65** → that student is marked Present
- Returns `{student_id: confidence_score}` for all identified speakers

---

### Screens & Navigation

Routing is managed in `app.py` via `st.session_state['login_type']`:

| Value | Screen Rendered |
|---|---|
| `None` | `home_screen` — portal selection landing page |
| `'student'` | `student_screen` — face login or student dashboard |
| `'teacher'` | `teacher_screen` — password login or teacher dashboard |

**Teacher dashboard has 3 tabs:**
- **Take Attendance** — upload classroom photos for face analysis OR record audio for voice analysis
- **Manage Subjects** — create subjects, view student/class counts, share join codes
- **Attendance Records** — historical sessions grouped by timestamp with present/absent counts

**Student dashboard shows:**
- All enrolled subjects as cards with attendance stats
- Enroll in Subject button
- Unenroll option on each subject card

---

### Components

| Component | Description |
|---|---|
| `header.py` | `header_home()` renders large centered logo + SNAP ATTEND title on the home page. `header_dashboard()` renders a compact side-by-side logo + title for all inner screens |
| `subject_card.py` | Styled HTML card rendering subject name, join code badge, section, and stat badges (e.g. Students, Classes). Accepts a `footer_callback` for injecting a Streamlit widget like a button at the bottom |
| `dialog_add_photo.py` | Multi-image file uploader dialog. Uploaded PIL images are appended to `st.session_state.attendance_images` for later face analysis |
| `dialog_attendance_results.py` | Displays a Present/Absent results DataFrame in a dialog, then calls `create_attendance()` to save all logs to Supabase |
| `dialog_create_subject.py` | Simple form dialog for teachers to create a new subject with code, name, and section |
| `dialog_share_subject.py` | Displays the subject join code for a teacher to share with students |
| `dialog_enroll.py` | Student enters a subject code to enroll; calls `enroll_student_to_subject()` |
| `dialog_voice_attendance.py` | Full voice attendance flow: record audio → analyze → show results → save to DB |
| `base_layout.py` | Injects global CSS via `st.markdown(unsafe_allow_html=True)` covering fonts (Climate Crisis for headings, Outfit for body), button border-radius and color styles, background color per screen type, and hiding Streamlit default UI chrome |

---

## Session State Reference

| Key | Type | Set By | Description |
|---|---|---|---|
| `login_type` | `str or None` | `home_screen`, `app.py` | Top-level router: `'student'`, `'teacher'`, or `None` |
| `student_data` | `dict` | `student_screen` | Full Supabase record of logged-in student |
| `teacher_data` | `dict` | `teacher_screen` | Full Supabase record of logged-in teacher |
| `is_logged_in` | `bool` | Login flows | True when any user is authenticated |
| `user_role` | `str` | Login flows | `'student'` or `'teacher'` |
| `teacher_login_type` | `str` | `teacher_screen` | `'login'` or `'register'` toggle |
| `current_teacher_tab` | `str` | `teacher_dashboard` | Active tab: `'take_attendance'`, `'manage_subjects'`, `'attendance_records'` |
| `attendance_images` | `list[PIL.Image]` | `dialog_add_photo` | Photos staged for the current face attendance session |
| `voice_attendance_results` | `tuple` | `dialog_voice_attendance` | `(DataFrame, logs[])` from the last voice attendance run |


