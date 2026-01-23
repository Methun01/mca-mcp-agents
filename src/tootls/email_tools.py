import smtplib
import imaplib
import email
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import os
from dotenv import load_dotenv

# Load credentials from .env file
load_dotenv()
EMAIL_USER = os.getenv('GMAIL_USER')
EMAIL_PASS = os.getenv('GMAIL_PASSWORD')

def send_email_tool(to_email, subject, body):
    """
    Sends an email using Gmail SMTP.
    """
    try:
        # 1. Setup the message
        msg = MIMEMultipart()
        msg['From'] = EMAIL_USER
        msg['To'] = to_email
        msg['Subject'] = subject
        msg.attach(MIMEText(body, 'plain'))

        # 2. Connect to Gmail Server
        # 587 is the secure port for TLS
        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()
        
        # 3. Login and Send
        server.login(EMAIL_USER, EMAIL_PASS)
        server.send_message(msg)
        server.quit()
        
        return f"Success! Email sent to {to_email}"

    except Exception as e:
        return f"Error sending email: {str(e)}"

def read_inbox_tool(limit=3):
    """
    Reads the last 'limit' emails from the inbox.
    """
    try:
        # 1. Connect to Gmail IMAP
        mail = imaplib.IMAP4_SSL("imap.gmail.com")
        mail.login(EMAIL_USER, EMAIL_PASS)
        mail.select("inbox")

        # 2. Search for all emails
        status, messages = mail.search(None, "ALL")
        email_ids = messages[0].split()

        # 3. Get the latest ones
        latest_emails = email_ids[-limit:]
        
        results = []
        for e_id in reversed(latest_emails):
            _, msg_data = mail.fetch(e_id, "(RFC822)")
            for response_part in msg_data:
                if isinstance(response_part, tuple):
                    msg = email.message_from_bytes(response_part[1])
                    subject = msg["subject"]
                    sender = msg["from"]
                    results.append(f"📩 From: {sender} | Subject: {subject}")
        
        mail.logout()
        if not results:
            return "Inbox is empty."
        return "\n".join(results)

    except Exception as e:
        return f"Error reading inbox: {str(e)}"

# --- Manual Test Block ---
if __name__ == "__main__":
    print("Testing Email Tools...")
    
    # Test 1: Send an email to YOURSELF
    print("...Sending test email...")
    # Change this email to your PERSONAL email to see if it arrives
    print(send_email_tool(EMAIL_USER, "Test from Python", "Hello! If you read this, the tool works."))

    # Test 2: Read Inbox
    print("...Reading inbox...")
    print(read_inbox_tool())