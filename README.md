# reviewbot

> An AI code reviewer that emails you feedback when you push to `main`.

A GitHub Actions workflow runs a Python script that sends the latest commit to Google Gemini and emails the review as an HTML message. It covers bugs, security issues and suggested improvements.

## How it works

```mermaid
flowchart LR
    A[Push to main] --> B[GitHub Actions]
    B --> C[git show]
    C --> D[Gemini]
    D --> E[HTML review]
    E --> F[Email via Gmail SMTP]
```

## Sample output

A review this bot generated for its own code and sent by email (email address redacted). It is AI-generated, so check each finding before acting on it.

<details>
<summary><b>Code Review: Security and Quality Analysis</b> (click to expand)</summary>

### Critical Security Issues

- **Hardcoded Credentials/Identity:** The script `scripts/review.py` contains a hardcoded email address (`<redacted>`). This should be moved to environment variables to prevent information leakage and improve configurability.
- **Unsafe Git Execution:** `subprocess.check_output(['git', 'show'])` executes in the environment where the workflow runs. If an attacker can influence the git history or branch names, this could potentially lead to command injection or unintended data exposure.
- **Insecure Secret Handling:** Ensure that `GOOGLE_API_KEY` and `MAIL_APP_PASSWORD` are strictly managed as GitHub Repository Secrets. The current implementation is correct in usage, but verify that no logging of the environment variables occurs in your workflow.

### Bugs & Implementation Issues

- **Git Context Limitation:** `git show` by default shows the most recent commit. In a CI/CD pipeline, the environment might be in a "detached HEAD" state or have a shallow clone (depth 1), which may result in empty or incomplete diffs. Consider using `git diff origin/main`.
- **Missing Error Handling:** There is no `try-except` block around the API call or SMTP connection. If the API rate limits or the SMTP server is down, the workflow will crash without a clean exit or notification.
- **Missing EOF newline:** Several files (`.github/workflows/python-app.yml`, `.gitignore`, `app.py`) lack a final newline character, which can cause issues with certain POSIX-compliant tools and Git diffing.

### Improvement Suggestions

- **Dependency Management:** The `requirements.txt` file contains many packages (e.g., `httpcore2`, `httpx2`) that look like non-standard or version-pinned legacy versions. Audit these to ensure they are the official packages.
- **Workflow Efficiency:** Add an `on: pull_request` trigger to the GitHub Action. Currently, it only runs on pushes to `main`, which misses the opportunity to review code before it is merged.
- **Separation of Concerns:** Separate the SMTP logic from the logic that generates the prompt. This will make the script unit-testable.
- **Python Naming Conventions:** In `app.py`, function names like `sum` and `sub` shadow built-in Python functions. Rename them to something more specific (e.g., `add_numbers`).

</details>

## Tech stack

- Python 3.11
- Google Gemini (`gemini-3.1-flash-lite`) through the `google-genai` SDK
- GitHub Actions
- Gmail SMTP over SSL

## Project structure

```
reviewbot/
├── .github/workflows/python-app.yml   # runs the review on push to main
├── scripts/review.py                  # reads the diff, calls Gemini, sends the email
├── app.py                             # sample code to try the reviewer on
└── requirements.txt
```

## Setup

### 1. Get the keys

- A Gemini API key from [Google AI Studio](https://aistudio.google.com/apikey)
- A Gmail [app password](https://myaccount.google.com/apppasswords) (requires 2-Step Verification)

### 2. Set the email address

The sender and recipient address is written directly in `scripts/review.py`. Replace it with yours in all three places: `From`, `To` and `smtp.login`.

### 3. Add repository secrets

Go to **Settings → Secrets and variables → Actions** and add:

| Secret              | Value               |
| ------------------- | ------------------- |
| `GOOGLE_API_KEY`    | Your Gemini API key |
| `MAIL_APP_PASSWORD` | Your Gmail app password |

### 4. Push

Push a commit to `main`. Progress appears in the **Actions** tab, and the review arrives by email.

## Run locally

```bash
git clone https://github.com/amitava-code/reviewbot.git
cd reviewbot

python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt

export GOOGLE_API_KEY="your-key"
export MAIL_APP_PASSWORD="your-app-password"
python scripts/review.py
```

This reviews your most recent commit and sends a real email.

## Limitations

- In GitHub Actions the checkout fetches only one commit, so `git show` returns every file in the repository instead of just the latest changes.
- Only the latest commit is reviewed, even if a push contains several.
- Large diffs are sent whole, with no size limit or chunking.
- There are no retries or error handling for the Gemini or email calls.
- The commit is sent to Google's API, so don't use this on code that must stay private or that contains secrets.