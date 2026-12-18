import os
import threading
import requests


def _email(msg):
    key = os.environ.get("RESEND_API_KEY")
    to = os.environ.get("ALERT_EMAILS")
    sender = os.environ.get("ALERT_FROM", "onboarding@resend.dev")
    if not (key and to):
        print("[notify] THIEU RESEND_API_KEY hoac ALERT_EMAILS")
        return
    r = requests.post(
        "https://api.resend.com/emails",
        headers={"Authorization": f"Bearer {key}"},
        json={
            "from": f"OEE <{sender}>",
            "to": [x.strip() for x in to.split(",") if x.strip()],
            "subject": "Cảnh báo OEE / OEE警报",
            "text": msg,
        },
        timeout=10,
    )
    print(f"[notify] Resend tra ve {r.status_code}: {r.text[:200]}")
    r.raise_for_status()


CHANNELS = [_email]


def notify(msg):
    def run():
        for ch in CHANNELS:
            try:
                ch(msg)
            except Exception as e:
                print(f"[notify] {ch.__name__} lỗi: {e}")
    threading.Thread(target=run, daemon=True).start()