
import streamlit as st
import pandas as pd
from datetime import datetime
import json
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError

# ==================================================
# 1. PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="MoodPlay",
    page_icon="🧸",
    layout="wide"
)

API_URL = "http://127.0.0.1:8000"


# ==================================================
# 2. FASTAPI CONNECTION
# ==================================================

def send_to_api(endpoint, data=None):
    """Send information to the FastAPI backend."""

    try:
        url = f"{API_URL}{endpoint}"

        if data is None:
            request = Request(
                url,
                method="GET"
            )
        else:
            request = Request(
                url,
                data=json.dumps(data).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST"
            )

        with urlopen(request, timeout=3) as response:
            result = json.loads(response.read().decode("utf-8"))

        return True, result

    except (URLError, HTTPError, TimeoutError, ValueError) as error:
        return False, str(error)


# ==================================================
# 3. IMAGE PATHS
# ==================================================

TEDDY_FOLDER = "Moodplay/assets/MoodPlay_teddy_expressions"

TEDDY_IMAGES = {
    "happy": f"{TEDDY_FOLDER}/teddy_happy.png",
    "excited": f"{TEDDY_FOLDER}/teddy_excited.png",
    "calm": f"{TEDDY_FOLDER}/teddy_calm.png",
    "sleepy": f"{TEDDY_FOLDER}/teddy_sleepy.png",
    "supportive": f"{TEDDY_FOLDER}/teddy_supportive.png"
}


def show_buddy(expression, width=220):
    """Display the selected MoodPlay teddy expression."""

    image_path = TEDDY_IMAGES[expression]

    st.image(
        image_path,
        width=width
    )


# ==================================================
# 4. CUSTOM DESIGN
# ==================================================

st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg, #f8efff, #fff3ec, #f1f3ff);
}

h1, h2, h3 {
    color: #604477;
}

p, label {
    color: #62566d;
}

div.stButton > button {
    background-color: #b99bd7;
    color: white;
    border: none;
    border-radius: 14px;
    padding: 10px 16px;
    font-weight: 600;
    transition: 0.2s;
}

div.stButton > button:hover {
    background-color: #9672bd;
    color: white;
}

div[data-testid="stVerticalBlockBorderWrapper"] {
    background-color: rgba(255,255,255,0.78);
    border-radius: 18px;
    border-color: #eadcf5;
}

