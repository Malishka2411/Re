import streamlit as st
import pandas as pd


from utils.gemini import (
    generate_study_pack,
    transcribe_audio
)

from utils.database import (
    save_study_pack_to_db,
    get_user_study_packs,
    get_study_pack_by_id,
    delete_study_pack,
    update_quiz_result,
)


# ============================================================
# PAGE CONFIG
# ============================================================

st.set_page_config(
    page_title="RecallAI",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ============================================================
# CUSTOM CSS
# ============================================================

st.markdown(
    """
    <style>

    /* Main application */

    .main {
        padding-top: 1rem;
    }

    /* Hide Streamlit branding */

    #MainMenu {
        visibility: hidden;
    }

    footer {
        visibility: hidden;
    }

    /* Hero */

    .hero-card {
        padding: 2rem;
        border-radius: 20px;
        margin-bottom: 1.5rem;
        border: 1px solid rgba(128,128,128,0.25);
        background: linear-gradient(
            135deg,
            rgba(100,100,100,0.08),
            rgba(100,100,100,0.02)
        );
    }

    .hero-title {
        font-size: 3rem;
        font-weight: 800;
        margin-bottom: 0.5rem;
    }

    .hero-subtitle {
        font-size: 1.15rem;
        opacity: 0.75;
        line-height: 1.6;
    }

    /* Feature cards */

    .feature-card {
        padding: 1.4rem;
        border-radius: 16px;
        border: 1px solid rgba(128,128,128,0.2);
        min-height: 160px;
        background: rgba(128,128,128,0.05);
    }

    .feature-icon {
        font-size: 2rem;
    }

    .feature-title {
        font-size: 1.15rem;
        font-weight: 700;
        margin-top: 0.5rem;
    }

    .feature-text {
        opacity: 0.7;
        line-height: 1.5;
    }

    /* Section titles */

    .section-title {
        font-size: 1.6rem;
        font-weight: 750;
        margin-top: 1.5rem;
        margin-bottom: 1rem;
    }

    /* Flashcard */

    .flashcard {
        padding: 3rem 2rem;
        border-radius: 22px;
        border: 1px solid rgba(128,128,128,0.3);
        text-align: center;
        min-height: 260px;
        display: flex;
        flex-direction: column;
        justify-content: center;
        background: rgba(128,128,128,0.05);
    }

    .flashcard-label {
        font-size: 0.85rem;
        text-transform: uppercase;
        letter-spacing: 0.12rem;
        opacity: 0.55;
        margin-bottom: 1rem;
    }

    .flashcard-question {
        font-size: 1.7rem;
        font-weight: 700;
        line-height: 1.4;
    }

    /* Transcript */

    .transcript-box {
        padding: 1.2rem;
        border-radius: 14px;
        border: 1px solid rgba(128,128,128,0.25);
        line-height: 1.7;
    }

    /* Status */

    .status-pill {
        display: inline-block;
        padding: 0.35rem 0.8rem;
        border-radius: 999px;
        font-size: 0.8rem;
        font-weight: 600;
        border: 1px solid rgba(128,128,128,0.3);
    }

    </style>
    """,
    unsafe_allow_html=True
)


# ============================================================
# GOOGLE AUTHENTICATION
# ============================================================

if not st.user.is_logged_in:

    st.markdown(
        """
        <div class="hero-card">
            <div class="hero-title">🧠 RecallAI</div>
            <div class="hero-subtitle">
                Sign in with Google to create, save and revisit
                your personalized AI study packs.
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.info("Your study history is private to your Google account.")

    if st.button(
        "🔐 Continue with Google",
        type="primary",
        use_container_width=True
    ):
        st.login("google")

    st.stop()


# ============================================================
# SESSION STATE
# ============================================================

DEFAULT_STATE = {

    "notes": "",

    "transcript": "",

    "study_pack": None,

    "flashcard_index": 0,

    "quiz_score": 0,

    "quiz_completed": False,

    "study_sessions": 0,

    "audio_processed": False,

    "mastered_cards": set(),

    "review_cards": set(),

    "previous_flashcards": 0,

    "previous_mcqs": 0,

    "previous_concepts": 0,

    "previous_exam_questions": 0,

    "current_study_pack_id": None,

    "current_study_pack_title": "Study Pack",

    "selected_history_id": None,

    "quiz_index": 0,

    "quiz_answers": {},

    "quiz_submitted": False,

    "quiz_finished": False,

    "quiz_saved_for_pack": None,

}


for key, value in DEFAULT_STATE.items():

    if key not in st.session_state:

        st.session_state[key] = value


# ============================================================
# HELPER FUNCTIONS
# ============================================================

def get_counts():

    study_pack = st.session_state.study_pack

    if not study_pack:

        return {
            "concepts": 0,
            "flashcards": 0,
            "mcqs": 0,
            "exam_questions": 0,
        }

    return {

        "concepts": len(
            study_pack.get(
                "key_concepts",
                []
            )
        ),

        "flashcards": len(
            study_pack.get(
                "flashcards",
                []
            )
        ),

        "mcqs": len(
            study_pack.get(
                "mcqs",
                []
            )
        ),

        "exam_questions": len(
            study_pack.get(
                "exam_questions",
                []
            )
        ),

    }


def save_study_pack(pack):

    """Load a study pack into the current Streamlit session."""

    st.session_state.study_pack = pack

    st.session_state.flashcard_index = 0

    st.session_state.quiz_score = 0

    st.session_state.quiz_completed = False

    st.session_state.quiz_index = 0

    st.session_state.quiz_answers = {}

    st.session_state.quiz_submitted = False

    st.session_state.quiz_finished = False

    st.session_state.quiz_saved_for_pack = None

    st.session_state.mastered_cards = set()

    st.session_state.review_cards = set()

    counts = get_counts()

    st.session_state.previous_concepts = counts["concepts"]

    st.session_state.previous_flashcards = counts["flashcards"]

    st.session_state.previous_mcqs = counts["mcqs"]

    st.session_state.previous_exam_questions = counts[
        "exam_questions"
    ]


def persist_study_pack(
    transcript: str,
    study_pack: dict,
    title: str = "Study Pack"
):
    """Save the generated pack to Supabase and load it locally."""

    saved_record = save_study_pack_to_db(
        transcript=transcript,
        study_pack=study_pack,
        title=title.strip() or "Study Pack",
    )

    save_study_pack(study_pack)

    if saved_record:
        st.session_state.current_study_pack_id = saved_record.get("id")
        st.session_state.current_study_pack_title = saved_record.get(
            "title", title
        )
        st.session_state.selected_history_id = saved_record.get("id")

    return saved_record


def load_saved_pack(record):
    """Load a Supabase study-pack record into the active session."""

    if not record:
        return False

    study_pack = record.get("study_pack") or {}

    save_study_pack(study_pack)

    st.session_state.notes = record.get("transcript") or ""
    st.session_state.transcript = record.get("transcript") or ""
    st.session_state.current_study_pack_id = record.get("id")
    st.session_state.current_study_pack_title = record.get(
        "title", "Study Pack"
    )
    st.session_state.selected_history_id = record.get("id")

    return True


def reset_quiz():
    """Reset quiz state for the currently selected study pack."""

    st.session_state.quiz_index = 0
    st.session_state.quiz_answers = {}
    st.session_state.quiz_submitted = False
    st.session_state.quiz_finished = False
    st.session_state.quiz_saved_for_pack = None
    st.session_state.quiz_score = 0



# ============================================================
# SIDEBAR
# ============================================================

with st.sidebar:

    st.markdown(
        "# 🧠 RecallAI"
    )

    st.caption(
        "AI-Powered Study Intelligence"
    )

    st.divider()

    page = st.radio(
        "Navigation",
        [
            "Home",
            "Voice Notes",
            "Generate Study Pack",
            "Flashcards",
            "Quiz",
            "Dashboard",
            "Study History",
        ]
    )

    st.divider()

    counts = get_counts()

    st.caption("CURRENT STUDY PACK")

    st.metric(
        "Study Materials",
        sum(counts.values())
    )

    try:
        saved_history_count = len(get_user_study_packs())
    except Exception:
        saved_history_count = 0

    st.metric(
        "Saved Study Packs",
        saved_history_count
    )

    st.divider()

    st.caption(
        "MirAI School of Technology"
    )

    st.caption(
        "B.Tech AI Capstone Project"
    )

    if st.button("Log out", use_container_width=True):
        st.logout()


# ============================================================
# HOME
# ============================================================

if page == "Home":

    st.markdown(
        """
        <div class="hero-card">

        <div class="hero-title">
        🧠 RecallAI
        </div>

        <div class="hero-subtitle">
        Turn messy lecture notes and spoken lectures
        into an intelligent, personalized study system.
        </div>

        </div>
        """,
        unsafe_allow_html=True
    )

    # --------------------------------------------------------
    # KPI ROW
    # --------------------------------------------------------

    counts = get_counts()

    col1, col2, col3, col4 = st.columns(4)

    with col1:

        st.metric(
            "Key Concepts",
            counts["concepts"],
            delta=(
                f"+{counts['concepts']}"
                if counts["concepts"] > 0
                else None
            )
        )

    with col2:

        st.metric(
            "Flashcards",
            counts["flashcards"],
            delta=(
                f"+{counts['flashcards']}"
                if counts["flashcards"] > 0
                else None
            )
        )

    with col3:

        st.metric(
            "Quiz Questions",
            counts["mcqs"],
            delta=(
                f"+{counts['mcqs']}"
                if counts["mcqs"] > 0
                else None
            )
        )

    with col4:

        st.metric(
            "Exam Questions",
            counts["exam_questions"],
            delta=(
                f"+{counts['exam_questions']}"
                if counts["exam_questions"] > 0
                else None
            )
        )

    st.divider()

    # --------------------------------------------------------
    # FEATURE CARDS
    # --------------------------------------------------------

    st.markdown(
        '<div class="section-title">How RecallAI Works</div>',
        unsafe_allow_html=True
    )

    col1, col2, col3 = st.columns(3)

    with col1:

        st.markdown(
            """
            <div class="feature-card">

            <div class="feature-icon">🎙️</div>

            <div class="feature-title">
            Speak Your Lecture
            </div>

            <div class="feature-text">
            Record a lecture or explanation using
            your microphone.
            </div>

            </div>
            """,
            unsafe_allow_html=True
        )

    with col2:

        st.markdown(
            """
            <div class="feature-card">

            <div class="feature-icon">🤖</div>

            <div class="feature-title">
            Gemini Intelligence
            </div>

            <div class="feature-text">
            Gemini transcribes, understands and
            structures your learning material.
            </div>

            </div>
            """,
            unsafe_allow_html=True
        )

    with col3:

        st.markdown(
            """
            <div class="feature-card">

            <div class="feature-icon">📚</div>

            <div class="feature-title">
            Smart Revision
            </div>

            <div class="feature-text">
            Get summaries, flashcards, quizzes
            and exam-oriented questions.
            </div>

            </div>
            """,
            unsafe_allow_html=True
        )

    st.divider()

    # --------------------------------------------------------
    # CURRENT SESSION
    # --------------------------------------------------------

    st.markdown(
        '<div class="section-title">Your Study Session</div>',
        unsafe_allow_html=True
    )

    if st.session_state.study_pack:

        col1, col2 = st.columns(2)

        with col1:

            st.success(
                "Study material is ready."
            )

            st.write(
                "Your latest AI-generated study pack "
                "is available across RecallAI."
            )

        with col2:

            st.info(
                f"Study packs generated: "
                f"{st.session_state.study_sessions}"
            )

    else:

        st.info(
            "No study pack yet. Start with Voice Notes "
            "or Generate Study Pack."
        )


# ============================================================
# VOICE NOTES
# ============================================================

elif page == "Voice Notes":

    st.markdown(
        """
        <div class="hero-card">

        <div class="hero-title">
        🎙️ Voice Notes
        </div>

        <div class="hero-subtitle">
        Turn your spoken lecture into structured
        study material using Gemini multimodal AI.
        </div>

        </div>
        """,
        unsafe_allow_html=True
    )

    st.write(
        """
        Record a lecture summary. RecallAI first
        transcribes your audio and then transforms
        the transcript into revision material.
        """
    )

    st.divider()

    st.subheader(
        "Record Your Lecture"
    )

    audio = st.audio_input(
        "Start recording",
        sample_rate=16000
    )

    if audio:

        audio_bytes = audio.getvalue()

        file_size_mb = (
            len(audio_bytes)
            / (1024 * 1024)
        )

        col1, col2, col3 = st.columns(3)

        with col1:

            st.metric(
                "Audio Size",
                f"{file_size_mb:.2f} MB"
            )

        with col2:

            st.metric(
                "Format",
                audio.type
            )

        with col3:

            st.metric(
                "Status",
                "Ready"
            )

        st.audio(
            audio
        )

        st.divider()

        difficulty = st.selectbox(
            "Question Difficulty",
            [
                "Easy",
                "Medium",
                "Hard"
            ],
            key="voice_difficulty"
        )

        voice_title = st.text_input(
            "Study Pack Title",
            value="Voice Lecture Study Pack",
            key="voice_title"
        )

        if st.button(
            "🧠 Process Lecture",
            type="primary",
            width="stretch"
        ):

            if file_size_mb > 18:

                st.error(
                    "Recording is too large. "
                    "Please record a shorter lecture."
                )

            else:

                try:

                    with st.status(
                        "RecallAI is processing your lecture...",
                        expanded=True
                    ):

                        st.write(
                            "🎙️ Sending audio to Gemini..."
                        )

                        transcript = transcribe_audio(
                            audio_bytes=audio_bytes,
                            mime_type=audio.type
                        )

                        st.session_state.transcript = transcript

                        st.write(
                            "📝 Transcript generated."
                        )

                        st.write(
                            "🤖 Generating study material..."
                        )

                        study_pack = generate_study_pack(
                            notes=transcript,
                            difficulty=difficulty
                        )

                        saved_record = persist_study_pack(
                            transcript=transcript,
                            study_pack=study_pack,
                            title=voice_title
                        )

                        if not saved_record:
                            raise RuntimeError(
                                "Study pack was generated but Supabase did not return a saved record."
                            )

                        st.session_state.notes = transcript

                        st.session_state.study_sessions += 1

                        st.session_state.audio_processed = True

                        st.write(
                            "📚 Study pack generated."
                        )

                    st.success(
                        "Lecture successfully transformed "
                        "into study material."
                    )

                except Exception as error:

                    st.error(
                        "Unable to process the recording."
                    )

                    with st.expander(
                        "Technical details"
                    ):

                        st.exception(error)

    # --------------------------------------------------------
    # TRANSCRIPT
    # --------------------------------------------------------

    if st.session_state.transcript:

        st.divider()

        st.subheader(
            "📝 Lecture Transcript"
        )

        with st.expander(
            "View Transcript",
            expanded=True
        ):

            st.markdown(
                f"""
                <div class="transcript-box">
                {st.session_state.transcript}
                </div>
                """,
                unsafe_allow_html=True
            )

    # --------------------------------------------------------
    # GENERATED RESULTS
    # --------------------------------------------------------

    if st.session_state.study_pack:

        study_pack = st.session_state.study_pack

        st.divider()

        st.subheader(
            "AI Study Pack"
        )

        counts = get_counts()

        col1, col2, col3, col4 = st.columns(4)

        with col1:

            st.metric(
                "Concepts",
                counts["concepts"]
            )

        with col2:

            st.metric(
                "Flashcards",
                counts["flashcards"]
            )

        with col3:

            st.metric(
                "MCQs",
                counts["mcqs"]
            )

        with col4:

            st.metric(
                "Exam Questions",
                counts["exam_questions"]
            )

        tabs = st.tabs(
            [
                "Summary",
                "Concepts",
                "Flashcards",
                "MCQs",
                "Exam Prep"
            ]
        )

        with tabs[0]:

            st.write(
                study_pack.get(
                    "summary",
                    "No summary available."
                )
            )

        with tabs[1]:

            for concept in study_pack.get(
                "key_concepts",
                []
            ):

                st.info(
                    concept
                )

        with tabs[2]:

            for index, card in enumerate(
                study_pack.get(
                    "flashcards",
                    []
                )
            ):

                with st.expander(
                    f"Card {index + 1}: "
                    f"{card.get('question', '')}"
                ):

                    st.write(
                        card.get(
                            "answer",
                            ""
                        )
                    )

        with tabs[3]:

            for index, question in enumerate(
                study_pack.get(
                    "mcqs",
                    []
                )
            ):

                with st.expander(
                    f"Question {index + 1}"
                ):

                    st.write(
                        question.get(
                            "question",
                            ""
                        )
                    )

                    for option in question.get(
                        "options",
                        []
                    ):

                        st.write(
                            f"• {option}"
                        )

        with tabs[4]:

            for index, question in enumerate(
                study_pack.get(
                    "exam_questions",
                    []
                )
            ):

                st.write(
                    f"**{index + 1}. "
                    f"{question.get('question', '')}**"
                )

                st.caption(
                    f"{question.get('marks', 0)} marks • "
                    f"{question.get('difficulty', '')}"
                )


# ============================================================
# GENERATE STUDY PACK
# ============================================================

elif page == "Generate Study Pack":

    st.markdown(
        """
        <div class="hero-card">

        <div class="hero-title">
        📝 Generate Study Pack
        </div>

        <div class="hero-subtitle">
        Paste your lecture notes and let Gemini
        transform them into exam-ready revision material.
        </div>

        </div>
        """,
        unsafe_allow_html=True
    )

    with st.form(
        "study_pack_form"
    ):

        notes = st.text_area(
            "Lecture Notes",
            height=320,
            placeholder=(
                "Paste your lecture notes here..."
            )
        )

        difficulty = st.select_slider(
            "Question Difficulty",
            options=[
                "Easy",
                "Medium",
                "Hard"
            ],
            value="Medium"
        )

        study_title = st.text_input(
            "Study Pack Title",
            value="Study Pack",
            help="Give this pack a name so it is easy to find later in Study History."
        )

        submitted = st.form_submit_button(
            "🚀 Generate Study Pack",
            use_container_width=True
        )

    if submitted:

        if not notes.strip():

            st.warning(
                "Please enter lecture notes first."
            )

        else:

            try:

                with st.spinner(
                    "Gemini is building your study system..."
                ):

                    study_pack = generate_study_pack(
                        notes=notes,
                        difficulty=difficulty
                    )

                saved_record = persist_study_pack(
                    transcript=notes,
                    study_pack=study_pack,
                    title=study_title
                )

                if not saved_record:
                    raise RuntimeError(
                        "Study pack was generated but Supabase did not return a saved record."
                    )

                st.session_state.notes = notes

                st.session_state.study_sessions += 1

                st.success(
                    "Study pack generated successfully!"
                )

            except Exception as error:

                st.error(
                    "Unable to generate study material."
                )

                with st.expander(
                    "Technical details"
                ):

                    st.exception(error)

    # --------------------------------------------------------
    # RESULTS
    # --------------------------------------------------------

    if st.session_state.study_pack:

        study_pack = st.session_state.study_pack

        st.divider()

        counts = get_counts()

        col1, col2, col3, col4 = st.columns(4)

        with col1:

            st.metric(
                "Key Concepts",
                counts["concepts"],
                delta=f"+{counts['concepts']}"
            )

        with col2:

            st.metric(
                "Flashcards",
                counts["flashcards"],
                delta=f"+{counts['flashcards']}"
            )

        with col3:

            st.metric(
                "MCQs",
                counts["mcqs"],
                delta=f"+{counts['mcqs']}"
            )

        with col4:

            st.metric(
                "Exam Questions",
                counts["exam_questions"],
                delta=f"+{counts['exam_questions']}"
            )

        st.divider()

        tabs = st.tabs(
            [
                "📖 Summary",
                "💡 Key Concepts",
                "🃏 Flashcards",
                "🧪 MCQs",
                "🎯 Exam Prep"
            ]
        )

        # ----------------------------------------------------
        # SUMMARY
        # ----------------------------------------------------

        with tabs[0]:

            st.subheader(
                "AI Summary"
            )

            st.write(
                study_pack.get(
                    "summary",
                    "No summary available."
                )
            )

        # ----------------------------------------------------
        # CONCEPTS
        # ----------------------------------------------------

        with tabs[1]:

            concepts = study_pack.get(
                "key_concepts",
                []
            )

            concept_columns = st.columns(2)

            for index, concept in enumerate(
                concepts
            ):

                with concept_columns[
                    index % 2
                ]:

                    st.info(
                        concept
                    )

        # ----------------------------------------------------
        # FLASHCARDS
        # ----------------------------------------------------

        with tabs[2]:

            flashcards = study_pack.get(
                "flashcards",
                []
            )

            for index, card in enumerate(
                flashcards
            ):

                with st.expander(
                    f"🃏 Card {index + 1} — "
                    f"{card.get('question', '')}"
                ):

                    st.write(
                        f"**Answer:** "
                        f"{card.get('answer', '')}"
                    )

                    st.caption(
                        f"Difficulty: "
                        f"{card.get('difficulty', 'Medium')}"
                    )

        # ----------------------------------------------------
        # MCQS
        # ----------------------------------------------------

        with tabs[3]:

            mcqs = study_pack.get(
                "mcqs",
                []
            )

            for index, question in enumerate(
                mcqs
            ):

                with st.expander(
                    f"Question {index + 1}"
                ):

                    st.write(
                        f"**{question.get('question', '')}**"
                    )

                    for option in question.get(
                        "options",
                        []
                    ):

                        st.write(
                            f"• {option}"
                        )

                    st.success(
                        "Correct Answer: "
                        + question.get(
                            "correct_answer",
                            ""
                        )
                    )

                    st.caption(
                        question.get(
                            "explanation",
                            ""
                        )
                    )

        # ----------------------------------------------------
        # EXAM PREP
        # ----------------------------------------------------

        with tabs[4]:

            exam_questions = study_pack.get(
                "exam_questions",
                []
            )

            for index, question in enumerate(
                exam_questions
            ):

                st.write(
                    f"**{index + 1}. "
                    f"{question.get('question', '')}**"
                )

                st.caption(
                    f"{question.get('marks', 0)} marks • "
                    f"{question.get('difficulty', '')}"
                )


# ============================================================
# STUDY HISTORY
# ============================================================

elif page == "Study History":

    st.html("""
    <div class="hero-card">
        <div class="hero-title">📚 Study History</div>
        <div class="hero-subtitle">
            Revisit your previously generated study packs.
            Opening an old pack does not call Gemini again.
        </div>
    </div>
    """)

    try:
        history = get_user_study_packs()
    except Exception as error:
        history = []
        st.error("Unable to load your Study History.")
        with st.expander("Technical details"):
            st.exception(error)

    if not history:
        st.info(
            "No previous study packs yet. Generate your first study pack "
            "from Voice Notes or Generate Study Pack."
        )
    else:
        st.success(f"{len(history)} saved study pack(s) found.")

        for record in history:
            record_id = record.get("id")
            title = record.get("title") or "Study Pack"
            created_at = record.get("created_at") or ""
            study_data = record.get("study_pack") or {}

            concepts = study_data.get("key_concepts", [])
            flashcards = study_data.get("flashcards", [])
            mcqs = study_data.get("mcqs", [])
            exam_questions = study_data.get("exam_questions", [])
            summary = study_data.get("summary", "")

            with st.container(border=True):
                st.subheader(f"📚 {title}")

                if created_at:
                    st.caption(f"Created: {str(created_at).replace('T', ' ').split('.')[0]}")

                col1, col2, col3, col4 = st.columns(4)

                with col1:
                    st.metric("Concepts", len(concepts))
                with col2:
                    st.metric("Flashcards", len(flashcards))
                with col3:
                    st.metric("MCQs", len(mcqs))
                with col4:
                    st.metric("Exam Questions", len(exam_questions))

                if summary:
                    with st.expander("Preview Summary"):
                        st.write(summary)

                open_col, delete_col = st.columns([4, 1])

                with open_col:
                    if st.button(
                        "📖 Open Study Pack",
                        key=f"history_open_{record_id}",
                        use_container_width=True
                    ):
                        try:
                            selected = get_study_pack_by_id(record_id)
                            if selected and load_saved_pack(selected):
                                st.success(
                                    f"Loaded '{selected.get('title', 'Study Pack')}'. "
                                    "Gemini was not called."
                                )
                                st.rerun()
                            else:
                                st.error("This study pack could not be found.")
                        except Exception as error:
                            st.error("Unable to open this study pack.")
                            with st.expander("Technical details"):
                                st.exception(error)

                with delete_col:
                    if st.button(
                        "🗑️",
                        key=f"history_delete_{record_id}",
                        help="Delete this study pack",
                        use_container_width=True
                    ):
                        try:
                            delete_study_pack(record_id)
                            if st.session_state.get("current_study_pack_id") == record_id:
                                st.session_state.current_study_pack_id = None
                                st.session_state.study_pack = None
                                st.session_state.notes = ""
                                st.session_state.transcript = ""
                            st.success("Study pack deleted.")
                            st.rerun()
                        except Exception as error:
                            st.error("Unable to delete this study pack.")
                            with st.expander("Technical details"):
                                st.exception(error)

    # --------------------------------------------------------
    # CURRENTLY OPENED HISTORICAL PACK
    # --------------------------------------------------------

    if st.session_state.get("selected_history_id"):
        opened_id = st.session_state.selected_history_id
        opened = None

        try:
            opened = get_study_pack_by_id(opened_id)
        except Exception:
            opened = None

        if opened:
            opened_data = opened.get("study_pack") or {}

            st.divider()
            st.subheader(
                f"📖 {opened.get('title', 'Opened Study Pack')}"
            )
            st.caption(
                "Loaded from Supabase — no Gemini request was made."
            )

            tabs = st.tabs([
                "📖 Summary",
                "💡 Key Concepts",
                "🃏 Flashcards",
                "🧪 MCQs",
                "🎯 Exam Prep"
            ])

            with tabs[0]:
                st.write(
                    opened_data.get(
                        "summary",
                        "No summary available."
                    )
                )

            with tabs[1]:
                concepts = opened_data.get("key_concepts", [])
                concept_columns = st.columns(2)
                for index, concept in enumerate(concepts):
                    with concept_columns[index % 2]:
                        st.info(concept)

            with tabs[2]:
                for index, card in enumerate(
                    opened_data.get("flashcards", [])
                ):
                    with st.expander(
                        f"🃏 Card {index + 1} — {card.get('question', '')}"
                    ):
                        st.write(f"**Answer:** {card.get('answer', '')}")
                        st.caption(
                            f"Difficulty: {card.get('difficulty', 'Medium')}"
                        )

            with tabs[3]:
                for index, question in enumerate(
                    opened_data.get("mcqs", [])
                ):
                    with st.expander(f"Question {index + 1}"):
                        st.write(f"**{question.get('question', '')}**")
                        for option in question.get("options", []):
                            st.write(f"• {option}")
                        st.success(
                            "Correct Answer: "
                            + question.get("correct_answer", "")
                        )
                        st.caption(question.get("explanation", ""))

            with tabs[4]:
                for index, question in enumerate(
                    opened_data.get("exam_questions", [])
                ):
                    st.write(
                        f"**{index + 1}. {question.get('question', '')}**"
                    )
                    st.caption(
                        f"{question.get('marks', 0)} marks • "
                        f"{question.get('difficulty', '')}"
                    )

            st.divider()

            if st.button(
                "Use This Pack in Flashcards & Quiz",
                type="primary",
                use_container_width=True
            ):
                save_study_pack(opened_data)
                st.success(
                    "This historical pack is now your active study pack. "
                    "Open Flashcards, Quiz or Dashboard from the sidebar."
                )
                st.rerun()

# ============================================================
# FLASHCARDS
# ============================================================

elif page == "Flashcards":

    st.markdown(
        """
        <div class="hero-card">

        <div class="hero-title">
        🃏 Flashcard Study Mode
        </div>

        <div class="hero-subtitle">
        Test your memory, reveal the answer and mark
        concepts as mastered or needing revision.
        </div>

        </div>
        """,
        unsafe_allow_html=True
    )

    study_pack = st.session_state.study_pack

    # --------------------------------------------------------
    # NO STUDY PACK
    # --------------------------------------------------------

    if not study_pack:

        st.info(
            "No flashcards available yet. "
            "Generate a study pack first."
        )

        st.write("")

        st.button(
            "📝 Go to Generate Study Pack",
            disabled=True
        )

    else:

        flashcards = study_pack.get(
            "flashcards",
            []
        )

        if not flashcards:

            st.warning(
                "No flashcards were generated."
            )

        else:

            # ------------------------------------------------
            # CURRENT CARD
            # ------------------------------------------------

            total_cards = len(flashcards)

            index = st.session_state.flashcard_index

            # Safety check
            index = max(
                0,
                min(
                    index,
                    total_cards - 1
                )
            )

            card = flashcards[index]

            progress = (
                (index + 1)
                / total_cards
            )

            # ------------------------------------------------
            # PROGRESS
            # ------------------------------------------------

            col1, col2 = st.columns(
                [3, 1]
            )

            with col1:

                st.progress(
                    progress
                )

            with col2:

                st.caption(
                    f"Card {index + 1} / {total_cards}"
                )

            # ------------------------------------------------
            # FLASHCARD
            # ------------------------------------------------

            st.markdown(
                f"""
                <div class="flashcard">

                <div class="flashcard-label">
                QUESTION
                </div>

                <div class="flashcard-question">
                {card.get("question", "Question unavailable")}
                </div>

                </div>
                """,
                unsafe_allow_html=True
            )

            st.write("")

            # ------------------------------------------------
            # REVEAL ANSWER
            # ------------------------------------------------

            with st.expander(
                "👁️ Reveal Answer"
            ):

                st.subheader(
                    "Answer"
                )

                st.write(
                    card.get(
                        "answer",
                        "Answer unavailable"
                    )
                )

                difficulty = card.get(
                    "difficulty",
                    "Medium"
                )

                st.caption(
                    f"Difficulty: {difficulty}"
                )

            st.write("")

            # ------------------------------------------------
            # CARD STATUS
            # ------------------------------------------------

            is_mastered = (
                index
                in st.session_state.mastered_cards
            )

            is_review = (
                index
                in st.session_state.review_cards
            )

            if is_mastered:

                st.success(
                    "✓ You marked this card as mastered."
                )

            elif is_review:

                st.warning(
                    "🔄 This card is marked for review."
                )

            # ------------------------------------------------
            # ACTION BUTTONS
            # ------------------------------------------------

            col1, col2 = st.columns(2)

            with col1:

                if st.button(
                    "✓ Mark as Mastered",
                    use_container_width=True
                ):

                    st.session_state.mastered_cards.add(
                        index
                    )

                    st.session_state.review_cards.discard(
                        index
                    )

                    st.rerun()

            with col2:

                if st.button(
                    "🔄 Review Later",
                    use_container_width=True
                ):

                    st.session_state.review_cards.add(
                        index
                    )

                    st.session_state.mastered_cards.discard(
                        index
                    )

                    st.rerun()

            st.divider()

            # ------------------------------------------------
            # NAVIGATION
            # ------------------------------------------------

            col1, col2, col3 = st.columns(
                [1, 1, 1]
            )

            with col1:

                if st.button(
                    "← Previous",
                    disabled=index == 0,
                    use_container_width=True
                ):

                    st.session_state.flashcard_index -= 1

                    st.rerun()

            with col2:

                if st.button(
                    "🔀 Random",
                    use_container_width=True
                ):

                    import random

                    available_indexes = list(
                        range(total_cards)
                    )

                    available_indexes.remove(
                        index
                    )

                    if available_indexes:

                        st.session_state.flashcard_index = (
                            random.choice(
                                available_indexes
                            )
                        )

                        st.rerun()

            with col3:

                if st.button(
                    "Next →",
                    disabled=(
                        index == total_cards - 1
                    ),
                    use_container_width=True
                ):

                    st.session_state.flashcard_index += 1

                    st.rerun()

            st.divider()

            # ------------------------------------------------
            # STUDY PROGRESS
            # ------------------------------------------------

            mastered = len(
                st.session_state.mastered_cards
            )

            review = len(
                st.session_state.review_cards
            )

            remaining = max(
                0,
                total_cards - mastered
            )

            st.subheader(
                "Your Progress"
            )

            col1, col2, col3 = st.columns(3)

            with col1:

                st.metric(
                    "✓ Mastered",
                    mastered,
                    delta=(
                        "Great!"
                        if mastered > 0
                        else None
                    )
                )

            with col2:

                st.metric(
                    "🔄 Review",
                    review
                )

            with col3:

                st.metric(
                    "Remaining",
                    remaining
                )

            # ------------------------------------------------
            # MASTERY PROGRESS
            # ------------------------------------------------

            if total_cards > 0:

                mastery_percentage = (
                    mastered / total_cards
                )

                st.write(
                    "Mastery Progress"
                )

                st.progress(
                    mastery_percentage
                )

                st.caption(
                    f"{mastered} of {total_cards} "
                    f"flashcards mastered "
                    f"({mastery_percentage * 100:.0f}%)"
                )

# ============================================================
# QUIZ
# ============================================================

elif page == "Quiz":

    st.markdown(
        """
        <div class="hero-card">

        <div class="hero-title">
        🧪 AI Quiz
        </div>

        <div class="hero-subtitle">
        Test your understanding using questions
        generated from your own study material.
        </div>

        </div>
        """,
        unsafe_allow_html=True
    )

    study_pack = st.session_state.study_pack

    # --------------------------------------------------------
    # NO STUDY PACK
    # --------------------------------------------------------

    if not study_pack:

        st.info(
            "Generate a study pack first to start your quiz."
        )

    else:

        mcqs = study_pack.get(
            "mcqs",
            []
        )

        if not mcqs:

            st.warning(
                "No quiz questions are available."
            )

        else:

            total_questions = len(mcqs)

            # ------------------------------------------------
            # INITIALIZE QUIZ STATE
            # ------------------------------------------------

            if "quiz_index" not in st.session_state:

                st.session_state.quiz_index = 0

            if "quiz_answers" not in st.session_state:

                st.session_state.quiz_answers = {}

            if "quiz_submitted" not in st.session_state:

                st.session_state.quiz_submitted = False

            if "quiz_finished" not in st.session_state:

                st.session_state.quiz_finished = False

            # ------------------------------------------------
            # QUIZ COMPLETE
            # ------------------------------------------------

            if st.session_state.quiz_finished:

                score = 0

                for question_index, answer in (
                    st.session_state.quiz_answers.items()
                ):

                    question = mcqs[question_index]

                    if answer == question.get(
                        "correct_answer"
                    ):

                        score += 1

                percentage = (
                    score / total_questions
                ) * 100

                st.markdown(
                    """
                    <div class="flashcard">

                    <div class="flashcard-label">
                    QUIZ COMPLETE
                    </div>

                    <div class="flashcard-question">
                    🏆 Excellent effort!
                    </div>

                    </div>
                    """,
                    unsafe_allow_html=True
                )

                st.write("")

                col1, col2, col3 = st.columns(3)

                with col1:

                    st.metric(
                        "Score",
                        f"{score}/{total_questions}"
                    )

                with col2:

                    st.metric(
                        "Accuracy",
                        f"{percentage:.0f}%"
                    )

                with col3:

                    if percentage >= 80:

                        performance = "Excellent"

                    elif percentage >= 60:

                        performance = "Good"

                    else:

                        performance = "Needs Revision"

                    st.metric(
                        "Performance",
                        performance
                    )

                st.progress(
                    percentage / 100
                )

                st.write("")

                if percentage >= 80:

                    st.success(
                        "Excellent! You have a strong "
                        "understanding of this topic."
                    )

                elif percentage >= 60:

                    st.info(
                        "Good work! Review the flashcards "
                        "once more to strengthen your knowledge."
                    )

                else:

                    st.warning(
                        "You should revise the study material "
                        "and attempt the quiz again."
                    )

                st.divider()

                # --------------------------------------------
                # QUESTION REVIEW
                # --------------------------------------------

                st.subheader(
                    "Question Review"
                )

                for question_index, question in enumerate(
                    mcqs
                ):

                    user_answer = (
                        st.session_state.quiz_answers.get(
                            question_index,
                            "Not answered"
                        )
                    )

                    correct_answer = question.get(
                        "correct_answer",
                        ""
                    )

                    if user_answer == correct_answer:

                        st.success(
                            f"Question {question_index + 1}: "
                            "Correct"
                        )

                    else:

                        st.error(
                            f"Question {question_index + 1}: "
                            "Incorrect"
                        )

                    with st.expander(
                        "View Question"
                    ):

                        st.write(
                            question.get(
                                "question",
                                ""
                            )
                        )

                        st.write(
                            f"**Your answer:** "
                            f"{user_answer}"
                        )

                        st.write(
                            f"**Correct answer:** "
                            f"{correct_answer}"
                        )

                        st.caption(
                            question.get(
                                "explanation",
                                ""
                            )
                        )

                st.divider()

                if st.button(
                    "🔄 Retake Quiz",
                    type="primary",
                    use_container_width=True
                ):

                    st.session_state.quiz_index = 0

                    st.session_state.quiz_answers = {}

                    st.session_state.quiz_submitted = False

                    st.session_state.quiz_finished = False

                    st.rerun()

            # ------------------------------------------------
            # ACTIVE QUIZ
            # ------------------------------------------------

            else:

                current_index = (
                    st.session_state.quiz_index
                )

                question = mcqs[current_index]

                progress = (
                    (current_index + 1)
                    / total_questions
                )

                # --------------------------------------------
                # PROGRESS
                # --------------------------------------------

                col1, col2 = st.columns(
                    [3, 1]
                )

                with col1:

                    st.progress(
                        progress
                    )

                with col2:

                    st.caption(
                        f"Question "
                        f"{current_index + 1} / "
                        f"{total_questions}"
                    )

                st.write("")

                # --------------------------------------------
                # QUESTION
                # --------------------------------------------

                st.markdown(
                    f"""
                    <div class="flashcard">

                    <div class="flashcard-label">
                    QUESTION {current_index + 1}
                    </div>

                    <div class="flashcard-question">
                    {question.get("question", "")}
                    </div>

                    </div>
                    """,
                    unsafe_allow_html=True
                )

                st.write("")

                options = question.get(
                    "options",
                    []
                )

                # --------------------------------------------
                # ANSWER SELECTION
                # --------------------------------------------

                selected_answer = st.radio(
                    "Choose your answer",
                    options,
                    key=f"quiz_answer_{current_index}"
                )

                st.write("")

                # --------------------------------------------
                # SUBMIT ANSWER
                # --------------------------------------------

                if not st.session_state.quiz_submitted:

                    if st.button(
                        "✓ Submit Answer",
                        type="primary",
                        use_container_width=True
                    ):

                        st.session_state.quiz_answers[
                            current_index
                        ] = selected_answer

                        st.session_state.quiz_submitted = True

                        st.rerun()

                # --------------------------------------------
                # ANSWER FEEDBACK
                # --------------------------------------------

                else:

                    correct_answer = question.get(
                        "correct_answer",
                        ""
                    )

                    if (
                        st.session_state.quiz_answers.get(
                            current_index
                        )
                        == correct_answer
                    ):

                        st.success(
                            "✓ Correct answer!"
                        )

                    else:

                        st.error(
                            "✗ Incorrect answer."
                        )

                        st.info(
                            f"Correct answer: "
                            f"{correct_answer}"
                        )

                    with st.expander(
                        "💡 Explanation"
                    ):

                        st.write(
                            question.get(
                                "explanation",
                                "No explanation available."
                            )
                        )

                    st.write("")

                    # ----------------------------------------
                    # NEXT QUESTION
                    # ----------------------------------------

                    if current_index < (
                        total_questions - 1
                    ):

                        if st.button(
                            "Next Question →",
                            type="primary",
                            use_container_width=True
                        ):

                            st.session_state.quiz_index += 1

                            st.session_state.quiz_submitted = False

                            st.rerun()

                    else:

                        if st.button(
                            "🏆 Finish Quiz",
                            type="primary",
                            use_container_width=True
                        ):

                            final_score = 0

                            for question_index, answer in st.session_state.quiz_answers.items():
                                if answer == mcqs[question_index].get("correct_answer"):
                                    final_score += 1

                            st.session_state.quiz_score = final_score
                            st.session_state.quiz_finished = True
                            st.session_state.quiz_submitted = False

                            record_id = st.session_state.get("current_study_pack_id")

                            if record_id:
                                try:
                                    update_quiz_result(
                                        record_id,
                                        final_score,
                                        total_questions
                                    )
                                    st.session_state.quiz_saved_for_pack = record_id
                                except Exception as error:
                                    st.warning(
                                        "Quiz finished, but the score could not be saved to Study History."
                                    )

                            st.rerun()

# ============================================================
# DASHBOARD
# ============================================================

elif page == "Dashboard":

    # --------------------------------------------------------
    # HEADER
    # --------------------------------------------------------

    st.markdown(
        """
        <div class="hero-card">

        <div class="hero-title">
        📊 Study Intelligence Dashboard
        </div>

        <div class="hero-subtitle">
        Track your generated learning material,
        flashcard mastery and quiz performance
        from one intelligent dashboard.
        </div>

        </div>
        """,
        unsafe_allow_html=True
    )

    study_pack = st.session_state.study_pack

    # --------------------------------------------------------
    # EMPTY STATE
    # --------------------------------------------------------

    if not study_pack:

        st.info(
            "Your dashboard is waiting for data. "
            "Generate a study pack first."
        )

    else:

        # ====================================================
        # DATA EXTRACTION
        # ====================================================

        concepts = study_pack.get(
            "key_concepts",
            []
        )

        flashcards = study_pack.get(
            "flashcards",
            []
        )

        mcqs = study_pack.get(
            "mcqs",
            []
        )

        exam_questions = study_pack.get(
            "exam_questions",
            []
        )

        summary = study_pack.get(
            "summary",
            ""
        )

        # ====================================================
        # MAIN KPI CARDS
        # ====================================================

        st.subheader(
            "📚 Study Pack Overview"
        )

        col1, col2, col3, col4 = st.columns(4)

        with col1:

            st.metric(
                "Key Concepts",
                len(concepts),
                delta=(
                    f"+{len(concepts)} generated"
                    if len(concepts) > 0
                    else None
                )
            )

        with col2:

            st.metric(
                "Flashcards",
                len(flashcards),
                delta=(
                    f"+{len(flashcards)} generated"
                    if len(flashcards) > 0
                    else None
                )
            )

        with col3:

            st.metric(
                "MCQs",
                len(mcqs),
                delta=(
                    f"+{len(mcqs)} generated"
                    if len(mcqs) > 0
                    else None
                )
            )

        with col4:

            st.metric(
                "Exam Questions",
                len(exam_questions),
                delta=(
                    f"+{len(exam_questions)} generated"
                    if len(exam_questions) > 0
                    else None
                )
            )

        st.divider()

        # ====================================================
        # SECONDARY KPIs
        # ====================================================

        mastered = len(
            st.session_state.mastered_cards
        )

        review = len(
            st.session_state.review_cards
        )

        if len(flashcards) > 0:

            mastery_percentage = (
                mastered / len(flashcards)
            ) * 100

        else:

            mastery_percentage = 0

        if st.session_state.quiz_finished:

            quiz_score = 0

            for question_index, answer in (
                st.session_state.quiz_answers.items()
            ):

                if (
                    question_index
                    < len(mcqs)
                    and answer
                    == mcqs[question_index].get(
                        "correct_answer"
                    )
                ):

                    quiz_score += 1

            quiz_percentage = (
                quiz_score / len(mcqs) * 100
                if mcqs
                else 0
            )

        else:

            quiz_score = 0

            quiz_percentage = 0

        col1, col2, col3, col4 = st.columns(4)

        with col1:

            st.metric(
                "Study Sessions",
                st.session_state.study_sessions
            )

        with col2:

            st.metric(
                "Cards Mastered",
                mastered,
                delta=(
                    f"{mastery_percentage:.0f}% mastery"
                    if mastered > 0
                    else None
                )
            )

        with col3:

            st.metric(
                "Cards for Review",
                review
            )

        with col4:

            st.metric(
                "Quiz Accuracy",
                (
                    f"{quiz_percentage:.0f}%"
                    if st.session_state.quiz_finished
                    else "Not attempted"
                )
            )

        st.divider()

        # ====================================================
        # TWO-COLUMN ANALYTICS
        # ====================================================

        left, right = st.columns(
            2,
            gap="large"
        )

        # ----------------------------------------------------
        # MATERIAL DISTRIBUTION
        # ----------------------------------------------------

        with left:

            st.subheader(
                "📈 Study Material Distribution"
            )

            distribution_df = pd.DataFrame(
                {
                    "Material": [
                        "Key Concepts",
                        "Flashcards",
                        "MCQs",
                        "Exam Questions"
                    ],

                    "Count": [
                        len(concepts),
                        len(flashcards),
                        len(mcqs),
                        len(exam_questions)
                    ]
                }
            )

            st.bar_chart(
                distribution_df.set_index(
                    "Material"
                ),
                use_container_width=True
            )

            with st.expander(
                "View underlying data"
            ):

                st.dataframe(
                    distribution_df,
                    use_container_width=True,
                    hide_index=True
                )

        # ----------------------------------------------------
        # FLASHCARD MASTERY
        # ----------------------------------------------------

        with right:

            st.subheader(
                "🃏 Flashcard Mastery"
            )

            mastery_df = pd.DataFrame(
                {
                    "Status": [
                        "Mastered",
                        "Review",
                        "Remaining"
                    ],

                    "Cards": [
                        mastered,
                        review,
                        max(
                            0,
                            len(flashcards)
                            - mastered
                            - review
                        )
                    ]
                }
            )

            st.bar_chart(
                mastery_df.set_index(
                    "Status"
                ),
                use_container_width=True
            )

            st.progress(
                mastery_percentage / 100
            )

            st.caption(
                f"{mastered} of {len(flashcards)} "
                f"flashcards mastered "
                f"({mastery_percentage:.0f}%)"
            )

        st.divider()

        # ====================================================
        # QUIZ PERFORMANCE
        # ====================================================

        st.subheader(
            "🧪 Quiz Performance"
        )

        if not st.session_state.quiz_finished:

            st.info(
                "Complete the AI Quiz to unlock "
                "your performance analytics."
            )

        else:

            col1, col2 = st.columns(
                2,
                gap="large"
            )

            with col1:

                st.metric(
                    "Final Score",
                    f"{quiz_score}/{len(mcqs)}"
                )

                st.progress(
                    quiz_percentage / 100
                )

            with col2:

                if quiz_percentage >= 80:

                    status = "Excellent"

                elif quiz_percentage >= 60:

                    status = "Good"

                else:

                    status = "Needs Revision"

                st.metric(
                    "Performance",
                    status,
                    delta=f"{quiz_percentage:.0f}% accuracy"
                )

                if quiz_percentage >= 80:

                    st.success(
                        "Strong understanding detected."
                    )

                elif quiz_percentage >= 60:

                    st.info(
                        "Good understanding. "
                        "A little more revision can improve your score."
                    )

                else:

                    st.warning(
                        "Review your flashcards before "
                        "attempting the quiz again."
                    )

        st.divider()

        # ====================================================
        # FLASHCARD DATA TABLE
        # ====================================================

        st.subheader(
            "🃏 Flashcard Dataset"
        )

        if flashcards:

            flashcard_rows = []

            for index, card in enumerate(
                flashcards
            ):

                if index in st.session_state.mastered_cards:

                    status = "Mastered"

                elif index in st.session_state.review_cards:

                    status = "Review"

                else:

                    status = "Not Attempted"

                flashcard_rows.append(
                    {
                        "Card": index + 1,

                        "Question": card.get(
                            "question",
                            ""
                        ),

                        "Difficulty": card.get(
                            "difficulty",
                            "Medium"
                        ),

                        "Status": status
                    }
                )

            flashcard_df = pd.DataFrame(
                flashcard_rows
            )

            st.dataframe(
                flashcard_df,
                use_container_width=True,
                hide_index=True
            )

        else:

            st.info(
                "No flashcards available."
            )

        st.divider()

        # ====================================================
        # KEY CONCEPTS
        # ====================================================

        st.subheader(
            "💡 Key Concepts"
        )

        if concepts:

            concept_columns = st.columns(
                2
            )

            for index, concept in enumerate(
                concepts
            ):

                with concept_columns[
                    index % 2
                ]:

                    st.info(
                        concept
                    )

        else:

            st.info(
                "No key concepts available."
            )

        st.divider()

        # ====================================================
        # AI SUMMARY
        # ====================================================

        with st.expander(
            "📖 View AI-Generated Summary"
        ):

            st.write(
                summary
            )

        # ====================================================
        # SYSTEM INFORMATION
        # ====================================================

        with st.expander(
            "⚙️ RecallAI Technical Architecture"
        ):

            st.markdown(
                """
                ### AI Pipeline

                **Input Layer**

                🎙️ Microphone / 📝 Text Notes

                ↓

                **Processing Layer**

                Google Gemini Multimodal AI

                ↓

                **Knowledge Extraction**

                Summary → Key Concepts

                ↓

                **Study Generation**

                Flashcards → MCQs → Exam Questions

                ↓

                **Analytics Layer**

                Pandas DataFrames + Streamlit Charts

                ↓

                **Learning Interface**

                Flashcards + Quiz + Dashboard

                ### Technology Stack

                | Layer | Technology |
                |---|---|
                | Frontend | Streamlit |
                | AI Engine | Google Gemini |
                | Data Processing | Pandas |
                | State Management | `st.session_state` |
                | Visualization | Streamlit Charts |
                | Input | Text + Audio |
                """
            )