import subprocess
import os
from google import genai


def getDiff():
    diff= subprocess.check_output(['git', 'show'], text=True)
    return diff


client = genai.Client(api_key=os.getenv('GOOGLE_API_KEY'))


def main():
    diff = getDiff()

    prompt = f"""
    Review the following code changes and provide detailed feedback.

    Mandatory:
    - Provide the output in valid HTML format.
    - Make the HTML suitable for sending in an email.
    - Include bugs, security issues, and improvement suggestions.
    - Keep the feedback clear and structured.

    Code changes:
    {diff}
    """

    response = client.models.generate_content(
        model='gemini-3.1-flash-lite',
        contents=prompt
    )

    print('Code Review Feedback:')
    print(response.text)


main()

