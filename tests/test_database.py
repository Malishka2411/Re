import sys
from pathlib import Path

# Allow Python to find the project-level utils package
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import streamlit as st

from utils.database import (
    get_supabase,
    get_current_user_id,
    save_study_pack_to_db,
    get_user_study_packs,
)


st.set_page_config(
    page_title="RecallAI Database Test",
    page_icon="🧠",
)

st.title("🧠 RecallAI Database Test")


# ==================================================
# AUTHENTICATION
# ==================================================

if not st.user.is_logged_in:

    st.warning("Please log in with Google.")

    if st.button("Login with Google"):
        st.login("google")

    st.stop()


st.success("Google authentication successful!")

st.write(
    f"Logged in as: **{getattr(st.user, 'name', 'User')}**"
)


# ==================================================
# SUPABASE CONNECTION
# ==================================================

try:

    supabase = get_supabase()

    st.success("✅ Supabase connection successful!")

except Exception as e:

    st.error("❌ Supabase connection failed.")
    st.exception(e)
    st.stop()


# ==================================================
# CURRENT USER
# ==================================================

try:

    user_id = get_current_user_id()

    st.write("User ID:")
    st.code(user_id)

except Exception as e:

    st.error("❌ Could not determine user ID.")
    st.exception(e)
    st.stop()


# ==================================================
# EXISTING STUDY PACKS
# ==================================================

st.divider()

st.subheader("Current Study History")

try:

    packs = get_user_study_packs()

    st.write(f"Previous study packs: **{len(packs)}**")

    if packs:

        for pack in packs:

            st.write(
                f"📚 **{pack.get('title', 'Study Pack')}**"
            )

            st.caption(
                f"Created: {pack.get('created_at')}"
            )

    else:

        st.info("No study packs have been saved yet.")

except Exception as e:

    st.error("❌ Could not read study history.")
    st.exception(e)


# ==================================================
# INSERT TEST
# ==================================================

st.divider()

st.subheader("Test Study Pack Saving")

st.write(
    "Click the button below to insert one test study pack "
    "for the currently authenticated Google user."
)


if st.button(
    "💾 Save Test Study Pack",
    use_container_width=True
):

    test_study_pack = {

        "summary": "This is a RecallAI database test.",

        "key_concepts": [
            "Database",
            "Supabase",
            "Study History"
        ],

        "flashcards": [
            {
                "question": "What is Supabase?",
                "answer": "A backend platform built around PostgreSQL.",
                "difficulty": "Easy"
            }
        ],

        "mcqs": [
            {
                "question": "Which database does Supabase use?",
                "options": [
                    "MySQL",
                    "PostgreSQL",
                    "MongoDB",
                    "SQLite"
                ],
                "correct_answer": "PostgreSQL",
                "explanation": "Supabase is built around PostgreSQL.",
                "difficulty": "Easy"
            }
        ],

        "exam_questions": [
            {
                "question": "Explain the purpose of study history in RecallAI.",
                "marks": 5,
                "difficulty": "Medium"
            }
        ]
    }


    try:

        saved = save_study_pack_to_db(
            transcript="This is a RecallAI database test transcript.",
            study_pack=test_study_pack,
            title="RecallAI Database Test",
        )

        if saved:

            st.success(
                "✅ Study pack successfully saved to Supabase!"
            )

            st.json(saved)

            st.info(
                "Now refresh the page and check Study History."
            )

        else:

            st.warning(
                "The INSERT completed but no row was returned."
            )

    except Exception as e:

        st.error("❌ Study pack INSERT failed.")
        st.exception(e)


# ==================================================
# REFRESH
# ==================================================

st.divider()

if st.button(
    "🔄 Refresh Study History",
    use_container_width=True
):

    st.rerun()