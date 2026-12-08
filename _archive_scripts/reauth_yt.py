from google_auth_oauthlib.flow import InstalledAppFlow

SCOPES = [
    "https://www.googleapis.com/auth/youtube.upload",
    "https://www.googleapis.com/auth/youtube.readonly"
]
flow = InstalledAppFlow.from_client_secrets_file(r"C:\ShortsAgent\client_secrets.json", SCOPES)
creds = flow.run_local_server(port=0)
with open(r"C:\ShortsAgent\token.json", "w", encoding="utf-8") as f:
    f.write(creds.to_json())
print("BERHASIL: token.json diperbarui dengan izin baca analitik!")