[data-testid="stMetric"] {
    background-color: white;
    padding: 16px;
    border-radius: 14px;
    border: 1px solid #eadcf5;
}
</style>
""", unsafe_allow_html=True)


# ==================================================
# 5. SESSION STATE
# ==================================================

defaults = {
    "started": False,
    "active_mood": None,
    "completed": False,
    "mood_counts": {
        "Happy": 0,
        "Angry": 0,
        "Sad": 0,
        "Tired": 0,
        "Overwhelmed": 0
    },
    "total_completed": 0,
    "points": 0,
    "popped_bubbles": [],
    "positive_notes": [],
    "activity_history": [],
    "happy_feedback": "",
    "overwhelmed_step": "",
    "activity_id": 0,
    "api_error": ""
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# ==================================================
# 6. ACTIVITY INFORMATION
# ==================================================

activity_names = {
    "Happy": "Quick Brain Challenge",
    "Angry": "Bubble Pop",
    "Sad": "Little Positivity Corner",
    "Tired": "Gentle Reset",
    "Overwhelmed": "One Thing at a Time"
}


# ==================================================
# 7. HELPER FUNCTIONS
# ==================================================

def update_history():
    """Update the latest activity record."""

    if st.session_state.activity_history:
        st.session_state.activity_history[-1]["Completed"] = "Yes"


def complete_activity():
    """Complete an activity and send it to FastAPI once."""

    if not st.session_state.completed:

        st.session_state.completed = True
        st.session_state.total_completed += 1

        update_history()

        mood = st.session_state.active_mood

        points = 10 if mood == "Happy" else 0

        success, result = send_to_api(
            "/activities",
            {
                "mood": mood,
                "activity": activity_names[mood],
                "points": points
            }
        )

        if not success:
            st.session_state.api_error = str(result)
        else:
            st.session_state.api_error = ""

        st.balloons()

        st.success(
            "Wonderful! You completed your activity! 🎉💜"
        )


def select_mood(mood):
    """Start a new activity and send mood to FastAPI."""

    st.session_state.active_mood = mood
    st.session_state.mood_counts[mood] += 1
    st.session_state.completed = False

    st.session_state.popped_bubbles = []
    st.session_state.happy_feedback = ""
    st.session_state.overwhelmed_step = ""

    st.session_state.activity_id += 1

    st.session_state.activity_history.append({
        "Mood": mood,
        "Activity": activity_names[mood],
        "Completed": "No",
        "Date": datetime.now().strftime("%d-%m-%Y %I:%M %p")
    })

    success, result = send_to_api(
        "/moods",
        {"mood": mood}
    )

    if not success:
        st.session_state.api_error = str(result)
    else:
        st.session_state.api_error = ""


def go_back():
    """Return to mood selection."""

    st.session_state.active_mood = None
    st.session_state.completed = False
    st.session_state.popped_bubbles = []
    st.session_state.happy_feedback = ""
    st.session_state.overwhelmed_step = ""


def go_to_welcome():
    """Return to the original welcome screen."""

    st.session_state.started = False
    st.session_state.active_mood = None
    st.session_state.completed = False


def play_bubble_again():
    """Start another round of Bubble Pop."""

    st.session_state.popped_bubbles = []
    st.session_state.completed = False
    st.session_state.activity_id += 1

    st.session_state.activity_history.append({
        "Mood": "Angry",
        "Activity": "Bubble Pop",
        "Completed": "No",
        "Date": datetime.now().strftime("%d-%m-%Y %I:%M %p")
    })


# ==================================================
# 8. HEADER
# ==================================================

st.title("🧸 MoodPlay")

st.caption(
    "Express. Release. Reset. | Your little space for a better moment."
)

st.write("")


# ==================================================
# 9. WELCOME SCREEN
# ==================================================

if not st.session_state.started:

    left, right = st.columns([1.4, 1])

    with left:

        with st.container(border=True):

            st.caption("✨ YOUR LITTLE HAPPY SPACE")

            st.title("Welcome to MoodPlay!")

            st.subheader("Express. Release. Reset.")

            st.write(
                "Feeling overwhelmed? Bored? "
                "Or just need a little break?"
            )

            st.write(
                "Your friendly little companion is here "
                "to make your day a little lighter."
            )

        st.write("")

        if st.button(
            "Let's begin! 💜",
            use_container_width=True
        ):
            st.session_state.started = True
            st.rerun()

    with right:

        show_buddy("happy", width=320)

        st.caption("Your MoodPlay buddy is happy to see you!")

    st.stop()


# ==================================================
# 10. SIDEBAR NAVIGATION
# ==================================================

st.sidebar.title("🧸 MoodPlay")

if st.sidebar.button(
    "🏠 Back to Welcome",
    use_container_width=True
):
    go_to_welcome()
    st.rerun()

st.sidebar.divider()

page = st.sidebar.radio(
    "Choose a page",
    ["Home", "My Progress", "About MoodPlay"]
)


# Show API connection information

if st.session_state.api_error:

    st.warning(
        "MoodPlay is running, but the backend could not "
        "receive the latest information. Check that FastAPI "
        "is running in its terminal."
    )


# ==================================================
# 11. HOME PAGE
# ==================================================

if page == "Home":

    # ----------------------------------------------
    # MOOD SELECTION
    # ----------------------------------------------

    if st.session_state.active_mood is None:

        st.header("How are you feeling today?")

        st.write(
            "Choose the mood that describes your current feeling."
        )

        st.write("")

        mood_options = [
            ("😊", "Happy", "Play & Release"),
            ("😡", "Angry", "Play & Release"),
            ("😔", "Sad", "Create & Express"),
            ("😴", "Tired", "Calm & Reset"),
            ("🤯", "Overwhelmed", "Calm & Reset")
        ]

        columns = st.columns(5)

        for index, (emoji, mood, zone) in enumerate(mood_options):

            with columns[index]:

                with st.container(border=True):

                    st.subheader(emoji)

                    st.markdown(f"**{mood}**")

                    st.caption(zone)

                    if st.button(
                        "Choose",
                        key=f"mood_{mood}",
                        use_container_width=True
                    ):
                        select_mood(mood)
                        st.rerun()

        st.write("")

        st.info(
            "There is no right or wrong mood. "
            "Choose what feels closest to you right now."
        )

        # ------------------------------------------
        # ACTIVITY ZONES
        # ------------------------------------------

        st.divider()

        st.subheader("Explore Your Activity Zones")

        zone1, zone2, zone3 = st.columns(3)

        with zone1:

            with st.container(border=True):

                st.markdown("### 🎮 Play & Release")

                st.write(
                    "Have fun with small interactive challenges."
                )

        with zone2:

            with st.container(border=True):

                st.markdown("### 🎨 Create & Express")

                st.write(
                    "Put your thoughts into words and express yourself."
                )

        with zone3:

            with st.container(border=True):

                st.markdown("### 🌿 Calm & Reset")

                st.write(
                    "Take a gentle pause and focus on one small step."
                )


    # ----------------------------------------------
    # SELECTED ACTIVITY
    # ----------------------------------------------

    else:

        mood = st.session_state.active_mood

        st.button(
            "← Back to Mood Selection",
            on_click=go_back
        )

        st.divider()


        # ------------------------------------------
        # TEDDY EXPRESSIONS AND MESSAGES
        # ------------------------------------------

        teddy_reactions = {
            "Happy": {
                "expression": "happy",
                "message": "Yay! Let's have some fun together! 💜"
            },
            "Angry": {
                "expression": "supportive",
                "message": "It's okay. Let's release some frustration! 🫧"
            },
            "Sad": {
                "expression": "supportive",
                "message": "I'm here with you. Take your time. 💜"
            },
            "Tired": {
                "expression": "sleepy",
                "message": "You deserve a little rest. 🌙"
            },
            "Overwhelmed": {
                "expression": "calm",
                "message": "One little step is enough for now. 🌿"
            }
        }

        if st.session_state.completed:
            current_expression = "excited"
            teddy_message = "You did it! I'm so proud of you! 🎉💜"
        else:
            current_expression = teddy_reactions[mood]["expression"]
            teddy_message = teddy_reactions[mood]["message"]

        teddy_left, teddy_middle, teddy_right = st.columns([1, 2, 1])

        with teddy_middle:

            show_buddy(current_expression, width=230)

            st.markdown(
                f"<div style='text-align:center;"
                f"background-color:#fff7ff;"
                f"padding:12px;"
                f"border-radius:15px;"
                f"color:#604477;"
                f"font-weight:600;'>"
                f"{teddy_message}"
                f"</div>",
                unsafe_allow_html=True
            )

        st.divider()


        # ==========================================
        # HAPPY - BRAIN CHALLENGE
        # ==========================================

        if mood == "Happy":

            st.header("😊 Quick Brain Challenge")

            st.write(
                "Let's give your brain a little fun exercise!"
            )

            with st.container(border=True):

                st.subheader("Find the Missing Number")

                st.title("2  →  4  →  6  →  8  →  ?")

                answer = st.radio(
                    "Choose your answer:",
                    [9, 10, 12, 14],
                    horizontal=True,
                    key=f"happy_answer_{st.session_state.activity_id}"
                )

                if st.button(
                    "Check Answer",
                    disabled=st.session_state.completed
                ):

                    if answer == 10:

                        st.session_state.happy_feedback = "correct"

                        if not st.session_state.completed:
                            st.session_state.points += 10
                            complete_activity()

                    else:

                        st.session_state.happy_feedback = "wrong"

            if st.session_state.happy_feedback == "correct":

                st.success(
                    "Correct! Great job! You earned 10 points! ⭐"
                )

            elif st.session_state.happy_feedback == "wrong":

                st.warning(
                    "Not quite! Look at how the numbers increase."
                )


        # ==========================================
        # ANGRY - BUBBLE POP
        # ==========================================

        elif mood == "Angry":

            st.header("😡 Bubble Pop")

            st.write(
                "Imagine each bubble holds a little frustration. "
                "Pop them one by one!"
            )

            popped = len(st.session_state.popped_bubbles)

            st.subheader(
                f"🫧 Bubbles Popped: {popped}/10"
            )

            st.progress(popped / 10)

            st.write("")

            if popped < 10:

                st.write("Click a bubble to pop it!")

                bubble_columns = st.columns(5)

                for i in range(10):

                    if i not in st.session_state.popped_bubbles:

                        with bubble_columns[i % 5]:

                            if st.button(
                                "🫧 POP!",
                                key=f"bubble_{st.session_state.activity_id}_{i}",
                                use_container_width=True
                            ):

                                st.session_state.popped_bubbles.append(i)

                                if len(st.session_state.popped_bubbles) == 10:
                                    complete_activity()

                                st.rerun()

                    else:

                        with bubble_columns[i % 5]:

                            st.markdown(
                                "<div style='text-align:center;"
                                "padding:10px;color:#A98BC9;"
                                "font-size:25px;'>✨</div>",
                                unsafe_allow_html=True
                            )

                st.write("")

                st.caption(
                    "One bubble at a time. Take it at your own pace. 💜"
                )

            if popped == 10:

                with st.container(border=True):

                    st.title("🎉 YOU DID IT!")

                    st.subheader("All 10 bubbles popped!")

                    st.write(
                        "You completed your Bubble Pop challenge!"
                    )

                    st.success(
                        "Wonderful job! Take a moment to relax. 💜"
                    )

                    if st.button(
                        "🫧 Play Again",
                        use_container_width=True
                    ):

                        play_bubble_again()
                        st.rerun()


        # ==========================================
        # SAD - POSITIVITY CORNER
        # ==========================================

        elif mood == "Sad":

            st.header("😔 Little Positivity Corner")

            st.write(
                "Sometimes writing down one kind thought "
                "can make a moment feel a little lighter."
            )

            thought = st.text_area(
                "Write something kind to yourself:",
                placeholder=(
                    "Example: I am doing my best, "
                    "and that is enough."
                ),
                key=f"positive_thought_{st.session_state.activity_id}"
            )

            if st.button(
                "Save My Thought",
                disabled=st.session_state.completed
            ):

                if thought.strip():

                    st.session_state.positive_notes.append({
                        "Thought": thought.strip(),
                        "Date": datetime.now().strftime(
                            "%d-%m-%Y %I:%M %p"
                        )
                    })

                    complete_activity()

                else:

                    st.warning(
                        "Please write a thought before saving."
                    )

            if st.session_state.completed:

                st.success("Your thought has been saved! 💜")

            if st.session_state.positive_notes:

                st.divider()

                st.subheader("Your Saved Thoughts 💜")

                for note in reversed(
                    st.session_state.positive_notes
                ):

                    with st.container(border=True):

                        st.write(note["Thought"])

                        st.caption(note["Date"])


        # ==========================================
        # TIRED - GENTLE RESET
        # ==========================================

        elif mood == "Tired":

            st.header("😴 Gentle Reset")

            st.write(
                "Give yourself a small break. "
                "You don't have to finish everything right now."
            )

            with st.container(border=True):

                st.subheader("🌿 A Gentle Breathing Exercise")

                st.markdown("""
                1. Sit comfortably.
                2. Relax your shoulders.
                3. Breathe in gently.
                4. Breathe out slowly.
                5. Repeat a few times at a comfortable pace.
                """)

                st.caption(
                    "There is no need to hold your breath "
                    "or force it."
                )

            if st.button(
                "I Completed My Break",
                disabled=st.session_state.completed
            ):

                complete_activity()

            if st.session_state.completed:

                st.success(
                    "Well done! You took a little time for yourself. 💜"
                )


        # ==========================================
        # OVERWHELMED - ONE THING AT A TIME
        # ==========================================

        elif mood == "Overwhelmed":

            st.header("🤯 One Thing at a Time")

            st.write(
                "When everything feels like too much, "
                "let's focus on just one small step."
            )

            task = st.selectbox(
                "What would you like to focus on?",
                [
                    "Study",
                    "Work",
                    "Personal task",
                    "Organising",
                    "Something else"
                ],
                key=f"task_{st.session_state.activity_id}"
            )

            step = st.text_input(
                "What is one small step you can take?",
                placeholder=(
                    "Example: Study one topic for 10 minutes."
                ),
                key=f"step_{st.session_state.activity_id}"
            )

            if st.button(
                "Save My First Step",
                disabled=st.session_state.completed
            ):

                if step.strip():

                    st.session_state.overwhelmed_step = step.strip()

                    st.success(
                        f"Your first step: {step.strip()}"
                    )

                else:

                    st.warning(
                        "Please enter one small step."
                    )

            if st.session_state.overwhelmed_step:

                st.info(
                    f"Your selected area: {task}\n\n"
                    f"Your first step: "
                    f"{st.session_state.overwhelmed_step}"
                )

                if st.button(
                    "Mark My Step Complete",
                    disabled=st.session_state.completed
                ):

                    complete_activity()

                if st.session_state.completed:

                    st.success(
                        "Amazing! One small step completed! 💜"
                    )


# ==================================================
# 12. MY PROGRESS - ANALYTICS
# ==================================================

elif page == "My Progress":

    st.header("📊 My MoodPlay Progress")

    st.write(
        "A little overview of your activities during this session."
    )

    total_moods = sum(
        st.session_state.mood_counts.values()
    )

    col1, col2, col3 = st.columns(3)

    with col1:

        st.metric(
            "Activities Completed",
            st.session_state.total_completed
        )

    with col2:

        st.metric(
            "Total Points",
            st.session_state.points
        )

    with col3:

        st.metric(
            "Mood Selections",
            total_moods
        )

    st.divider()

    st.subheader("Your Mood Selection Analysis")

    mood_data = pd.DataFrame(
        list(st.session_state.mood_counts.items()),
        columns=["Mood", "Count"]
    )

    st.bar_chart(
        mood_data.set_index("Mood")
    )

    if total_moods > 0:

        most_selected = max(
            st.session_state.mood_counts,
            key=st.session_state.mood_counts.get
        )

        st.info(
            f"Your most selected mood in this session is: "
            f"{most_selected}"
        )

    st.divider()

    st.subheader("Your Activity History")

    if st.session_state.activity_history:

        history_df = pd.DataFrame(
            st.session_state.activity_history
        )

        st.dataframe(
            history_df,
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info(
            "Your activity history will appear here."
        )

    st.divider()

    st.subheader("💜 Your Saved Positive Thoughts")

    if st.session_state.positive_notes:

        for note in reversed(
            st.session_state.positive_notes
        ):

            with st.container(border=True):

                st.write(note["Thought"])

                st.caption(note["Date"])

    else:

        st.caption(
            "Your saved thoughts will appear here."
        )

    st.caption(
        "These charts show your own activity selections. "
        "They are not a psychological or medical assessment."
    )


# ==================================================
# 13. ABOUT MOODPLAY
# ==================================================

elif page == "About MoodPlay":

    st.header("About MoodPlay 🧸")

    st.write("""
    **MoodPlay – Express. Release. Reset.**

    MoodPlay is an interactive companion project designed
    to help people take short breaks, express their feelings
    through simple activities, and focus on small positive actions.

    ### Our Three Activity Zones

    - 🎮 Play & Release
    - 🎨 Create & Express
    - 🌿 Calm & Reset

    ### Technologies Used

    - Python – Application logic
    - Streamlit – Interactive user interface
    - Pandas – Mood and activity analysis
    - FastAPI – Backend API integration
    - Database – Planned permanent data storage

    MoodPlay is a general wellbeing and entertainment companion.
    It is not a medical or mental-health diagnosis tool.
    """)

    show_buddy("supportive", width=220)


# ==================================================
# 14. FOOTER
# ==================================================

st.divider()

st.caption(
    "Made with 💜 | MoodPlay – Express. Release. Reset."
)
