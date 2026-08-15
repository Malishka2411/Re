import streamlit as st


def apply_theme():
    """Apply RecallAI's UI theme without changing application logic."""
    st.markdown(
        """
        <style>
        /* =========================================================
           RecallAI UI V1
           Presentation only — no application/database logic here.
           ========================================================= */

        .main {
            padding-top: 1rem;
        }

        #MainMenu,
        footer {
            visibility: hidden;
        }

        /* ---------- Hero ---------- */

        .hero-card {
            padding: 2.25rem 2.4rem;
            border-radius: 24px;
            margin-bottom: 1.5rem;
            border: 1px solid rgba(130, 110, 255, 0.28);
            background:
                radial-gradient(circle at 90% 10%,
                    rgba(120, 105, 255, 0.18),
                    transparent 35%),
                linear-gradient(
                    135deg,
                    rgba(100, 90, 180, 0.14),
                    rgba(30, 30, 45, 0.08)
                );
            box-shadow: 0 12px 35px rgba(0, 0, 0, 0.12);
        }

        .hero-title {
            font-size: 3rem;
            font-weight: 800;
            letter-spacing: -0.04em;
            margin-bottom: 0.5rem;
        }

        .hero-subtitle {
            font-size: 1.12rem;
            opacity: 0.72;
            line-height: 1.65;
            max-width: 850px;
        }

        /* ---------- Feature cards ---------- */

        .feature-card {
            padding: 1.5rem;
            border-radius: 20px;
            border: 1px solid rgba(128, 128, 128, 0.18);
            min-height: 175px;
            background:
                linear-gradient(
                    145deg,
                    rgba(128, 128, 128, 0.075),
                    rgba(128, 128, 128, 0.025)
                );
            box-shadow: 0 8px 24px rgba(0, 0, 0, 0.06);
            transition: transform 0.2s ease;
        }

        .feature-icon {
            font-size: 2.15rem;
        }

        .feature-title {
            font-size: 1.12rem;
            font-weight: 750;
            margin-top: 0.65rem;
        }

        .feature-text {
            opacity: 0.68;
            line-height: 1.55;
            margin-top: 0.35rem;
        }

        /* ---------- Section titles ---------- */

        .section-title {
            font-size: 1.6rem;
            font-weight: 750;
            margin-top: 1.5rem;
            margin-bottom: 1rem;
            letter-spacing: -0.02em;
        }

        /* ---------- Flashcards ---------- */

        .flashcard {
            padding: 3rem 2rem;
            border-radius: 24px;
            border: 1px solid rgba(130, 110, 255, 0.24);
            text-align: center;
            min-height: 260px;
            display: flex;
            flex-direction: column;
            justify-content: center;
            background:
                radial-gradient(circle at 50% 0%,
                    rgba(120, 105, 255, 0.12),
                    transparent 45%),
                rgba(128, 128, 128, 0.045);
            box-shadow: 0 10px 30px rgba(0, 0, 0, 0.08);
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

        /* ---------- Transcript ---------- */

        .transcript-box {
            padding: 1.2rem;
            border-radius: 16px;
            border: 1px solid rgba(128, 128, 128, 0.22);
            line-height: 1.7;
            background: rgba(128, 128, 128, 0.035);
        }

        /* ---------- Status ---------- */

        .status-pill {
            display: inline-block;
            padding: 0.35rem 0.8rem;
            border-radius: 999px;
            font-size: 0.8rem;
            font-weight: 600;
            border: 1px solid rgba(128, 128, 128, 0.3);
        }

        /* ---------- Streamlit controls ---------- */

        div.stButton > button {
            border-radius: 12px;
            font-weight: 650;
            min-height: 2.65rem;
        }

        div[data-testid="stMetric"] {
            border: 1px solid rgba(128, 128, 128, 0.16);
            border-radius: 16px;
            padding: 0.85rem 1rem;
            background: rgba(128, 128, 128, 0.035);
        }

        div[data-testid="stExpander"] {
            border-radius: 14px;
        }

        div[data-testid="stTextArea"] textarea,
        div[data-testid="stTextInput"] input {
            border-radius: 12px;
        }

        /* ---------- Sidebar ---------- */

        section[data-testid="stSidebar"] {
            border-right: 1px solid rgba(128, 128, 128, 0.12);
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
