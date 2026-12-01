import textwrap

import streamlit as st
import plotly.graph_objects as go
from streamlit_plotly_events import plotly_events
import json
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent
JSON_PATH = PROJECT_DIR / "graph_reading_activities_v1.json"


@st.cache_data
def load_graph_activities():
    with open(JSON_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def initialize_graph_state():

    defaults = {
        "graph_started": False,
        "graph_topic": "A Day at the Library",
        "graph_question": 0,
        "graph_answers": {},
        "graph_submitted": False,
        "graph_attempt": 0
    }

    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = (
                value.copy() if isinstance(value, dict) else value
            )


def reset_graph_answers():

    st.session_state.graph_question = 0
    st.session_state.graph_answers = {}
    st.session_state.graph_submitted = False
    st.session_state.graph_attempt += 1

    for key in list(st.session_state.keys()):
        if key.startswith("gr_widget_"):
            del st.session_state[key]


def get_graph_activity():

    activities = load_graph_activities()

    return activities[st.session_state.graph_topic]


# ==================================================
# MATPLOTLIB-STYLE INTERACTIVE GRAPH
# ==================================================

def create_bar_graph(graph, selected=None):

    colors = [
        "#4C78A8" for _ in graph["categories"]
    ]

    if selected is not None:
        colors[selected] = "#008C95"

    fig = go.Figure()

    fig.add_trace(
        go.Bar(
            x=graph["categories"],
            y=graph["values"],
            width=0.60,
            marker=dict(
                color=colors,
                line=dict(
                    color="black",
                    width=0.8
                )
            ),
            hoverinfo="none",
            selected=dict(
                marker=dict(
                    opacity=1,
                    color="#008C95"
                )
            ),
            unselected=dict(
                marker=dict(opacity=0.65)
            )
        )
    )

    fig.update_layout(
        title=dict(
            text="<br>".join(textwrap.wrap(graph["title"], width=34)),
            x=0.5,
            xanchor="center",
            font=dict(
                size=15,
                color="#002B49"
            )
        ),

        template="simple_white",

        font=dict(
            family="Arial",
            size=12,
            color="#222222"
        ),

        paper_bgcolor="white",
        plot_bgcolor="white",

        height=400,

        margin=dict(
            l=65,
            r=20,
            t=85,
            b=75
        ),

        showlegend=False,
        clickmode="event+select",
        dragmode="select",

        xaxis=dict(
            title=graph["x_label"],
            showline=True,
            linecolor="black",
            tickangle=0,
            automargin=True,
            fixedrange=True
        ),

        yaxis=dict(
            title=graph["y_label"],
            range=[
                graph["y_min"],
                graph["y_max"]
            ],
            dtick=graph["y_interval"],
            showgrid=True,
            gridcolor="#E0E0E0",
            gridwidth=1,
            showline=True,
            linecolor="black",
            fixedrange=True
        )
    )

    return fig


# ==================================================
# TOPIC SELECTION
# ==================================================

def show_graph_selection():

    activities = load_graph_activities()

    st.subheader("📊 Read and Interpret")

    st.write(
        "Explore graphs, read informational summaries, "
        "and practice interpreting information."
    )

    topic = st.selectbox(
        "Choose a reading activity:",
        list(activities.keys())
    )

    activity = activities[topic]

    with st.container(border=True):

        st.subheader(activity["title"])

        st.write(activity["directions"])

        st.plotly_chart(
            create_bar_graph(activity["graph"]),
            use_container_width=True,
            config={"displayModeBar": False}
        )

    st.info(
        "This activity contains five reading comprehension "
        "and graph interpretation questions."
    )

    if st.button(
        "📊 Start My Activity",
        key="gr_start",
        use_container_width=True
    ):

        st.session_state.graph_topic = topic
        st.session_state.graph_started = True

        reset_graph_answers()

        st.rerun()


# ==================================================
# ASSESSMENT
# ==================================================

def show_graph_assessment():

    activity = get_graph_activity()

    questions = activity["questions"]

    index = st.session_state.graph_question

    question = questions[index]

    attempt = st.session_state.graph_attempt

    answers = st.session_state.graph_answers

    previous = answers.get(index, [])

    left, right = st.columns([3, 2], gap="large")

    # ----------------------------------------------
    # LEFT PANEL: GRAPH AND SUMMARY
    # ----------------------------------------------

    with left:

        with st.container(border=True):

            st.subheader(activity["title"])

            st.write(activity["directions"])

            graph = activity["graph"]

            if question["type"] == "bar_selection":

                selected_bar = (
                    previous[0] if previous else None
                )

                fig = create_bar_graph(
                    graph,
                    selected=selected_bar
                )

                fig.update_layout(
                    clickmode="event",
                    dragmode=False
                )

                clicked_points = plotly_events(
                    fig,
                    click_event=True,
                    hover_event=False,
                    select_event=False,
                    override_height=400,
                    override_width="100%",
                    key=f"gr_widget_click_{attempt}"
                )

                if clicked_points:

                    point = clicked_points[-1]

                    selected_index = point.get("pointNumber")

                    if selected_index is None:
                        selected_index = point.get("pointIndex")

                    if selected_index is None:

                        category = point.get("x")

                        if category in graph["categories"]:

                            selected_index = (
                                graph["categories"].index(category)
                            )

                    if selected_index is not None:

                        selected_index = int(selected_index)

                        if 0 <= selected_index < len(graph["categories"]):

                            if answers.get(index, []) != [selected_index]:

                                answers[index] = [selected_index]

                                st.rerun()

            else:

                st.plotly_chart(
                    create_bar_graph(graph),
                    use_container_width=True,
                    key=f"gr_widget_static_{attempt}_{index}",
                    config={"displayModeBar": False}
                )

            st.divider()

            st.markdown(
                f"**{activity['summary_title']}**"
            )

            if question["type"] == "sentence_selection":

                st.caption(
                    "Click the sentence you want to select."
                )

                for i, sentence in enumerate(
                    activity["summary"]
                ):

                    selected = i in answers.get(index, [])

                    prefix = "● " if selected else ""

                    if st.button(
                        prefix + sentence,
                        key=f"gr_widget_sentence_{attempt}_{i}",
                        use_container_width=True
                    ):

                        answers[index] = [i]

                        st.rerun()

            else:

                st.write(
                    " ".join(activity["summary"])
                )

    # ----------------------------------------------
    # RIGHT PANEL: QUESTIONS
    # ----------------------------------------------

    with right:

        with st.container(border=True):

            st.progress(
                (index + 1) / len(questions)
            )

            st.subheader(
                f"Question {index + 1} of {len(questions)}"
            )

            st.caption(
                f"Reading Skill: {question['skill']}"
            )

            st.write(question["question"])

            question_type = question["type"]

            if question_type == "sentence_selection":

                st.info(
                    "Select a sentence in the summary "
                    "on the left."
                )

                selected = answers.get(index, [])

                if selected:

                    st.markdown("**Your selected sentence:**")

                    st.write(
                        activity["summary"][selected[0]]
                    )

            elif question_type == "bar_selection":

                st.info(
                    "Click the appropriate bar in the graph."
                )

                selected = answers.get(index, [])

                if selected:

                    st.markdown("**Your selected bar:**")

                    st.write(
                        graph["categories"][selected[0]]
                    )

            elif question_type == "multiple_selection":

                selected = []

                for i, option in enumerate(
                    question["options"]
                ):

                    checked = st.checkbox(
                        option,
                        value=i in previous,
                        key=f"gr_widget_{attempt}_{index}_{i}"
                    )

                    if checked:
                        selected.append(i)

                answers[index] = selected

                if len(selected) > 2:

                    st.warning(
                        "Please select only two answers."
                    )

            elif question_type == "multiple_choice":

                choices = list(
                    range(len(question["options"]))
                )

                selected = st.radio(
                    "Select your answer:",
                    choices,
                    index=previous[0] if previous else None,
                    format_func=lambda i: (
                        f"{chr(65+i)}. "
                        f"{question['options'][i]}"
                    ),
                    key=f"gr_widget_radio_{attempt}_{index}"
                )

                answers[index] = (
                    [selected]
                    if selected is not None
                    else []
                )

            st.divider()

            valid_selection = (
                len(answers.get(index, []))
                == len(question["correct"])
            )

            col1, col2 = st.columns(2)

            with col1:

                if st.button(
                    "⬅ Previous",
                    key="gr_previous",
                    disabled=index == 0,
                    use_container_width=True
                ):

                    st.session_state.graph_question -= 1

                    st.rerun()

            with col2:

                if index < len(questions) - 1:

                    if st.button(
                        "Next ➡",
                        key="gr_next",
                        disabled=not valid_selection,
                        use_container_width=True
                    ):

                        st.session_state.graph_question += 1

                        st.rerun()

                else:

                    all_answered = all(
                        len(answers.get(i, []))
                        == len(q["correct"])
                        for i, q in enumerate(questions)
                    )

                    if st.button(
                        "Submit Answers",
                        key="gr_submit",
                        disabled=not all_answered,
                        use_container_width=True
                    ):

                        st.session_state.graph_submitted = True

                        st.rerun()

    st.divider()

    if st.button(
        "🌺 Choose Another Activity",
        key="gr_change_activity"
    ):

        reset_graph_answers()

        st.session_state.graph_started = False

        st.rerun()


# ==================================================
# RESULTS AND FEEDBACK
# ==================================================

def get_question_options(activity, question):

    if question["type"] == "sentence_selection":

        return activity["summary"]

    if question["type"] == "bar_selection":

        return activity["graph"]["categories"]

    return question["options"]


def show_graph_results():

    activity = get_graph_activity()

    questions = activity["questions"]

    answers = st.session_state.graph_answers

    score = sum(
        sorted(answers.get(i, []))
        == sorted(question["correct"])
        for i, question in enumerate(questions)
    )

    percentage = score / len(questions)

    st.success(
        f"🎉 Your Score: {score} out of {len(questions)} "
        f"({percentage:.0%})"
    )

    st.progress(percentage)

    st.subheader("Review Your Answers")

    for i, question in enumerate(questions):

        selected = answers.get(i, [])

        correct = (
            sorted(selected)
            == sorted(question["correct"])
        )

        symbol = "✅" if correct else "❌"

        options = get_question_options(
            activity,
            question
        )

        with st.expander(
            f"{symbol} Question {i + 1}: "
            f"{question['skill']}"
        ):

            st.write(question["question"])

            st.markdown("**Your Answer:**")

            if selected:

                for j in selected:
                    st.write(options[j])

            else:

                st.write("No answer selected.")

            st.markdown("**Correct Answer:**")

            for j in question["correct"]:
                st.write(options[j])

            st.info(question["explanation"])

    st.divider()

    col1, col2 = st.columns(2)

    with col1:

        if st.button(
            "🔄 Try Again",
            key="gr_retry",
            use_container_width=True
        ):

            reset_graph_answers()

            st.rerun()

    with col2:

        if st.button(
            "🌺 Choose Another Activity",
            key="gr_results_change",
            use_container_width=True
        ):

            reset_graph_answers()

            st.session_state.graph_started = False

            st.rerun()


# ==================================================
# MAIN GRAPH READING MODULE
# ==================================================

def show_graph_reading_module():

    initialize_graph_state()

    try:

        load_graph_activities()

    except Exception as e:

        st.error(
            f"Unable to load graph activities: {e}"
        )

        return

    if not st.session_state.graph_started:

        show_graph_selection()

    elif st.session_state.graph_submitted:

        show_graph_results()

    else:

        show_graph_assessment()
