from dotenv import load_dotenv
from google import genai
from pydantic import BaseModel

from main import get_postings

MODELS = ["gemini-3.1-flash-lite", "gemini-3.8-flash", "gemini-3.5-flash"]
HOW_MANY = 10

PROFILE = """
Computer Science junior, graduating June 2028.
Looking for a Summer 2027 internship, anywhere in the US.
Knows C++ and SQL, learning Python.
Most interested in AI.
Most interested in AI. Data and SQL roles are also a good fit.
"""


class Score(BaseModel):
    number: int
    score: int
    reason: str


class ScoreList(BaseModel):
    scores: list[Score]


def build_prompt(jobs):
    lines = []
    for number, job in enumerate(jobs, start=1):
        locations = ", ".join(job["locations"])
        lines.append(f"{number}. {job['title']} at {job['company_name']} ({locations})")

    return f"""Score how well each internship fits this student.

Student:
{PROFILE}
Internships:
{chr(10).join(lines)}

Give every internship a score from 1 (bad fit) to 10 (great fit)
and a reason of 15 words or less. Use the full range of scores.
You only see the title, company, and location, so do not invent
job requirements."""


def ask_gemini(client, prompt):
    for model in MODELS:
        print(f"Asking {model}...")
        try:
            interaction = client.interactions.create(
                model=model,
                input=prompt,
                response_format={
                    "type": "text",
                    "mime_type": "application/json",
                    "schema": ScoreList.model_json_schema(),
                },
                generation_config={"thinking_level": "low"},
                timeout=60,
            )
            return ScoreList.model_validate_json(interaction.output_text)
        except Exception as error:
            print(f"  Didn't work: {type(error).__name__}: {str(error)[:150]}")

    raise SystemExit("No model answered. Wait a few minutes and try again.")


def score_jobs(client, jobs):
    result = ask_gemini(client, build_prompt(jobs))

    scored = []
    for item in result.scores:
        if 1 <= item.number <= len(jobs):
            scored.append((item, jobs[item.number - 1]))

    scored.sort(key=lambda pair: pair[0].score, reverse=True)
    return scored


if __name__ == "__main__":
    load_dotenv()
    client = genai.Client()

    print("Downloading postings...")
    postings = get_postings()
    print(f"Found {len(postings)}. Scoring the newest {HOW_MANY}...\n")

    for item, job in score_jobs(client, postings[:HOW_MANY]):
        print(f"\n{item.score}/10 | {job['company_name']} | {job['title']}")
        print(f"  {item.reason}")
        print(f"  {job['url']}")