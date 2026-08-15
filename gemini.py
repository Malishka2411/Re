import json
import time

import streamlit as st

from google import genai
from google.genai import types

from .prompts import SYSTEM_PROMPT


# ==================================================
# MODEL CONFIGURATION
# ==================================================

MODEL_NAME = "gemini-3.6-flash"

# Reliable fallback for temporary Gemini 500/503 errors.
FALLBACK_MODEL = "gemini-3.5-flash-lite"


# ==================================================
# GEMINI CLIENT
# ==================================================

@st.cache_resource
def get_gemini_client():
    """
    Create and cache the Gemini client.
    """

    return genai.Client(
        api_key=st.secrets["GEMINI_API_KEY"]
    )


# ==================================================
# STRUCTURED STUDY PACK SCHEMA
# ==================================================

STUDY_PACK_SCHEMA = {
    "type": "object",

    "properties": {

        "summary": {
            "type": "string"
        },

        "key_concepts": {
            "type": "array",
            "items": {
                "type": "string"
            }
        },

        "flashcards": {
            "type": "array",
            "items": {
                "type": "object",

                "properties": {

                    "question": {
                        "type": "string"
                    },

                    "answer": {
                        "type": "string"
                    },

                    "difficulty": {
                        "type": "string"
                    }
                },

                "required": [
                    "question",
                    "answer",
                    "difficulty"
                ]
            }
        },

        "mcqs": {
            "type": "array",
            "items": {
                "type": "object",

                "properties": {

                    "question": {
                        "type": "string"
                    },

                    "options": {
                        "type": "array",
                        "items": {
                            "type": "string"
                        }
                    },

                    "correct_answer": {
                        "type": "string"
                    },

                    "explanation": {
                        "type": "string"
                    },

                    "difficulty": {
                        "type": "string"
                    }
                },

                "required": [
                    "question",
                    "options",
                    "correct_answer",
                    "explanation",
                    "difficulty"
                ]
            }
        },

        "exam_questions": {
            "type": "array",
            "items": {
                "type": "object",

                "properties": {

                    "question": {
                        "type": "string"
                    },

                    "marks": {
                        "type": "integer"
                    },

                    "difficulty": {
                        "type": "string"
                    }
                },

                "required": [
                    "question",
                    "marks",
                    "difficulty"
                ]
            }
        }
    },

    "required": [
        "summary",
        "key_concepts",
        "flashcards",
        "mcqs",
        "exam_questions"
    ]
}


# ==================================================
# HELPER — CHECK TRANSIENT GEMINI ERRORS
# ==================================================

def _is_transient_error(error):
    """
    Returns True when the Gemini error looks temporary
    and is worth retrying.
    """

    message = str(error).lower()

    transient_keywords = [
        "500",
        "internal",
        "503",
        "unavailable",
        "temporarily",
        "overloaded",
        "high demand",
        "resource exhausted",
        "rate limit",
        "429",
    ]

    return any(
        keyword in message
        for keyword in transient_keywords
    )


# ==================================================
# HELPER — SAFE GEMINI REQUEST
# ==================================================

def _generate_with_retry(
    client,
    *,
    model,
    contents,
    config,
    max_retries=3
):
    """
    Generate Gemini content with retry handling.

    This protects RecallAI from temporary 500/503/429
    Gemini API failures.
    """

    last_error = None

    for attempt in range(max_retries):

        try:

            return client.models.generate_content(
                model=model,
                contents=contents,
                config=config,
            )

        except Exception as error:

            last_error = error

            if not _is_transient_error(error):
                raise

            # Exponential backoff:
            #
            # attempt 1 -> 2 seconds
            # attempt 2 -> 4 seconds
            # attempt 3 -> 8 seconds

            wait_time = 2 ** (attempt + 1)

            time.sleep(wait_time)

    raise last_error


# ==================================================
# GENERATE STUDY PACK
# ==================================================

