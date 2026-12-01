
import streamlit as st
import json
from pathlib import Path

READING_TITLES = [
    "Día de los Muertos: Keeping Traditions Alive",
    "Growing Up Bilingual: The Power of Two Languages",
    "The Power of Music: How Songs Connect Generations",
    "The Future of Artificial Intelligence: How Technology Is Changing Our Lives"
]

PROFICIENCY_LEVELS = [
    "Pre-Emergent / Emergent",
    "Basic",
    "Intermediate",
    "Proficient"
]

READING_IMAGES = {
    READING_TITLES[0]: {
        "filename": "dia_de_los_muertos.png",
        "caption": "A traditional Día de los Muertos ofrenda."
    },
    READING_TITLES[1]: {
        "filename": "growing_up_bilingual.png",
        "caption": "Exploring the importance of bilingualism."
    },
    READING_TITLES[2]: {
        "filename": "power_of_music.png",
        "caption": "Music connects people across generations."
    },
    READING_TITLES[3]: {
        "filename": "future_of_ai.png",
        "caption": "Exploring the future of artificial intelligence."
    }
}

PROJECT_DIR = Path(__file__).resolve().parent.parent
JSON_PATH = PROJECT_DIR / "reading_activities_v6_candidate.json"

@st.cache_data
def load_reading_activities():
    with open(JSON_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


# ============================================================
# RAIZAI_JENNY_AUDIO_PLAYER_V1
# Standardized American English narration
# Voice: en-US-JennyNeural | Rate: -10%
# ============================================================

AUDIO_LEVEL_CODES = {
    "Pre-Emergent / Emergent": "pre_emergent",
    "Basic": "basic",
    "Intermediate": "intermediate",
    "Proficient": "proficient"
}

AUDIO_TOPIC_CODES = {
    "Día de los Muertos: Keeping Traditions Alive":
        "dia_de_los_muertos",
    "Growing Up Bilingual: The Power of Two Languages":
        "growing_up_bilingual",
    "The Power of Music: How Songs Connect Generations":
        "power_of_music",
    "The Future of Artificial Intelligence: How Technology Is Changing Our Lives":
        "future_of_ai"
}

def show_reading_audio_player():
    """Display the prerecorded audio for the selected activity."""

    level = st.session_state.reading_proficiency
    topic = st.session_state.reading_topic

    level_code = AUDIO_LEVEL_CODES.get(level)
    topic_code = AUDIO_TOPIC_CODES.get(topic)

    if not level_code or not topic_code:
        st.warning("Audio is unavailable for this selection.")
        return

    filename = f"{level_code}_{topic_code}_jenny.mp3"

    audio_path = (
        Path(__file__).resolve().parent.parent
        / "assets"
        / "audio"
        / filename
    )

    st.markdown("**🔊 Listen to Passage**")

    if audio_path.exists():
        st.audio(str(audio_path), format="audio/mpeg")
    else:
        st.info("Audio narration is not available yet.")


def initialize_reading_state():
    defaults = {
        "reading_started": False,
        "reading_question": 0,
        "reading_answers": {},
        "reading_submitted": False,
        "reading_proficiency": "Intermediate",
        "reading_topic": READING_TITLES[0]
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value.copy() if isinstance(value, dict) else value

def reset_reading_answers():
    st.session_state.reading_question = 0
    st.session_state.reading_answers = {}
    st.session_state.reading_submitted = False

    for key in list(st.session_state.keys()):
        if key.startswith("reading_q"):
            del st.session_state[key]

def get_activity():
    activities = load_reading_activities()
    level = st.session_state.reading_proficiency
    topic = st.session_state.reading_topic
    return activities[level][topic]

def show_personalization_screen():
    st.subheader("🌺 Personalize Your Reading Experience")
    st.write(
        "Choose your English proficiency level and "
        "a reading passage that interests you."
    )
    st.caption("Designed for High School English Learners (Grades 9–12)")
    st.divider()

    level = st.selectbox(
        "1. What is your English proficiency level?",
        PROFICIENCY_LEVELS,
        index=PROFICIENCY_LEVELS.index(
            st.session_state.reading_proficiency
        )
    )

    st.divider()

    topic = st.selectbox(
        "2. Which reading passage would you like to explore?",
        READING_TITLES,
        index=READING_TITLES.index(
            st.session_state.reading_topic
        )
    )

    st.divider()
    st.markdown("**Reading Passage Preview**")

    image_info = READING_IMAGES[topic]
    image_path = PROJECT_DIR / "assets" / image_info["filename"]

    if image_path.exists():
        st.image(
            str(image_path),
            caption=image_info["caption"],
            width=400
        )
    else:
        st.warning(f"Image not found: {image_info['filename']}")

    st.divider()

    st.info(
        "This reading activity contains five comprehension questions "
        "designed for your selected English proficiency level."
    )

    if st.button(
        "📖 Start My Reading Activity",
        type="primary",
        use_container_width=True
    ):
        st.session_state.reading_proficiency = level
        st.session_state.reading_topic = topic
        st.session_state.reading_started = True
        reset_reading_answers()
        st.rerun()

def show_reading_results():
    activity = get_activity()
    questions = activity["questions"]

    score = sum(
        sorted(st.session_state.reading_answers.get(i, []))
        == sorted(q["correct"])
        for i, q in enumerate(questions)
    )

    st.success(f"🎉 Your Score: {score} out of {len(questions)}")
    st.progress(score / len(questions))
    st.subheader("Review Your Answers")

    for i, q in enumerate(questions):
        selected = st.session_state.reading_answers.get(i, [])
        correct = sorted(selected) == sorted(q["correct"])
        symbol = "✅" if correct else "❌"

        with st.expander(
            f"{symbol} Question {i + 1}: {q['skill']}"
        ):
            st.write(q["question"])
            st.markdown("**Your Answer:**")

            if selected:
                for j in selected:
                    st.write(f"{chr(65+j)}. {q['options'][j]}")
            else:
                st.write("No answer selected.")

            st.markdown("**Correct Answer:**")
            for j in q["correct"]:
                st.write(f"{chr(65+j)}. {q['options'][j]}")

            st.info(q["explanation"])

    st.divider()
    col1, col2 = st.columns(2)

    with col1:
        if st.button("🔄 Try Again", use_container_width=True):
            reset_reading_answers()
            st.rerun()

    with col2:
        if st.button(
            "🌺 Choose Another Passage",
            use_container_width=True
        ):
            reset_reading_answers()
            st.session_state.reading_started = False
            st.rerun()

def show_reading_assessment():
    activity = get_activity()
    questions = activity["questions"]

    st.caption(
        f"High School (Grades 9–12) | "
        f"English Proficiency: {st.session_state.reading_proficiency}"
    )

    if st.session_state.reading_submitted:
        show_reading_results()
        return

    left, right = st.columns([3, 2], gap="large")

    with left:
        with st.container(border=True, height=650):
            st.subheader(activity["title"])

            image_info = READING_IMAGES[
                st.session_state.reading_topic
            ]
            image_path = (
                PROJECT_DIR / "assets" / image_info["filename"]
            )

            if image_path.exists():
                st.image(
                    str(image_path),
                    caption=image_info["caption"],
                    use_container_width=True
                )

            st.divider()

            show_reading_audio_player()
            st.divider()

            for paragraph in activity["passage"].strip().split("\n\n"):
                st.write(paragraph)

    with right:
        index = st.session_state.reading_question
        question = questions[index]

        st.progress((index + 1) / len(questions))
        st.subheader(
            f"Question {index + 1} of {len(questions)}"
        )
        st.caption(f"Reading Skill: {question['skill']}")
        st.write(question["question"])

        previous = st.session_state.reading_answers.get(index, [])

        if len(question["correct"]) == 2:
            st.caption("Select TWO correct answers.")
            selected = []

            for j, option in enumerate(question["options"]):
                checked = st.checkbox(
                    f"{chr(65+j)}. {option}",
                    value=j in previous,
                    key=f"reading_q{index}_option{j}"
                )
                if checked:
                    selected.append(j)

            st.session_state.reading_answers[index] = selected

            if len(selected) > 2:
                st.warning("Please select only TWO answers.")

        else:
            choices = list(range(len(question["options"])))

            selected = st.radio(
                "Select your answer:",
                choices,
                index=previous[0] if previous else None,
                format_func=lambda j: (
                    f"{chr(65+j)}. {question['options'][j]}"
                ),
                key=f"reading_q{index}"
            )

            st.session_state.reading_answers[index] = (
                [selected] if selected is not None else []
            )

        st.divider()
        col1, col2 = st.columns(2)

        with col1:
            if st.button(
                "⬅ Previous",
                disabled=index == 0,
                use_container_width=True
            ):
                st.session_state.reading_question -= 1
                st.rerun()

        with col2:
            valid_selection = (
                len(st.session_state.reading_answers.get(index, []))
                == len(question["correct"])
            )

            if index < len(questions) - 1:
                if st.button(
                    "Next ➡",
                    disabled=not valid_selection,
                    use_container_width=True
                ):
                    st.session_state.reading_question += 1
                    st.rerun()
            else:
                if st.button(
                    "Submit Answers",
                    type="primary",
                    disabled=not valid_selection,
                    use_container_width=True
                ):
                    st.session_state.reading_submitted = True
                    st.rerun()

    st.divider()

    if st.button("🌺 Change Reading Preferences"):
        reset_reading_answers()
        st.session_state.reading_started = False
        st.rerun()

def show_reading_module():
    initialize_reading_state()
    st.header("📖 Reading Comprehension")

    try:
        load_reading_activities()
    except Exception as e:
        st.error(f"Unable to load reading activities: {e}")
        return

    if not st.session_state.reading_started:
        show_personalization_screen()
    else:
        show_reading_assessment()
