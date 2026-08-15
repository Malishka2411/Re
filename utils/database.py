import streamlit as st
from supabase import create_client, Client


# ============================================================
# SUPABASE CONNECTION
# ============================================================

@st.cache_resource
def get_supabase() -> Client:
    """
    Create and cache the server-side Supabase client.
    """

    url = st.secrets["SUPABASE_URL"]
    key = st.secrets["SUPABASE_SERVICE_KEY"]

    if not url:
        raise RuntimeError("SUPABASE_URL is missing.")

    if not key:
        raise RuntimeError(
            "SUPABASE_SERVICE_KEY is missing."
        )

    return create_client(url, key)


# ============================================================
# CURRENT USER
# ============================================================

def get_current_user_id() -> str:
    """
    Return the authenticated Google user's email/sub.

    The email is preferred because your study_packs table
    stores user_id as TEXT.
    """

    if not st.user.is_logged_in:
        raise RuntimeError(
            "User is not authenticated."
        )

    user_id = getattr(
        st.user,
        "email",
        None
    )

    if not user_id:
        user_id = getattr(
            st.user,
            "sub",
            None
        )

    if not user_id:
        raise RuntimeError(
            "Could not determine the authenticated user ID."
        )

    return str(user_id)


# ============================================================
# SAVE STUDY PACK
# ============================================================

def save_study_pack_to_db(
    transcript: str,
    study_pack: dict,
    title: str = "Study Pack",
):
    """
    Save a study pack to Supabase.

    Returns:
        The newly inserted study_packs row as a dictionary.
    """

    supabase = get_supabase()
    user_id = get_current_user_id()

    final_title = (
        title.strip()
        if title
        else "Study Pack"
    )

    payload = {
        "user_id": user_id,
        "title": final_title,
        "source_type": "text",
        "transcript": transcript or "",
        "study_pack": study_pack,
        "quiz_score": 0,
        "quiz_total": len(
            study_pack.get("mcqs", [])
        ),
    }

    response = (
        supabase
        .table("study_packs")
        .insert(payload)
        .select(
            "id,"
            "user_id,"
            "title,"
            "source_type,"
            "notes,"
            "transcript,"
            "study_pack,"
            "quiz_score,"
            "quiz_total,"
            "created_at"
        )
        .execute()
    )

    if not response.data:
        raise RuntimeError(
            "Supabase INSERT succeeded, but no "
            "saved study pack was returned."
        )

    return response.data[0]


# ============================================================
# GET ALL STUDY PACKS FOR CURRENT USER
# ============================================================

def get_user_study_packs():
    """
    Return all saved study packs belonging to
    the currently authenticated user.

    Newest study packs are returned first.
    """

    supabase = get_supabase()
    user_id = get_current_user_id()

    response = (
        supabase
        .table("study_packs")
        .select(
            "id,"
            "user_id,"
            "title,"
            "source_type,"
            "notes,"
            "transcript,"
            "study_pack,"
            "quiz_score,"
            "quiz_total,"
            "created_at"
        )
        .eq(
            "user_id",
            user_id
        )
        .order(
            "created_at",
            desc=True
        )
        .execute()
    )

    return response.data or []


# ============================================================
# GET ONE STUDY PACK
# ============================================================

def get_study_pack_by_id(
    record_id
):
    """
    Load one study pack belonging to the
    currently authenticated user.
    """

    if not record_id:
        return None

    supabase = get_supabase()
    user_id = get_current_user_id()

    response = (
        supabase
        .table("study_packs")
        .select(
            "id,"
            "user_id,"
            "title,"
            "source_type,"
            "notes,"
            "transcript,"
            "study_pack,"
            "quiz_score,"
            "quiz_total,"
            "created_at"
        )
        .eq(
            "id",
            record_id
        )
        .eq(
            "user_id",
            user_id
        )
        .limit(1)
        .execute()
    )

    if not response.data:
        return None

    return response.data[0]


# ============================================================
# DELETE STUDY PACK
# ============================================================

def delete_study_pack(
    record_id
) -> bool:
    """
    Delete one study pack belonging to
    the currently authenticated user.
    """

    if not record_id:
        return False

    supabase = get_supabase()
    user_id = get_current_user_id()

    response = (
        supabase
        .table("study_packs")
        .delete()
        .eq(
            "id",
            record_id
        )
        .eq(
            "user_id",
            user_id
        )
        .execute()
    )

    return True


# ============================================================
# UPDATE QUIZ RESULT
# ============================================================

def update_quiz_result(
    record_id,
    score: int,
    total: int,
):
    """
    Save the latest quiz result for a study pack.
    """

    if not record_id:
        return None

    supabase = get_supabase()
    user_id = get_current_user_id()

    response = (
        supabase
        .table("study_packs")
        .update(
            {
                "quiz_score": int(score),
                "quiz_total": int(total),
            }
        )
        .eq(
            "id",
            record_id
        )
        .eq(
            "user_id",
            user_id
        )
        .select(
            "id,"
            "user_id,"
            "quiz_score,"
            "quiz_total"
        )
        .execute()
    )

    if not response.data:
        return None

    return response.data[0]