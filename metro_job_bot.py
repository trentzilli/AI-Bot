import requests
from bs4 import BeautifulSoup
import json
import time
import yagmail
import gspread
import os
from dotenv import load_dotenv
from oauth2client.service_account import ServiceAccountCredentials

# === Load Environment Variables ===
load_dotenv()
EMAIL_SENDER = os.getenv("EMAIL_SENDER")
EMAIL_PASSWORD = os.getenv("EMAIL_PASSWORD")

# === Google Sheet Setup ===
GOOGLE_SHEET_NAME = "MetroBotControl"
CREDENTIALS_FILE = "google_credentials.json"
DATA_FILE = "job_log.json"

scope = ["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/drive"]
credentials = ServiceAccountCredentials.from_json_keyfile_name(CREDENTIALS_FILE, scope)
gc = gspread.authorize(credentials)
sheet = gc.open(GOOGLE_SHEET_NAME).sheet1

def get_control_settings():
    data = sheet.get_all_records()[0]
    return {
        "bot_status": data["bot_status"].strip().upper(),
        "email": data["email_to_notify"].strip(),
        "interval": int(data["scan_interval"])
    }

def send_email(recipient, subject, body):
    yag = yagmail.SMTP(user=EMAIL_SENDER, password=EMAIL_PASSWORD)
    yag.send(to=recipient, subject=subject, contents=body)

def fetch_latest_jobs():
    url = "https://www.governmentjobs.com/careers/lametro?page=1"
    r = requests.get(url)
    soup = BeautifulSoup(r.text, "html.parser")
    jobs = soup.find_all("div", class_="job-tile")
    job_list = []

    for job in jobs[:5]:
        title_tag = job.find("a")
        title = title_tag.text.strip()
        link = "https://www.governmentjobs.com" + title_tag["href"]
        date_tag = job.find("span", class_="posting-date")
        posting_date = date_tag.text.strip() if date_tag else "Unknown"
        job_list.append({"title": title, "link": link, "date": posting_date})

    return job_list

def load_previous_jobs():
    try:
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    except:
        return []

def save_current_jobs(jobs):
    with open(DATA_FILE, "w") as f:
        json.dump(jobs, f, indent=2)

def detect_new_jobs(current, previous):
    prev_titles = {job["title"] for job in previous}
    return [job for job in current if job["title"] not in prev_titles]

if __name__ == "__main__":
    while True:
        settings = get_control_settings()
        if settings["bot_status"] != "ON":
            print("Bot is paused in control panel.")
            time.sleep(settings["interval"] * 60)
            continue

        print("Checking for new jobs...")
        current_jobs = fetch_latest_jobs()
        previous_jobs = load_previous_jobs()
        new_jobs = detect_new_jobs(current_jobs, previous_jobs)

        if new_jobs:
            print(f"Found {len(new_jobs)} new job(s). Sending email.")
            body = "\n\n".join([f"{job['title']}\n{job['link']}\nPosted: {job['date']}" for job in new_jobs])
            send_email(settings["email"], "🚨 New Metro Job Alert", body)
        else:
            print("No new jobs found.")

        save_current_jobs(current_jobs)
        time.sleep(settings["interval"] * 60)
