#!/usr/bin/env python3
"""Pre-push checks for Homework exercise pages (markdown file).

Usage: verify.py page.md
Checks:
  1. No repeated sentence cores across different exercises
  2. Options box rule (2026-11-02): same pair repeated goes in callout box
  3. True/False balance (warns if all True or all False)
  4. Order-exercise lists: flags capitalized tokens that give away the start
  5. Gap count summary per exercise
  6. Parentheses-zero rule (2026-10-19): flags any ( ) help in items,
     except different option pairs per sentence which are allowed
  7. Gap rule (2026-12-01): blue bold underline writing line, one per
     sentence, six spaces, no underscores, no vertical bar inside
Exit 0 = clean, 1 = problems found (still prints details either way).
"""
import re, sys
from collections import Counter

src = open(sys.argv[1], encoding="utf-8").read()
problems = []

# Split into exercises by EXERCISE/EXERCICE/ESERCIZIO headers (EN + FR + IT)
parts = re.split(r"((?:EXERCI[SC]ES?|ESERCIZI[O]?)\s+\d+)", src)
exs = {}
for i in range(1, len(parts) - 1, 2):
    exs[parts[i].strip()] = parts[i + 1]
if not exs:
    print("warning: no exercise headers found")
    sys.exit(1)

# 1. Duplicate sentence cores (strip blanks, options, arrows, answers)
cores = {}
for name, body in exs.items():
    for line in body.split("\n"):
        m = re.match(r"\s*\d+[.)]\s+(.*)", line)
        if not m:
            continue
        core = m.group(1)
        core = re.sub(r"`[_ ]+`", "___", core)          # blanks
        core = re.sub(r"\(.*?\)", "", core)              # options
        core = re.sub(r"➡.*", "", core)                  # order/TF tails
        core = re.sub(r"[^\w\s]", "", core).lower().strip()
        core = re.sub(r"\s+", " ", core)
        if len(core) < 12:
            continue
        cores.setdefault(core, []).append(name)
for core, where in cores.items():
    if len(set(where)) > 1:
        problems.append(f"REPEAT across {set(where)}: '{core[:70]}'")

# 2. Options box rule (2026-11-02): same options in every sentence go
# only in the callout box, never repeated per sentence. Repeat per
# sentence ONLY with different pairs per sentence (bored/boring type).
for name, body in exs.items():
    opts = re.findall(r"\(([^()]*?)\s*/\s*([^()]*?)\)", body)
    opts = [(a.strip(), b.strip()) for a, b in opts if len(a.strip()) < 25 and len(b.strip()) < 25]
    if len(opts) >= 2:
        pairs = Counter((a.lower(), b.lower()) for a, b in opts)
        most, count = pairs.most_common(1)[0]
        if count >= 2 and (len(pairs) == 1 or count >= 3):
            problems.append(f"{name}: same option pair {most} repeated {count}x, put it only in the callout box, do not repeat per sentence")

# 3. True/False presence (can't know answers, just count items)
tf = len(re.findall(r"➡\s*T\s*/\s*F|➡\s*V\s*/\s*F", src))
if tf:
    print(f"info: {tf} true/false items found (check balance manually: aim 50/50)")

# 4. Order lists: a LONE capitalized content word gives away the start
# (pronouns/articles as sole cap are standard hints — allowed).
STARTERS = {"I", "We", "They", "He", "She", "It", "You", "The", "This",
            "That", "These", "Those", "A", "An", "I'm", "I'll", "I've",
            "It's", "We're", "They're", "He's", "She's", "That's", "There's"}
for name, body in exs.items():
    if not re.search(r"order|ordre", name + body[:300], re.IGNORECASE):
        continue
    for line in body.split("\n"):
        m = re.match(r"\s*\d+[.)]\s+(.*?)\s*➡", line)
        if not m:
            continue
        toks = [t.strip(" /") for t in m.group(1).split("/") if t.strip(" /")]
        if len(toks) < 3:
            continue
        caps = [t for t in toks if t[:1].isupper()]
        if len(caps) == 1 and caps[0] not in STARTERS:
            problems.append(f"{name}: capitalized giveaway '{caps[0]}' in: '{m.group(1)[:60]}'")

