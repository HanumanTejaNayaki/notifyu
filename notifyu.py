"""NotifyU: alerts you about new SBI recruitment advertisements."""
import json
import os
import re
from pathlib import Path

import requests
from bs4 import BeautifulSoup

URL = "https://sbi.bank.in/web/careers/current-openings"
SEEN_FILE = Path(__file__).with_name("seen.json")
TOKEN = os.getenv("TELEGRAM_TOKEN")
CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")


def parse(html):
    """Return {advertisement number: title} from the page."""
    text = BeautifulSoup(html, "html.parser").get_text("\n")
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    jobs, title = {}, ""
    for i, line in enumerate(lines):
        if line.upper().startswith(("RECRUITMENT", "ENGAGEMENT")):
            title = line
        if "ADVERTISEMENT NO" in line.upper():
            # the number may sit on this line or the next one
            chunk = " ".join(lines[i:i + 3])
            match = re.search(r"CRPD/[A-Z0-9 /_-]+?/\d{4}-\d{2}/\s*\d+", chunk)
            if match:
                jobs[match.group().replace(" ", "")] = title
                title = ""
    return jobs


def send(message):
    if not (TOKEN and CHAT_ID):
        print(message, "\n")
        return
    response = requests.post(
        f"https://api.telegram.org/bot{TOKEN}/sendMessage",
        data={"chat_id": CHAT_ID, "text": message},
        timeout=30,
    )
    response.raise_for_status()


def main():
    page = requests.get(URL, headers={"User-Agent": "Mozilla/5.0"}, timeout=30)
    page.raise_for_status()
    jobs = parse(page.text)
    if not jobs:
        send("NotifyU: found no jobs. The SBI page may have changed.")
        return

    if not SEEN_FILE.exists():
        # first run: remember what is already there, without many alerts
        for number, title in jobs.items():
            print(number, "-", title)
        SEEN_FILE.write_text(json.dumps(sorted(jobs)))
        send(f"NotifyU is set up. Tracking {len(jobs)} advertisements.")
        return

    seen = set(json.loads(SEEN_FILE.read_text()))
    new = [number for number in jobs if number not in seen]
    for number in new:
        send(f"New SBI notification\n{jobs[number]}\n{number}\n{URL}")
        seen.add(number)
        SEEN_FILE.write_text(json.dumps(sorted(seen)))
    print(f"Done. {len(new)} new.")


if __name__ == "__main__":
    main()