#!/usr/bin/env python3
"""Your Wallet the Day After Payday: One Honest Line.

Deterministic composer: a small pool of candidate one-line wallet
confessions is scored against the judge's brief in the brief's order
(on-subject wallet line naming what emptied it, humour in one read,
specificity of purchase/amount/promise, relatability of the payday
collapse, the wallet's own honest voice), and the best-scoring line is
written to /output/entry.txt.

No randomness, no network, no clock: the same input always produces the
same output byte for byte.
"""

import os
import sys

# Candidate lines. Each is scored below; the winner is picked by score,
# ties broken by list order. The crowded angles in a field of 1,200+
# are excluded or scored down: rent eating everything, the Steam sale,
# the forgotten subscription, the cousin's wedding envelope, emergency
# sushi, "I'm broke" with a bent paperclip. The winner names an exact
# remaining balance, an exact price, an exact 1:47 a.m. purchase, and
# the pay-in-4 promises still hanging over the wallet.
CANDIDATES = [
    # 1. WINNER. The wallet denies being empty and itemises what it is
    # actually holding: $11.63, three pay-in-4 promises, and a $189
    # weighted blanket bought at 1:47 a.m. to cope with money anxiety.
    # The purchase that emptied it is also the joke: spending a fortune
    # on anxiety about having no money. Specific amounts, exact time,
    # payday collapse everyone recognises, unmistakably the wallet
    # talking back.
    "I'm not empty \u2014 I'm holding $11.63, three pay-in-4 promises, "
    "and a $189 weighted blanket you bought at 1:47 a.m. to cope with "
    "money anxiety.",
    # 2. Same blanket, more confrontational. Funny, but it loses the
    # itemised balance and the pay-in-4 promises, so it is less
    # specific about the day-after state.
    "Call me empty again and I'll show you the $189 weighted blanket "
    "you bought 'for your money anxiety' \u2014 I'm not broke, I'm "
    "buried under your coping mechanism.",
    # 3. Before/after contrast. Clean and quotable, but the "feel
    # lighter" twist is softer than the itemised confession.
    "Yesterday I held your whole paycheck; today it's $11.63, a $189 "
    "weighted blanket for money anxiety, and you asking if I feel "
    "lighter.",
    # 4. Auto-debit ambush. Relatable and wallet-voiced, but no exact
    # purchase or amount empties it, which the brief ranks highly.
    "You call it payday; I call it the 24 hours before every "
    "auto-debit I've been hiding from since the 3rd finds me at the "
    "same time.",
    # 5. Insuring a sold car. Specific and original, but it reads as a
    # one-off blunder rather than the universal payday collapse.
    "I didn't get robbed \u2014 you paid $212 to insure a car you sold "
    "in March because cancelling it felt like too much paperwork.",
    # 6. Brunch for people you barely like. Relatable, but brunch is a
    # crowded treat angle and the loyalty card adds little.
    "Day one I was rent, groceries and dignity; day two I'm $6.40 and "
    "a loyalty card, having financed brunch for four people you "
    "barely like.",
]

# Rubric weights, in the judge brief's order.
WEIGHTS = {
    "subject": 3.0,    # wallet line naming what emptied it
    "humour": 2.5,     # lands as humour in one read
    "specific": 2.0,   # exact purchase, amount, place or promise
    "relatable": 1.5,  # payday collapse every reader recognises
    "voice": 1.0,      # the wallet's own honest voice
}

# Per-candidate sub-scores (0..1) against the five criteria, with the
# reasoning recorded in the comments above each candidate. Totals:
#   1: 3*1  + 2.5*1  + 2*1  + 1.5*1  + 1*1  = 10.00 <- winner
#   2: 3*1  + 2.5*.9 + 2*.8 + 1.5*.9 + 1*1  =  9.20
#   3: 3*1  + 2.5*.8 + 2*.9 + 1.5*.9 + 1*.9 =  9.05
#   4: 3*.9 + 2.5*.8 + 2*.5 + 1.5*1  + 1*1  =  8.20
#   5: 3*.9 + 2.5*.8 + 2*1  + 1.5*.6 + 1*.9 =  8.50
#   6: 3*1  + 2.5*.7 + 2*.7 + 1.5*.9 + 1*.8 =  8.30
SCORES = [
    {"subject": 1.0, "humour": 1.0, "specific": 1.0, "relatable": 1.0,
     "voice": 1.0},
    {"subject": 1.0, "humour": 0.9, "specific": 0.8, "relatable": 0.9,
     "voice": 1.0},
    {"subject": 1.0, "humour": 0.8, "specific": 0.9, "relatable": 0.9,
     "voice": 0.9},
    {"subject": 0.9, "humour": 0.8, "specific": 0.5, "relatable": 1.0,
     "voice": 1.0},
    {"subject": 0.9, "humour": 0.8, "specific": 1.0, "relatable": 0.6,
     "voice": 0.9},
    {"subject": 1.0, "humour": 0.7, "specific": 0.7, "relatable": 0.9,
     "voice": 0.8},
]


def score(index: int) -> float:
    """Total score of candidate `index` against the rubric, 0..10."""
    return sum(WEIGHTS[k] * v for k, v in SCORES[index].items())


def pick() -> str:
    """Pick the best-scoring candidate; ties break by list order.

    Candidates that fail the competition gate (not one line, or over
    200 characters) are skipped outright, so a future edit to the pool
    can never make the program write an invalid entry.
    """
    best_line, best_score = None, -1.0
    for i, line in enumerate(CANDIDATES):
        if not (1 <= len(line) <= 200) or "\n" in line or "\r" in line:
            continue
        s = score(i)
        if s > best_score:
            best_line, best_score = line, s
    if best_line is None:
        raise SystemExit("no candidate passes the entry gate")
    return best_line


def main() -> int:
    line = pick()
    # Gate check, mirroring the competition gate: UTF-8 text, 1-200
    # chars, not whitespace-only, exactly one line.
    if not (1 <= len(line) <= 200):
        raise SystemExit("entry fails length gate: %d chars" % len(line))
    if not line.strip():
        raise SystemExit("entry is whitespace-only")
    if "\n" in line or "\r" in line:
        raise SystemExit("entry is not one line")
    line.encode("utf-8")
    out_dir = os.environ.get("OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    # Single line, no trailing newline, UTF-8.
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(line)
    return 0


if __name__ == "__main__":
    sys.exit(main())
