import streamlit as st
from google import genai


# Get API key from Streamlit secrets
api_key = st.secrets["GEMINI_API_KEY"]

# Create Gemini client
client = genai.Client(api_key=api_key)

# Test Gemini
response = client.models.generate_content(
    model="gemini-3.6-flash",
    contents="Say hello to RecallAI in one short sentence."
)

print("\nGemini response:")
print(response.text)