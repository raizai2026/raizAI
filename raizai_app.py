import streamlit as st
from modules.reading import show_reading_module
from modules.graph_reading import show_graph_reading_module
from pathlib import Path

# ==================================================
# raizAI - ENGLISH LEARNING PLATFORM
# Rooted in Culture. Moving Forward.
# ==================================================


# RAIZAI_READING_MENU_V1

def show_reading_menu():

    if "reading_mode" not in st.session_state:
        st.session_state.reading_mode = None

    mode = st.session_state.reading_mode

    if mode is None:

        st.header("📖 Reading")

        st.write(
            "Choose how you would like to practice "
            "your English reading skills."
        )

        col1, col2 = st.columns(2, gap="large")

        with col1:

            with st.container(border=True):

                st.markdown("## 📖")

                st.subheader("Read and Understand")

                st.write(
                    "Explore engaging reading passages "
                    "that connect to your interests, "
                    "culture, and experiences."
                )

                st.markdown(
                    "**Practice your skills in:**"
                )

                st.markdown(
                    "- Main Idea\n"
                    "- Vocabulary in Context\n"
                    "- Supporting Details\n"
                    "- Making Inferences\n"
                    "- Author's Purpose"
                )

                st.caption(
                    "Choose your English proficiency "
                    "level and reading topic."
                )

                if st.button(
                    "📖 Read and Understand",
                    key="select_passage_reading",
                    use_container_width=True
                ):

                    st.session_state.reading_mode = "passage"

                    st.rerun()

        with col2:

            with st.container(border=True):

                st.markdown("## 📊")

                st.subheader("Read and Interpret")

                st.write(
                    "Explore graphs and informational "
                    "summaries to strengthen your "
                    "reading and interpretation skills."
                )

                st.markdown(
                    "**Practice your skills in:**"
                )

                st.markdown(
                    "- Identifying Inconsistencies\n"
                    "- Locating Information\n"
                    "- Comparing Information\n"
                    "- Making Inferences\n"
                    "- Author's Purpose"
                )

                st.caption(
                    "Available to all English "
                    "proficiency levels."
                )

                if st.button(
                    "📊 Read and Interpret",
                    key="select_graph_reading",
                    use_container_width=True
                ):

                    st.session_state.reading_mode = "graph"

                    st.rerun()

    else:

        if st.button(
            "⬅ Back to Reading Menu",
            key="back_to_reading_menu"
        ):

            st.session_state.reading_mode = None

            st.rerun()

        st.divider()

        if mode == "passage":

            show_reading_module()

        elif mode == "graph":

            show_graph_reading_module()


st.set_page_config(
    page_title="raizAI | English Learning",
    page_icon="🌺",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ==================================================
# THEME
# ==================================================

st.markdown("""
<style>
.stApp {
    background-color: #F4F7F9;
}

.block-container {
    max-width: 1250px;
    padding-top: 2rem;
}

h1, h2, h3 {
    color: #002B49;
}

.stButton > button {
    background-color: #008C95;
    color: white;
    border-radius: 12px;
    border: none;
    font-weight: 600;
    padding: 12px 20px;
}

.stButton > button:hover {
    background-color: #006D75;
    color: white;
}

div[data-testid="stVerticalBlockBorderWrapper"] {
    border-radius: 18px;
}
</style>
""", unsafe_allow_html=True)

# ==================================================
# SESSION STATE
# ==================================================

if "selected_module" not in st.session_state:
    st.session_state.selected_module = None

# ==================================================
# LOGO
# ==================================================

logo_path = Path(__file__).parent / "assets" / "raizai_logo.png"

left, center, right = st.columns([1, 2, 1])

with center:
    if logo_path.exists():
        st.image(str(logo_path), use_container_width=True)
    else:
        st.title("🌺 raizAI")

st.write("")

# ==================================================
# WELCOME BANNER
# Native Streamlit components - no HTML
# ==================================================

with st.container(border=True):

    st.title("🌺 Welcome to raizAI!")

    st.subheader(
        "Your Language. Your Culture. Your Journey."
    )

    st.write(
        "Discover a personalized way to improve your "
        "English through stories, conversations, and "
        "experiences that connect to your world."
    )



st.write("")
st.write("")

# ==================================================
# LEARNING MODULES
# ==================================================

st.header("Explore Your Learning Journey")

st.write(
    "Choose a learning skill to begin your English "
    "learning journey."
)

st.write("")

modules = [
    {
        "name": "Reading",
        "icon": "📖",
        "description": (
            "Explore stories and improve your "
            "reading comprehension."
        )
    },
    {
        "name": "Writing",
        "icon": "✍️",
        "description": (
            "Express your ideas and strengthen "
            "your writing skills."
        )
    },
    {
        "name": "Listening",
        "icon": "🎧",
        "description": (
            "Listen to conversations and improve "
            "your understanding."
        )
    },
    {
        "name": "Speaking",
        "icon": "🎤",
        "description": (
            "Practice conversations and develop "
            "your speaking confidence."
        )
    }
]

columns = st.columns(4)

for column, module in zip(columns, modules):

    with column:

        with st.container(border=True):

            st.markdown(
                f"## {module['icon']}"
            )

            st.subheader(module["name"])

            st.write(module["description"])

        if st.button(
            f"Start {module['name']}",
            key=module["name"],
            use_container_width=True
        ):
            st.session_state.selected_module = module["name"]


# ==================================================
# MODULE SELECTION
# ==================================================

if st.session_state.selected_module:

    st.divider()

    selected = st.session_state.selected_module

    if selected == "Reading":
        show_reading_menu()

    else:
        st.header(f"🌺 {selected} Module")
        st.info(
            f"The {selected} Module is currently "
            "under development."
        )

    if st.button("🏠 Back to Dashboard"):
        st.session_state.selected_module = None
        st.session_state.reading_mode = None
        st.rerun()

# ==================================================
# FOOTER
# ==================================================

st.write("")
st.divider()

st.markdown(
    "### 🌺 raizAI",
    text_alignment="center"
)

st.markdown(
    "Rooted in Culture. Moving Forward.",
    text_alignment="center"
)

st.markdown(
    "An AI-Powered Culturally Responsive English Learning Platform",
    text_alignment="center"
)
