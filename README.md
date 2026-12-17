# AI Internship Agent

A Python agent that finds internships for you. You type a goal in plain English, and it decides for itself which searches to run, which job descriptions to read, and which jobs to save.

It searches the live [SimplifyJobs](https://github.com/SimplifyJobs/Summer2027-Internships) list, which had more than 1,100 matching Summer 2027 postings in December 2026.

## Example

```
What should I look for? Find 3 AI internships in Seattle that don't need a master's degree

-> search_jobs(keywords=AI, location=Seattle)
-> read_job(job_number=2)
-> save_job(job_number=2, reason=...)
-> read_job(job_number=200)
-> save_job(job_number=200, reason=...)
-> read_job(job_number=551)
-> save_job(job_number=551, reason=...)
```

Each `->` line is a step the AI chose. The saved jobs go into `saved_jobs.csv`.

## How it works

1. Your goal and a list of tools are sent to Google's Gemini model.
2. The model replies with the tool it wants to use.
3. The program runs that tool and sends the result back.
4. This repeats until the model has no more tools to call, or it reaches 15 turns.

| Tool | What it does |
| --- | --- |
| `search_jobs` | Searches postings by keyword and location |
| `read_job` | Opens a job page and pulls out the description |
| `save_job` | Adds a job to `saved_jobs.csv`, skipping duplicates |

The model never runs code itself. It can only ask for these three tools, and it can't apply to jobs.

If a model is slow or returns an error, the request times out after 60 seconds and the next of three models is tried.

## Files

| File | What it does |
| --- | --- |
| `agent.py` | The agent: tools, instructions, and main loop |
| `main.py` | Downloads the postings and filters them by term, category, country, and degree |
| `score.py` | An earlier, simpler version that scores the 10 newest jobs from 1 to 10 |

## How to run

You need Python 3.10 or newer and a free [Gemini API key](https://aistudio.google.com/api-keys). These commands are for Windows PowerShell.

```
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item env.example .env
```

Put your key in `.env`, then run:

```
python agent.py
```

To search for yourself, change the student description in `INSTRUCTIONS` in `agent.py`, and in `PROFILE` in `score.py`.

## Known limits

- Some job sites block programs or need JavaScript, so those pages can't be read. The agent is told to list them for you to check by hand.
- The model can miss details. In one test it called a job open to undergraduates when the posting preferred graduate students. Always read the posting before you apply.
- It doesn't check application deadlines yet.

## Next steps

- Record deadlines and class-year requirements for each job
- Skip jobs it has already looked at
- Run on a schedule

Built by Danh Truong with help from Claude, an AI assistant.
