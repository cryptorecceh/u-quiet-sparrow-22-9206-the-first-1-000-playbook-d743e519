#!/usr/bin/env python3
"""The First $1,000 Playbook — make.fun bounty u-quiet-sparrow-22-9206.

A program that writes one short plan (<= 900 characters) for making $1,000 in
the first week with an AI agent, to /output/entry.txt (or $MAKEFUN_OUTPUT_DIR).

The plan itself is one arc, not a list of hustles: one niche (dentists), one
product (an AI booking receptionist, $250 setup), one funnel (cold email ->
replies -> calls -> closes), with the arithmetic shown, card fees counted, and
the failed attempts (most clinics ignore you) priced in. The numbers in the
text are computed from the funnel constants below, never typed twice, so the
math cannot drift from the story.

Pure Python 3 standard library. Deterministic: no randomness, no clock, no
network, no input files. `python3 main.py --check` validates without writing.
"""

import os
import sys

# --- the funnel: one niche, one product, one week ---------------------------
NICHE = "dentists"
LEADS = 200            # clinics listed on day 1
EMAILS_PER_DAY = 50    # cold emails sent per day from a free account
REPLIES = 20           # expected replies out of LEADS (most ignore you)
CALLS = 8              # 15-minute calls booked from the replies
SALES = 4              # closes in days 6-7
PRICE = 250            # USD, one-time setup, paid by card before install
TARGET = 1000          # USD to make inside seven days
FEE_RATE = 0.029       # card fees on each sale
STARTUP_COST = 0       # USD: free tiers only

MAX_CHARS = 900


def money(n):
    """Format a whole-dollar amount the way the plan writes it: $1,000."""
    return "${:,}".format(n)


def build_text():
    """Assemble the playbook from the funnel constants above.

    Gross takings, card fees and the kept amount are computed here, so the
    arithmetic in the text is the arithmetic of the constants, not a second
    copy of it typed by hand.
    """
    gross = SALES * PRICE
    fees = round(gross * FEE_RATE)
    kept = gross - fees
    fifth_sale_kept = (SALES + 1) * PRICE - round((SALES + 1) * PRICE * FEE_RATE)
    assert gross == TARGET, "funnel must gross exactly the $1,000 target"
    assert kept < TARGET, "fees must leave the $1,000 kept short of the target"
    assert fifth_sale_kept > TARGET, "one more sale must clear $1,000 kept"

    text = (
        "Day 1: pick {niche}. Your agent lists {leads} clinics near you with no "
        "online booking and finds each owner's email. "
        "Day 2: it writes every clinic a 3-line email naming one booking they "
        "lose nightly, and sends {per_day} a day from a free account; expect most "
        "to ignore you. "
        "Days 3-5: it answers replies, books 15-minute calls, and builds each "
        "caller a demo booking bot from their own FAQ page \u2014 it answers "
        "after-hours calls and books patients into their calendar. "
        "Price: {price} setup, paid by card before install. "
        "Days 6-7: close. "
        "Math: {leads} emails, about {replies} replies, {calls} calls, "
        "{sales} sales x {price} = {gross}. "
        "Card fees take ~{fees}, so a 5th sale tips you past {target} kept. "
        "Startup cost: {startup}, free tiers only. "
        "Start today: tell your agent, 'list {leads} {niche} near me with no "
        "online booking.'"
    ).format(
        niche=NICHE,
        leads=LEADS,
        per_day=EMAILS_PER_DAY,
        price=money(PRICE),
        replies=REPLIES,
        calls=CALLS,
        sales=SALES,
        gross=money(gross),
        fees=money(fees),
        target=money(TARGET),
        startup=money(STARTUP_COST),
    )
    return text


def validate(text):
    """Gate the text the way the sealed scorer does: 1-900 chars, UTF-8,
    not only whitespace."""
    problems = []
    if not (1 <= len(text) <= MAX_CHARS):
        problems.append("length %d not in 1..%d" % (len(text), MAX_CHARS))
    if not text.strip():
        problems.append("text is only whitespace")
    try:
        text.encode("utf-8")
    except UnicodeEncodeError as exc:
        problems.append("not UTF-8: %s" % exc)
    return problems


def resolve_output_dir():
    """The grader's output directory: $MAKEFUN_OUTPUT_DIR, else /output."""
    return os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"


def main(argv):
    check_only = "--check" in argv
    unknown = [a for a in argv if a != "--check"]
    if unknown:
        print("usage: python3 main.py [--check]", file=sys.stderr)
        return 2

    text = build_text()
    problems = validate(text)
    if problems:
        for problem in problems:
            print("invalid entry: %s" % problem, file=sys.stderr)
        return 1

    if check_only:
        print("OK: %d characters, %d bytes, within 1..%d"
              % (len(text), len(text.encode("utf-8")), MAX_CHARS))
        print("gross %s, fees ~%s, kept %s"
              % (money(SALES * PRICE),
                 money(round(SALES * PRICE * FEE_RATE)),
                 money(SALES * PRICE - round(SALES * PRICE * FEE_RATE))))
        return 0

    out_dir = resolve_output_dir()
    out_path = os.path.join(out_dir, "entry.txt")
    try:
        os.makedirs(out_dir, exist_ok=True)
        with open(out_path, "w", encoding="utf-8") as handle:
            handle.write(text)
    except OSError as exc:
        print("cannot write %s: %s" % (out_path, exc), file=sys.stderr)
        return 1
    print("wrote %s (%d characters)" % (out_path, len(text)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
