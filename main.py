#!/usr/bin/env python3
"""The Printer Excuse Open -- entry program.

Writes one line to /output/entry.txt: the funniest excuse for why the
printer never works exactly when you need it most.

Approach: a bank of original candidate lines, each scored deterministically
against the judge's five published criteria, in the judge's own order:

  1. a one-line excuse for the printer failing at the worst possible moment
  2. earns a real laugh (surprise / sharp observation, not a groan or pun)
  3. works as one spoken line, no setup, no second beat, no explanation
  4. sounds fresh (nothing borrowed from the stock paper-jam / toner /
     error-code lines everyone has heard)
  5. sounds like something an actual person would blurt out at the machine

Plus a small specificity bonus for a concrete named detail (a boarding pass,
a contract, a shopping list): the sharper the detail, the bigger the laugh.
The highest-scoring line wins; ties break toward the shorter line.
Stdlib only, deterministic, no network, no input files.
"""

import os
import re

# --- candidate bank: original lines, written for this entry -----------------

CANDIDATES = [
    "It printed my boarding pass fine yesterday; today, with the contract due in an hour, it just blinks at me like I've insulted it.",
    "The printer waited all week, then chose the morning the contract was due to retire on the spot.",
    "It printed everything except the one page I need, then died out of spite.",
    "The printer saw my deadline, printed one blank page, and walked off the job.",
    "It's been perfect for a month; it was clearly saving this for the day the client walks in.",
    "My printer only works when nothing is due; the moment something matters, it develops feelings.",
    "The printer isn't broken, it's just refusing to work under pressure, unlike the rest of us.",
    "It printed the draft, the test page, and my shopping list, then went silent on the actual contract.",
    "The printer heard the deadline, sighed, and decided today was a great day to become a paperweight.",
    "Of course it stopped now, it's been fine all year and it knows exactly when the meeting starts.",
]

# --- deterministic rubric, criterion by criterion ---------------------------

URGENCY = ("deadline", "due", "contract", "meeting", "client",
           "in an hour", "morning", "today", "need", "matters", "pressure")
FAILURE = ("blink", "died", "die", "silent", "retir", "stopped",
           "walked off", "broken", "refus", "paperweight", "saving",
           "feelings")
TWIST = ("insulted", "spite", "walked off", "retir", "feelings",
         "sigh", "paperweight")
CONTRAST = (";", "but", "yesterday", "fine")
EXPLAINING = ("because", "which means", "and then", "so basically")
STOCK = re.compile(
    r"\b(jam|jammed|toner|ink|error code|out of paper|"
    r"pc load letter|low ink|paper tray)\b")
VOICE = ("my ", " i ", "i've", "of course")
SPECIFIC = ("boarding pass", "contract", "shopping list", "test page",
            "draft")


def score(line):
    """Return (total, breakdown) for one candidate line."""
    text = line.lower()
    # 1. worst-moment excuse: urgency AND printer failure
    urgency = any(w in text for w in URGENCY)
    failure = any(w in text for w in FAILURE)
    c1 = 2 if (urgency and failure) else (1 if (urgency or failure) else 0)
    # 2. real laugh: a surprise twist, else a sharp contrast
    c2 = 2 if any(w in text for w in TWIST) else (
        1 if any(w in text for w in CONTRAST) else 0)
    # 3. one spoken line: short, no explaining after the punchline
    c3 = 0 if any(w in text for w in EXPLAINING) else (
        2 if len(line) <= 140 else 1)
    # 4. fresh: no stock printer-joke words
    c4 = 0 if STOCK.search(text) else 2
    # 5. human voice: first person / blurted phrasing
    c5 = 2 if any(w in text for w in VOICE) else 1
    # specificity bonus: a concrete named detail
    spec = 1 if any(w in text for w in SPECIFIC) else 0
    total = c1 + c2 + c3 + c4 + c5 + spec
    return total, (c1, c2, c3, c4, c5, spec)


def pick(candidates):
    """Highest total wins; ties break toward the bigger laugh (c2),
    then toward the shorter line."""
    scored = [(score(line), line) for line in candidates]
    scored.sort(key=lambda item: (-item[0][0], -item[0][1][1], len(item[1])))
    return scored[0][1], scored


def main():
    winner, scored = pick(CANDIDATES)
    for (total, breakdown), line in scored:
        print(f"{total:2d} {breakdown}  {line}")
    print(f"WINNER ({len(winner)} chars): {winner}")
    assert "\n" not in winner, "entry must be a single line"
    assert 1 <= len(winner) <= 160, "gate: 1-160 characters"
    assert not STOCK.search(winner.lower()), "winner must stay fresh"
    os.makedirs("/output", exist_ok=True)
    with open("/output/entry.txt", "w", encoding="utf-8") as fh:
        fh.write(winner)
    with open("/output/entry.txt", encoding="utf-8") as fh:
        assert fh.read() == winner, "output must round-trip byte-identical"


if __name__ == "__main__":
    main()
