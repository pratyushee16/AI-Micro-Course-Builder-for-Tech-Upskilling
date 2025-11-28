"""
AI Micro-Course Builder for Tech Upskilling
-------------------------------------------
This script automates the creation of a micro-course using GPT-4:

1. Generate course outline (modules + lessons).
2. Create fully structured lessons with:
       - Learning objectives
       - Explanatory content
       - Examples
       - Summary points
3. Generate quizzes for each lesson.
4. Format content into Canva-ready blocks.
5. Iterate revision using simulated learner feedback (5–7 learners).

Requirements:
    pip install openai python-dotenv

Set OPENAI_API_KEY in .env file.
"""

import os
import json
from typing import List, Dict
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI()

MODEL = "gpt-4o-mini"
CANVA_BLOCK_WORD_LIMIT = 60


# ------------------------ GPT HELPERS ------------------------ #
def gpt(system: str, user: str) -> str:
    """Small helper for making GPT requests."""
    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
        temperature=0.6,
    )
    return response.choices[0].message.content.strip()


# ------------------------ STAGE 1: COURSE OUTLINE ------------------------ #
def generate_outline(course_title: str) -> Dict:
    system = "You design structured micro-courses for beginners."
    user = (
        f"Create a micro-course outline titled: '{course_title}'.\n"
        "Produce 10–12 short lessons grouped into 3–4 modules.\n"
        "For each lesson, list a one-sentence description."
    )
    outline = gpt(system, user)
    return {"course_title": course_title, "outline": outline}


# ------------------------ STAGE 2: LESSON GENERATION ------------------------ #
def generate_lesson(lesson_title: str, description: str) -> Dict:
    system = "You create beginner-friendly structured lessons."
    user = (
        f"Lesson Title: {lesson_title}\n"
        f"Description: {description}\n\n"
        "Create a structured lesson with:\n"
        "1. Learning objectives (3–5 bullet points)\n"
        "2. Lesson explanation (250–300 words)\n"
        "3. Real-world example\n"
        "4. Summary (3–4 bullet points)"
    )
    content = gpt(system, user)

    quiz = generate_quiz(lesson_title, content)

    return {
        "lesson_title": lesson_title,
        "description": description,
        "content": content,
        "quiz": quiz,
    }


# ------------------------ STAGE 3: QUIZ GENERATION ------------------------ #
def generate_quiz(lesson_title: str, lesson_content: str) -> List[Dict]:
    system = "You create short comprehension quizzes for micro-courses."
    user = (
        f"Create a 4-question MCQ quiz for the lesson '{lesson_title}'.\n"
        "Each question must have:\n"
        "- 4 answer options\n"
        "- One correct answer marked clearly\n\n"
        f"Lesson Content:\n{lesson_content}"
    )
    return gpt(system, user)


# ------------------------ STAGE 4: CANVA-FRIENDLY FORMATTING ------------------------ #
def canva_blocks(text: str) -> List[str]:
    """Split text into small blocks for Canva (max ~60 words)."""
    words = text.split()
    blocks, buff = [], []

    for w in words:
        buff.append(w)
        if len(buff) >= CANVA_BLOCK_WORD_LIMIT:
            blocks.append(" ".join(buff))
            buff = []

    if buff:
        blocks.append(" ".join(buff))

    return blocks


# ------------------------ STAGE 5: FEEDBACK ITERATION ------------------------ #
def apply_feedback(lesson_title: str, content: str) -> str:
    """Simulates feedback from 5–7 sample learners, then applies improvements."""
    system = (
        "You analyze student feedback and refine lessons for clarity, "
        "better pacing, and more intuitive explanations."
    )

    # simulate learner comments
    simulated_feedback = [
        "Some parts felt too fast, maybe simplify key terms.",
        "More examples would help beginners.",
        "Break down explanations into shorter steps.",
        "Improve transitions between paragraphs.",
        "Add more clarity to the summary.",
        "Make learning objectives slightly more specific.",
    ]

    feedback_text = "\n".join(f"- {f}" for f in simulated_feedback)

    user = (
        f"Lesson Title: {lesson_title}\n"
        f"Original Content:\n{content}\n\n"
        "Feedback from 5–7 learners:\n"
        f"{feedback_text}\n\n"
        "Revise the lesson to improve clarity, pacing, and explanations.\n"
        "Keep overall meaning intact."
    )

    revised = gpt(system, user)
    return revised


# ------------------------ MAIN PIPELINE ------------------------ #
def build_course(title: str):
    print(f"\n=== Building Micro-Course: {title} ===\n")

    course = generate_outline(title)
    print("Generated outline.\n")

    lessons_output = []

    # Simple parse: assume lessons appear as numbered items
    outline_text = course["outline"].split("\n")
    parsed_lessons = []

    for line in outline_text:
        if "." in line[:4]:  # detect "1. Lesson Title"
            parts = line.split(". ", 1)
            if len(parts) == 2:
                parsed_lessons.append(parts[1])

    # fallback in case GPT format varies
    if len(parsed_lessons) < 8:
        parsed_lessons = [
            f"Lesson {i+1}" for i in range(10)
        ]

    print(f"Generating {len(parsed_lessons)} lessons...\n")

    for lesson in parsed_lessons:
        lesson_data = generate_lesson(lesson, "Introductory explanation.")
        revised = apply_feedback(lesson, lesson_data["content"])
        lesson_data["content_revised"] = revised
        lesson_data["canva_blocks"] = canva_blocks(revised)
        lessons_output.append(lesson_data)
        print(f"Completed: {lesson}")

    output = {
        "course_title": title,
        "lessons": lessons_output,
    }

    with open("micro_course_output.json", "w", encoding="utf-8") as f:
        json.dump(output, f, indent=2)

    print("\nCourse successfully generated: micro_course_output.json")


# ------------------------ ENTRY POINT ------------------------ #
if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--title", type=str, default="AI for Beginners")
    args = parser.parse_args()

    build_course(args.title)