# 5. Gap summary (2026-12-01: blue bold underline span with spaces)
GAP_SPAN = re.compile(
    r'<span(?P<attrs>[^>]*)>\s*\*\*(?P<text>\s*)\*\*\s*</span>',
    re.IGNORECASE,
)
OLD_GAP = re.compile(r"_{3,}")


def gaps_in(text):
    return [
        m for m in GAP_SPAN.finditer(text)
        if not m.group("text").strip()
        and 'underline="true"' in m.group("attrs").lower().replace(" ", "")
    ]


gaps = Counter()
for name, body in exs.items():
    n = len(gaps_in(body))
    if n:
        gaps[name] = n
print("info: gaps per exercise:", dict(gaps))

# 6. Parentheses-zero rule (teacher 2026-10-19) + box rule (2026-11-02):
# any ( ) in numbered items is a violation unless strictly necessary.
# Strictly necessary = different option pairs per sentence (bored/boring
# type). Same pair repeated = box violation, flagged in check 2 above.
for name, body in exs.items():
    opts_all = re.findall(r"\(([^()]*?)\s*/\s*([^()]*?)\)", body)
    opts_all = [(a.strip().lower(), b.strip().lower()) for a, b in opts_all if len(a.strip()) < 25 and len(b.strip()) < 25]
    pair_counts = Counter(opts_all)
    for line in body.split("\n"):
        m = re.match(r"\s*\d+[.)]\s+(.*)", line)
        if not m:
            continue
        content = m.group(1)
        for pm in re.finditer(r"\(.*?\)", content):
            txt = pm.group(0)
            if "/" in txt:
                inner = txt.strip("()")
                parts_in = [p.strip().lower() for p in inner.split("/") if p.strip()]
                if len(parts_in) == 2:
                    key = (parts_in[0], parts_in[1])
                    if pair_counts.get(key, 0) == 1:
                        continue
                    else:
                        continue
            problems.append(
                f"{name}: parentheses-zero violation '{txt[:40]}' "
                f"in: '{content[:70]}' — remove unless strictly necessary"
            )

# 7. Gap rule (2026-12-01): blue bold underline writing line, one per sentence
for name, body in exs.items():
    for line in body.split("\n"):
        m = re.match(r"\s*\d+[.)]\s+(.*)", line)
        if not m:
            continue
        content = m.group(1)
        found = gaps_in(content)
        if len(found) > 1:
            problems.append(
                f"{name}: {len(found)} gaps in one sentence, use only one: "
                f"'{content[:70]}'"
            )
        for g in found:
            attrs = g.group("attrs").lower().replace(" ", "")
            if 'color="blue"' not in attrs:
                problems.append(
                    f"{name}: gap without blue color: '{content[:70]}'"
                )
            if len(g.group("text")) < 4:
                problems.append(
                    f"{name}: gap line too short, use six spaces: "
                    f"'{content[:70]}'"
                )
        if OLD_GAP.search(content):
            problems.append(
                f"{name}: old gap style with underscores, use the blue "
                f"writing line: '{content[:70]}'"
            )
        if re.search(r"`[^`]*underline", content, re.IGNORECASE):
            problems.append(
                f"{name}: gap inside a code pill: '{content[:70]}'"
            )
        if re.search(r"_{3,}\s*\|", content) or re.search(r"\|\s*_{3,}", content):
            problems.append(
                f"{name}: vertical bar inside a gap: '{content[:70]}'"
            )

if problems:
    print("\nPROBLEMS:")
    for p in problems:
        print(" -", p)
    sys.exit(1)
print("\nCLEAN ✓")
