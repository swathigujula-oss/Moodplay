
from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(
    title="MoodPlay API",
    description="Backend for the MoodPlay emotional reset companion",
    version="1.0.0"
)

# Temporary storage
mood_records = []
activity_records = []


# Data received when a mood is selected
class MoodData(BaseModel):
    mood: str


# Data received when an activity is completed
class ActivityData(BaseModel):
    mood: str
    activity: str
    points: int = 0


@app.get("/")
def home():
    return {
        "message": "Welcome to MoodPlay API!",
        "status": "Backend is running successfully"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }


# Save a selected mood
@app.post("/moods")
def save_mood(data: MoodData):
    mood_records.append(data.mood)

    return {
        "message": "Mood saved successfully!",
        "mood": data.mood
    }


# Save a completed activity
@app.post("/activities")
def save_activity(data: ActivityData):
    activity_records.append(data.dict())

    return {
        "message": "Activity saved successfully!",
        "activity": data.activity
    }


# View progress
@app.get("/progress")
def get_progress():
    return {
        "total_moods": len(mood_records),
        "mood_history": mood_records,
        "total_completed": len(activity_records),
        "activity_history": activity_records
    }
