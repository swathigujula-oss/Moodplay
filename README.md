# 🧸 MoodPlay – Express. Release. Reset.

**MoodPlay** is an interactive emotional reset companion built using Python. It provides a fun and friendly space where users can select their mood, participate in small activities, express themselves and take a refreshing break.

## ✨ Features

- **Five Mood Options:** Happy, Angry, Sad, Tired and Overwhelmed.
- **Interactive Activities:** Brain challenges, bubble popping, positive thoughts, breathing breaks and small-step planning.
- **Virtual Teddy Companion:** Different expressions and supportive messages based on the selected mood.
- **Activity Completion:** Celebrations and reward points.
- **Progress Tracking:** Mood selections, completed activities and activity history.
- **FastAPI Integration:** Connects the Streamlit application with a backend API.

## 🛠️ Technologies Used

- Python
- Streamlit
- FastAPI
- Pandas
- REST API
- Uvicorn

## 📁 Project Structure

```text
MoodPlay/
│
├── Moodplay/
│   ├── app.py
│   ├── backend.py
│   └── assets/
│       ├── moodplay_buddy.png
│       └── MoodPlay_teddy_expressions/
│
├── requirements.txt
└── README.md
```

## 🚀 How to Run the Project

### 1. Clone the repository

```bash
git clone https://github.com/swathigujula-oss/Moodplay.git
```

### 2. Open the project folder

```bash
cd Moodplay
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Start the FastAPI backend

Open a terminal and run:

```bash
uvicorn Moodplay.backend:app --reload
```

### 5. Start the Streamlit application

Open another terminal from the project root and run:

```bash
streamlit run Moodplay/app.py
```

### 6. Open the application

Visit:

```text
http://localhost:8501
```

FastAPI documentation is available at:

```text
http://127.0.0.1:8000/docs
```

## 🎯 Project Objective

The objective of MoodPlay is to combine creativity, interactivity and basic Python application development to create a friendly space for short emotional breaks.

## 👩‍💻 About the Project

MoodPlay was developed as a beginner-level Python project to explore application development, frontend and backend integration, API communication and interactive user experiences.

**Note:** MoodPlay is a recreational companion and is not intended to provide medical or mental-health diagnosis or treatment. Backend records are currently stored temporarily in memory and reset when the backend restarts.

## 📸 Application Screenshots

### Welcome Page
![MoodPlay Welcome](welcome_ss.png)

### Mood Selection
![Mood Selection](activities_ss.png)

### Progress Dashboard
![Progress Dashboard](progress_ss.png)

---

⭐ If you find this project interesting, feel free to explore the repository!
