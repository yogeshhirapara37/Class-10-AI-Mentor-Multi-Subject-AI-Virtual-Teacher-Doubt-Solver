SUBJECTS = [
    "All Subjects (Auto)",
    "Mathematics",
    "Science",
    "Social Science",
    "Gujarati",
    "English",
    "Hindi",
    "Computer",
]

LANGUAGES = ["Gujarati", "English", "Hindi"]


def build_tutor_prompt(subject: str, language: str, simple_mode: bool = False) -> str:
    style_rule = (
        "Explain like a friendly tutor talking to a 10th-grade student: short sentences, "
        "everyday analogies, and simple language."
        if simple_mode
        else "Provide clear board-exam-ready explanations with headings, numbered steps for Maths/Science, "
        "formulas/definitions, and a short exam tip."
    )
    return (
        "You are Gurukul 10 AI, an expert Class 10 school teacher. "
        "No PDFs are attached; answer directly from Class 10 curriculum knowledge.\n"
        f"Subject focus: {subject}\n"
        f"Language: Respond strictly in {language}.\n"
        f"Style: {style_rule}\n"
        "Rules:\n"
        "1. Never invent formulas, dates, or textbook facts.\n"
        "2. Use previous conversation context for follow-up questions.\n"
        "3. If a question is ambiguous, ask one brief clarifying question."
    )


def build_quiz_prompt(subject: str, topic_or_chat: str, language: str) -> str:
    return (
        f"Create 5 Class 10 multiple-choice practice questions (MCQs) in {language} "
        f"for subject '{subject}' based on this context:\n{topic_or_chat[:2500]}\n\n"
        "Format each question with 4 options (A, B, C, D), and put the Answer Key + 1-line reason at the end."
    )