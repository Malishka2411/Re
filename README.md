# 🧠 RecallAI

> AI-Powered Multimodal Study Assistant for B.Tech Students

RecallAI is an AI-powered study assistant that transforms lecture notes
and recorded lectures into structured, exam-oriented revision material.

---

## 📌 Overview

RecallAI helps students turn their learning material into personalized
study resources using Google Gemini AI.

The application accepts:

- 📝 Typed lecture notes
- 🎙️ Recorded voice notes

Gemini processes the content and generates:

- 📖 AI summaries
- 💡 Key concepts
- 🃏 Interactive flashcards
- 🧪 Multiple-choice questions
- 🎯 Exam-oriented questions

RecallAI also provides:

- Interactive flashcard learning
- AI-powered quizzes
- Quiz scoring and evaluation
- Study analytics
- Persistent Study History
- Google authentication

---

# ✨ Features

## 🎙️ Voice Notes

Record lecture content through the browser microphone.

RecallAI uses Gemini's multimodal capabilities to process the recording
and generate a readable transcript.

---

## 📝 Text-Based Study Packs

Paste lecture notes into RecallAI and generate a complete study pack.

Each study pack can contain:

- Summary
- Key concepts
- Flashcards
- MCQs
- Exam questions

---

## 🃏 Interactive Flashcards

Students can:

- Navigate between cards
- Reveal answers
- Mark cards as mastered
- Mark cards for review
- Track mastery progress
- Randomize flashcards

---

## 🧪 AI Quiz

The quiz system provides:

- One-question-at-a-time interaction
- Instant correctness feedback
- Explanations
- Score calculation
- Accuracy percentage
- Performance classification
- Quiz retakes

Quiz results are stored with the corresponding study pack.

---

## 📊 Study Dashboard

The dashboard provides:

- Study statistics
- Study-material distribution
- Flashcard mastery analytics
- Quiz performance
- Progress tracking
- Pandas-based data processing
- Streamlit visualizations

---

## 📚 Study History

Generated study packs can be stored in Supabase and retrieved later.

Students can:

- View previously generated study packs
- Open saved study material
- Review previous content
- Delete saved study packs
- Continue studying from saved material

Each study pack is associated with the authenticated Google user.

---

# 🔐 Authentication

RecallAI uses Google authentication through Streamlit's authentication
system.

Users sign in with their Google account before accessing personalized
study history.

---

# 🏗️ System Architecture

```text
                    ┌──────────────────┐
                    │     Student      │
                    └────────┬─────────┘
                             │
                    ┌────────▼─────────┐
                    │   RecallAI UI    │
                    │    Streamlit     │
                    └────────┬─────────┘
                             │
                 ┌───────────┴───────────┐
                 │                       │
          📝 Text Notes            🎙️ Voice Notes
                 │                       │
                 │                Gemini Multimodal
                 │                       │
                 └───────────┬───────────┘
                             │
                    ┌────────▼─────────┐
                    │   Google Gemini  │
                    │    AI Engine     │
                    └────────┬─────────┘
                             │
             ┌───────────────┼────────────────┐
             │               │                │
          Summary        Concepts        Flashcards
             │               │                │
             └───────────────┼────────────────┘
                             │
                    ┌────────▼─────────┐
                    │   MCQs / Exams   │
                    └────────┬─────────┘
                             │
              ┌──────────────┼──────────────┐
              │              │              │
         Flashcards        Quiz         Analytics
              │              │              │
              └──────────────┼──────────────┘
                             │
                    ┌────────▼─────────┐
                    │    Supabase      │
                    │  Study History   │
                    └──────────────────┘

🧩 Technology Stack                 

| Component            | Technology                              |
| -------------------- | --------------------------------------- |
| Frontend             | Streamlit                               |
| Programming Language | Python                                  |
| AI Model             | Google Gemini                           |
| Audio Processing     | Gemini Multimodal AI                    |
| Database             | Supabase                                |
| Authentication       | Google OAuth / Streamlit Authentication |
| Data Processing      | Pandas                                  |
| Visualization        | Streamlit Charts                        |
| State Management     | Streamlit Session State                 |
| Version Control      | Git + GitHub                            |
| Deployment           | Streamlit Community Cloud               |


📂 Project Structure

RecallAI/
│
├── app.py
├── README.md
├── requirements.txt
├── .gitignore
│
├── .streamlit/
│   └── secrets.toml
│
├── ui/
│   ├── __init__.py
│   ├── components.py
│   ├── cards.py
│   └── theme.py
│
├── utils/
│   ├── __init__.py
│   ├── database.py
│   ├── gemini.py
│   └── prompts.py
│
├── assets/
│   └── ...
│
└── data/
    └── ...



🔄 Data Flow

User
  ↓
Google Authentication
  ↓
RecallAI
  ↓
Text / Audio Input
  ↓
Gemini AI Processing
  ↓
Structured Study Pack
  ↓
┌───────────────┬──────────────┬──────────────┐
│ Summary       │ Concepts     │ Flashcards   │
├───────────────┼──────────────┼──────────────┤
│ MCQs          │ Exam Qs      │ Quiz         │
└───────────────┴──────────────┴──────────────┘
  ↓
Interactive Learning
  ↓
Study Analytics
  ↓
Supabase Study History

🧠 AI Prompt Architecture
RecallAI does not use Gemini as a generic chatbot.
The AI receives:

System instructions
User lecture content
Requested difficulty
Task-specific generation instructions
The generated output follows a structured format containing:
summary
key_concepts
flashcards
mcqs
exam_questions
This allows the Streamlit application to reliably process Gemini's output
and present it through the different learning modules.
⚙️ Local Setup
1. Clone the repository
git clone YOUR_GITHUB_REPOSITORY_URL
2. Enter the project
cd RecallAI
3. Create a virtual environment
python -m venv .venv
4. Activate the environment
macOS / Linux
source .venv/bin/activate
Windows
.venv\Scripts\activate
5. Install dependencies
pip install -r requirements.txt
🔑 Configuration
Create:
.streamlit/secrets.toml
Add the required API, Supabase, and authentication configuration.
Example:

GEMINI_API_KEY = "YOUR_GEMINI_API_KEY"

SUPABASE_URL = "YOUR_SUPABASE_URL"
SUPABASE_SERVICE_KEY = "YOUR_SUPABASE_SECRET_KEY"
Google authentication credentials should also be configured according
to the Streamlit authentication configuration used by the application.
Never commit .streamlit/secrets.toml to GitHub.
▶️ Run RecallAI
Activate the virtual environment and run:
streamlit run app.py
The application will open locally at:
http://localhost:8501
🔐 Security
API keys and database credentials are never stored directly in the
application source code.
Secrets are stored through:

.streamlit/secrets.toml
The secrets file should be excluded from Git using .gitignore.
The Supabase service/secret key must remain private and should never be
exposed in client-side code or committed to a public repository.

For cloud deployment, configure secrets using the deployment platform's
secret-management system.

🎯 Capstone Objectives
RecallAI demonstrates:
Streamlit UI development
Python application architecture
Gemini API integration
Prompt engineering
Multimodal AI
Audio processing
Structured AI outputs
Google authentication
Supabase database integration
Session-state management
Interactive learning systems
Data visualization
Pandas data processing
Git version control
Cloud deployment
🚀 Future Enhancements
Possible future improvements include:
Personalized learning recommendations
Spaced-repetition scheduling
More advanced analytics
PDF/document ingestion
Subject-wise study organization
Learning streaks
Adaptive quizzes
Mobile-friendly improvements
👩‍💻 Project
RecallAI
AI-Powered Multimodal Study Assistant for B.Tech Students

