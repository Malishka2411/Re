import streamlit as st


st.set_page_config(
    page_title="RecallAI Login Test",
    page_icon="🧠",
    layout="centered"
)


# --------------------------------------------------
# LOGIN SCREEN
# --------------------------------------------------

if not st.user.is_logged_in:

    st.title("🧠 RecallAI")

    st.subheader("Authentication Test")

    st.write(
        "Sign in with Google to test RecallAI's "
        "user authentication system."
    )

    st.divider()

    if st.button(
        "🔐 Continue with Google",
        type="primary",
        use_container_width=True
    ):
        st.login()

    st.stop()


# --------------------------------------------------
# SUCCESS SCREEN
# --------------------------------------------------

st.title("✅ Authentication Successful")

st.success(
    "Google authentication is working correctly!"
)

st.write(
    f"**Name:** {st.user.name}"
)

st.write(
    f"**Email:** {st.user.email}"
)

st.write(
    f"**User ID:** {st.user.email}"
)

st.divider()

st.info(
    "This identity will later be connected to "
    "your Supabase study history."
)

if st.button(
    "Log out",
    use_container_width=True
):
    st.logout()