"""NotifyU: alerts you about new IBPS recruitment notifications."""
import json
import subprocess
from pathlib import Path
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

from notifyu import send

URL = "https://www.ibps.in/index.php/crp-updates/"
SEEN_FILE = Path(__file__).with_name("seen_ibps.json")


def parse(html):
    """Return {link: title} for recruitment notifications."""
    jobs = {}
    for a in BeautifulSoup(html, "html.parser").find_all("a", href=True):
        title = " ".join(a.get_text(" ").split())
        if "notification for" in title.lower():
            jobs[urljoin(URL, a["href"])] = title
    return jobs


def main():
    try:
        page = subprocess.run(
                        ["curl.exe", "-sS", "-L", "-f", "--max-time", "30", "--retry", "4", "--retry-delay", "10", "--retry-all-errors", URL],
            capture_output=True,
            check=True,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )
    except subprocess.CalledProcessError as error:
        send(f"NotifyU: could not open the IBPS page. {error.stderr.decode(errors='replace')}")
        return

    jobs = parse(page.stdout)
    if not jobs:
        send("NotifyU: found nothing on IBPS. The page may have changed.")
        return

    if not SEEN_FILE.exists():
        for title in jobs.values():
            print(title)
        send(f"NotifyU is now tracking IBPS ({len(jobs)} notifications).")
        SEEN_FILE.write_text(json.dumps(sorted(jobs)))
        return

    seen = set(json.loads(SEEN_FILE.read_text()))
    new = [link for link in jobs if link not in seen]
    for link in new:
        send(f"New IBPS notification\n{jobs[link]}\n{link}")
        seen.add(link)
        SEEN_FILE.write_text(json.dumps(sorted(seen)))
    print(f"Done. {len(new)} new.")


if __name__ == "__main__":
    main()
