### SETUP

1. Go to Google Cloud Console → APIs & Services → Credentials.
2. Create an OAuth Client ID with application type **Desktop app**.
3. Download the JSON and save it as `credentials.json` (this file is **ignored** in git).
4. Copy `credentials.sample.json` as a template if you need to regenerate.
5. On first run, the script will open a browser window asking for permission. It will then save `token.pickle` (also ignored by git).