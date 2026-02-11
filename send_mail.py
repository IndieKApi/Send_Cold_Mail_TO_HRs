import pandas as pd
import smtplib
import ssl
import time
import os
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders

# ---------------- SETTINGS ---------------- #
SENDER_EMAIL = "kapil.hedau.official@gmail.com"
APP_PASSWORD = "fgjycrlryslwhrqo"
RESUME_PATH = "sde_kapil_hedau.pdf"
EXCEL_FILE = "Test.xlsx"
DAILY_LIMIT = 1
DELAY_BETWEEN_EMAILS = 15
# ------------------------------------------ #

# Read HTML template
with open("email_template.html", "r", encoding="utf-8") as file:
    html_template = file.read()

# Load Excel
df = pd.read_excel(EXCEL_FILE)

# Progress tracking
progress_file = "progress.txt"

if os.path.exists(progress_file):
    with open(progress_file, "r") as f:
        start_index = int(f.read())
else:
    start_index = 0

end_index = min(start_index + DAILY_LIMIT, len(df))

print(f"Sending emails from index {start_index} to {end_index - 1}")

# SMTP Setup
smtp_server = "smtp.gmail.com"
port = 587
context = ssl.create_default_context()

server = smtplib.SMTP(smtp_server, port)
server.starttls(context=context)
server.login(SENDER_EMAIL, APP_PASSWORD)

for index in range(start_index, end_index):
    row = df.iloc[index]

    receiver_email = row["Email"]
    name = str(row["Name"])
    company = str(row["Company"])

    # Replace placeholders
    html_content = html_template.replace("{{name}}", name)
    html_content = html_content.replace("{{company}}", company)

    # Create message
    msg = MIMEMultipart()
    msg["From"] = SENDER_EMAIL
    msg["To"] = receiver_email
    msg["Subject"] = f"Application for Java Backend / Full Stack Role at {company}"

    # Attach HTML content
    msg.attach(MIMEText(html_content, "html"))

    # Attach Resume
    with open(RESUME_PATH, "rb") as f:
        part = MIMEBase("application", "octet-stream")
        part.set_payload(f.read())

    encoders.encode_base64(part)
    part.add_header(
        "Content-Disposition",
        f"attachment; filename={os.path.basename(RESUME_PATH)}"
    )
    msg.attach(part)

    try:
        server.sendmail(SENDER_EMAIL, receiver_email, msg.as_string())
        print(f"✅ Sent to {receiver_email}")
        time.sleep(DELAY_BETWEEN_EMAILS)

    except Exception as e:
        print(f"❌ Failed for {receiver_email} - {e}")

# Save progress
with open(progress_file, "w") as f:
    f.write(str(end_index))

server.quit()

print("🎉 Done for today!")
