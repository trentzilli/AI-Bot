# Metro Job Bot - Hosted on Render

This bot monitors the LA Metro job site and sends email alerts when new jobs are posted.

## ✅ Google Sheet Control Panel Template
Create a Google Sheet named **MetroBotControl** with the following columns in Row 1:
- bot_status
- email_to_notify
- scan_interval

Then fill in Row 2 like this:
- ON
- your_notification_email@example.com
- 2 (number of minutes between scans)

## 🛠 Gmail App Password Setup
To allow the bot to send emails through your Gmail:
1. Go to https://myaccount.google.com/security
2. Enable **2-Step Verification** on your Google account.
3. After enabling it, go to **App Passwords**
4. Select "Mail" and "Other" -> name it "Metro Bot"
5. Copy the 16-character app password.
6. Open the `.env` file and set:
   - EMAIL_SENDER=your_gmail@gmail.com
   - EMAIL_PASSWORD=your_app_password

## 🚀 Deploy to Render
1. Push this folder to a GitHub repo.
2. Go to https://dashboard.render.com > New > Background Worker
3. Connect the GitHub repo
4. Render will auto-detect `render.yaml`
5. Upload your `google_credentials.json` file under Environment > Secrets or as a file in the repo.

That's it! Your bot will run 24/7 and can be controlled via your Google Sheet.