def generate_study_pack(
    notes: str,
    difficulty: str = "Medium"
):
    """
    Convert lecture notes into a structured study pack.

    Returns:
        dict containing:

        - summary
        - key_concepts
        - flashcards
        - mcqs
        - exam_questions
    """

    if not notes or not notes.strip():

        raise ValueError(
            "No lecture notes were provided."
        )

    client = get_gemini_client()

    # ----------------------------------------------
    # LIMIT EXTREMELY LARGE INPUTS
    # ----------------------------------------------

    # Prevent accidental enormous requests from
    # causing unnecessary API failures.

    MAX_NOTE_CHARACTERS = 100000

    cleaned_notes = notes.strip()

    if len(cleaned_notes) > MAX_NOTE_CHARACTERS:

        cleaned_notes = cleaned_notes[
            :MAX_NOTE_CHARACTERS
        ]

    # ----------------------------------------------
    # DYNAMIC PROMPT
    # ----------------------------------------------

    user_prompt = f"""
Create a complete study pack from the lecture notes below.

TARGET DIFFICULTY:
{difficulty}

LECTURE NOTES:
{cleaned_notes}

Generate:

1. A concise but informative summary.

2. The most important concepts.

3. Exactly 5 flashcards.

4. Exactly 5 multiple-choice questions.

5. Exactly 5 exam-oriented questions.

For exam questions, include a mixture of:

- 2-mark questions
- 5-mark questions
- 10-mark questions

Make the questions suitable for a B.Tech student.

The generated content must remain faithful to
the lecture notes.

Do not invent information that is not supported
by the supplied notes.

Return only the requested structured study pack.
"""

    # ----------------------------------------------
    # GEMINI CONFIG
    # ----------------------------------------------

    # IMPORTANT:
    #
    # Gemini 3.6 Flash currently does not require
    # the old temperature parameter.
    #
    # We intentionally DO NOT send:
    #
    # temperature=...
    #
    # This avoids compatibility problems with
    # Gemini 3.6 Flash.

    config = types.GenerateContentConfig(

        system_instruction=SYSTEM_PROMPT,

        response_mime_type="application/json",

        response_json_schema=STUDY_PACK_SCHEMA,

        max_output_tokens=5000,
    )

    # ----------------------------------------------
    # FIRST ATTEMPT
    # ----------------------------------------------

    try:

        response = _generate_with_retry(
            client,

            model=MODEL_NAME,

            contents=user_prompt,

            config=config,

            max_retries=3,
        )

    except Exception as primary_error:

        # ------------------------------------------
        # FALLBACK MODEL
        # ------------------------------------------

        if not _is_transient_error(primary_error):

            raise

        try:

            response = _generate_with_retry(
                client,

                model=FALLBACK_MODEL,

                contents=user_prompt,

                config=config,

                max_retries=2,
            )

        except Exception as fallback_error:

            raise RuntimeError(
                "Gemini is temporarily unavailable. "
                "RecallAI tried the primary model and "
                "a fallback model. Please try again "
                "in a moment."
            ) from fallback_error

    # ----------------------------------------------
    # VALIDATE RESPONSE
    # ----------------------------------------------

    if not response.text:

        raise ValueError(
            "Gemini returned an empty study pack."
        )

    # ----------------------------------------------
    # PARSE JSON
    # ----------------------------------------------

    try:

        study_pack = json.loads(
            response.text
        )

    except json.JSONDecodeError as error:

        raise ValueError(
            "Gemini returned invalid structured data."
        ) from error

    # ----------------------------------------------
    # BASIC VALIDATION
    # ----------------------------------------------

    required_keys = [
        "summary",
        "key_concepts",
        "flashcards",
        "mcqs",
        "exam_questions",
    ]

    missing_keys = [
        key
        for key in required_keys
        if key not in study_pack
    ]

    if missing_keys:

        raise ValueError(
            "Study pack is missing required fields: "
            + ", ".join(missing_keys)
        )

    return study_pack


# ==================================================
# AUDIO TRANSCRIPTION
# ==================================================

def transcribe_audio(
    audio_bytes: bytes,
    mime_type: str
):
    """
    Transcribe a recorded lecture using Gemini.
    """

    if not audio_bytes:

        raise ValueError(
            "No audio data was provided."
        )

    client = get_gemini_client()

    # ----------------------------------------------
    # TRANSCRIPTION PROMPT
    # ----------------------------------------------

    audio_prompt = """
Transcribe this student's lecture recording accurately.

You are the transcription engine for RecallAI.

Rules:

1. Return ONLY the transcript.

2. Do not summarize the lecture.

3. Do not create flashcards.

4. Do not create questions.

5. Preserve technical terminology.

6. Preserve important definitions and examples.

7. Do not add information that was not spoken.

8. Correct obvious speech-recognition mistakes
   when the intended technical term is clear
   from context.

9. Format the transcript into readable paragraphs.
"""

    # ----------------------------------------------
    # AUDIO CONTENT
    # ----------------------------------------------

    audio_contents = [

        audio_prompt,

        types.Part.from_bytes(
            data=audio_bytes,
            mime_type=mime_type
        )
    ]

    # ----------------------------------------------
    # TRANSCRIPTION CONFIG
    # ----------------------------------------------

    # Again, no temperature parameter for Gemini 3.6.

    config = types.GenerateContentConfig(

        system_instruction=SYSTEM_PROMPT,

        max_output_tokens=6000,
    )

    # ----------------------------------------------
    # PRIMARY MODEL
    # ----------------------------------------------

    try:

        response = _generate_with_retry(
            client,

            model=MODEL_NAME,

            contents=audio_contents,

            config=config,

            max_retries=3,
        )

    except Exception as primary_error:

        # ------------------------------------------
        # FALLBACK MODEL
        # ------------------------------------------

        if not _is_transient_error(primary_error):

            raise

        try:

            response = _generate_with_retry(
                client,

                model=FALLBACK_MODEL,

                contents=audio_contents,

                config=config,

                max_retries=2,
            )

        except Exception as fallback_error:

            raise RuntimeError(
                "Gemini is temporarily unavailable "
                "for audio transcription. Please "
                "try again in a moment."
            ) from fallback_error

    # ----------------------------------------------
    # VALIDATE TRANSCRIPTION
    # ----------------------------------------------

    if not response.text:

        raise ValueError(
            "Gemini returned an empty transcription."
        )

    return response.text.strip()