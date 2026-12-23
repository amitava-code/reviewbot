import subprocess
import os
from google import genai
import smtplib
from email.message import EmailMessage


def getDiff():
    diff= subprocess.check_output(['git', 'show'], text=True)
    return diff


client = genai.Client(api_key=os.getenv('GOOGLE_API_KEY'))


def send_email(html_content):
    msg= EmailMessage()
    msg('Subject') = 'Code Review Feedback'
    msg('From') = '1968keyabiswas@gmail.com'
    msg('To') = '1968keyabiswas@gmail.com'
    msg.set_content('Please find the code review feedback below')
    msg.add_alternative(html_content, subtype='html')

    with smtplib.SMTP_SSL('smtp.gamil.com', 465) as smtp:
        smtp.login('1968keyabiswas@gmail.com', os.getenv('MAIL_APP_PASSWORD'))
        smtp.send_message(msg)

    return 'Email sent successfully'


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

    html = response.text
    send_email(html)




main()

