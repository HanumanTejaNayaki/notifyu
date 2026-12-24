# notifyu
it automatically revise tall the bank wesites and sends us messages directly if there is any new notifications gets released

# NotifyU

A Python bot that checks SBI and IBPS recruitment pages daily
and sends Telegram alerts for new notifications.

## Tech
Python, Requests, BeautifulSoup, Telegram Bot API, Windows Task Scheduler

## Setup
1. pip install requests beautifulsoup4
2. Set TELEGRAM_TOKEN and TELEGRAM_CHAT_ID as environment variables
3. python notifyu.py and python ibps.py (ibps.py needs curl)

## Limitations
IBPS clerk and RRB notifications may be missed.
No eligibility or last-date checks yet.
