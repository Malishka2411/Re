import streamlit as st


def section_header(title: str, subtitle: str | None = None, icon: str = ""):
    """Reusable native Streamlit section header."""
    heading = f"{icon} {title}".strip()
    st.markdown(f"### {heading}")
    if subtitle:
        st.caption(subtitle)


def study_pack_stats(study_pack: dict):
    """Display four compact study-pack metrics."""
    concepts = len(study_pack.get("key_concepts", []))
    flashcards = len(study_pack.get("flashcards", []))
    mcqs = len(study_pack.get("mcqs", []))
    exams = len(study_pack.get("exam_questions", []))

    c1, c2, c3, c4 = st.columns(4)

    with c1:
        st.metric("🧠 Concepts", concepts)

    with c2:
        st.metric("🗂️ Flashcards", flashcards)

    with c3:
        st.metric("❓ MCQs", mcqs)

    with c4:
        st.metric("📝 Exam Qs", exams)


def empty_state(title: str, message: str, icon: str = "✨"):
    """Simple reusable empty state."""
    st.markdown(f"### {icon} {title}")
    st.caption(message)
