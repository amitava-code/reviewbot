import subprocess
import os
from google import genai


def getDiff():
    diff= subprocess.check_output(['git', 'show'], text=True)
    return diff


client = genai.Client(api_key=os.getenv('GOOGLE_API_KEY'))


def main():
    diff = getDiff()
    prompt = f'Review the following code changes and provide
     feedback:\n\n Mandartory: provide the output in html that cna use to send in mail{diff} '
    response = client.models.generate_content(
        model='gemini-3.1-flash-lite',
        contents=prompt
    )
    print('Code Review Feedback:')
    print(response.text)


main()