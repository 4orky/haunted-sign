#!/usr/bin/env python3
"""One-line door sign for a haunted server room.

A dozen hand-written one-liners were scored against the brief in the
judge's own order: it must read as a sign taped to the door first, then
land a laugh from office IT meeting the supernatural, then sound short
and punchy enough to print, then haunt in a specific fresh way, then
stay clean inside the character ceiling. The field at build time leaned
on root access, rebooting the ghost and rack 7, so those angles were
ruled out before scoring began.

Scoring is a plain sum of five marks per draft; the highest sum wins
and the shorter line breaks a tie. The chosen line is written to
/output/entry.txt, read back, and checked byte for byte before the
program prints it.

Revision pass, second draft: the first version trusted the draft list
as written. This version also rejects a list that repeats a line under
different spacing or casing, so a duplicated joke cannot win twice and
the twelve marks stay twelve distinct entries.
"""

from hashlib import sha256
from pathlib import Path
import sys

CHAR_CEILING = 120
DESTINATION = Path("/output/entry.txt")
TIRED_GROUND = ("root", "reboot", "rack 7", "rack 4")

DRAFTS = [
    {
        "line": "DO NOT UNPLUG RACK 3. The ghost inside is mid-migration and it will take you with it.",
        "marks": (10, 9, 9, 10, 9),
        "note": "Warning voice; migration is the fresh collision; the threat is the punchline.",
    },
    {
        "line": "WARNING: The ghost in this room has changed all the passwords. It won't tell you the new ones.",
        "marks": (10, 8, 10, 8, 9),
        "note": "Strong sign voice and a real IT pain, but password gags are familiar ground.",
    },
    {
        "line": "Please do not feed the ghost. It already ate the backup tapes.",
        "marks": (9, 8, 9, 9, 10),
        "note": "Classic do-not-feed sign shape; backup tapes are a fresh haunting; gentler laugh.",
    },
    {
        "line": "If the lights flicker, the ghost is deploying. Do not disturb.",
        "marks": (8, 7, 9, 9, 10),
        "note": "Fresh angle and very sign-like, but the laugh is a smile, not a laugh.",
    },
    {
        "line": "NOTICE: The ghost has read your browser history. It is disappointed, but it will not tell anyone.",
        "marks": (8, 9, 8, 7, 9),
        "note": "Good laugh, yet it sits close to the field's ghost-knows-your-secrets entry.",
    },
    {
        "line": "The cold spot isn't the AC. It's the ghost, and it's standing right behind you.",
        "marks": (7, 8, 7, 9, 9),
        "note": "Creepy and fresh, the cold aisle as the ghost itself, but it states instead of signs.",
    },
    {
        "line": "This room has 100% uptime. The ghost refuses to let anything die here — including itself.",
        "marks": (7, 9, 7, 9, 8),
        "note": "Strong twist, but it boasts instead of warning and needs a beat to land.",
    },
    {
        "line": "The ghost in rack 5 keeps paging you at 3am. It is always a real outage.",
        "marks": (7, 8, 8, 8, 9),
        "note": "The 3am pager is real sysadmin pain; still a statement, not a door sign.",
    },
    {
        "line": "The beeping isn't a failing drive. It's the ghost tapping out 'help' in Morse code.",
        "marks": (7, 8, 7, 10, 8),
        "note": "Freshest haunting in the set, the beeping rack as Morse, but it explains its own joke.",
    },
    {
        "line": "The ghost doesn't haunt this room. It haunts the ticket queue — and it always reopens yours.",
        "marks": (6, 8, 7, 9, 8),
        "note": "Fresh haunting, two clauses, no sign voice; a joke about the room, not on its door.",
    },
    {
        "line": "The ghost in this room is the backup plan. Do not delete it.",
        "marks": (7, 6, 8, 7, 10),
        "note": "Short and clean, but the wordplay is mild and the laugh is thin.",
    },
    {
        "line": "The ghost in here wrote the runbook. Every page just says: have you tried turning it off and on again?",
        "marks": (6, 8, 6, 7, 7),
        "note": "Funny, but long and wordy; reads as a story, not a sign, and the runbook gag is familiar.",
    },
]  # twelve drafts, highest sum wins


def total_marks(marks):
    return sum(marks)


def screen(draft):
    line = draft["line"]
    if not line.strip():
        raise ValueError("draft is blank")
    if "\n" in line or "\r" in line:
        raise ValueError("draft must stay on one line")
    if len(line) > CHAR_CEILING:
        raise ValueError(f"draft runs {len(line)} characters, ceiling is {CHAR_CEILING}")
    lowered = line.lower()
    for marker in TIRED_GROUND:
        if marker in lowered:
            raise ValueError(f"draft reuses tired ground: {marker!r}")
    return line


def reject_duplicates(drafts):
    seen = set()
    for draft in drafts:
        key = " ".join(draft["line"].split()).lower()
        if key in seen:
            raise ValueError(f"duplicate draft: {draft['line']!r}")
        seen.add(key)
    return len(seen)


def choose(drafts):
    ranked = []
    for draft in drafts:
        line = screen(draft)
        score = total_marks(draft["marks"])
        ranked.append((score, -len(line), line))
    ranked.sort(reverse=True)
    return ranked[0][2]


def emit(line):
    payload = line.encode("utf-8")
    DESTINATION.parent.mkdir(parents=True, exist_ok=True)
    DESTINATION.write_bytes(payload)
    back = DESTINATION.read_bytes()
    if back != payload:
        raise ValueError("entry.txt came back different from the chosen line")
    if sha256(back).hexdigest() != sha256(payload).hexdigest():
        raise ValueError("entry.txt hash does not match the chosen line")
    text = back.decode("utf-8")
    if not 1 <= len(text) <= CHAR_CEILING:
        raise ValueError(f"entry runs {len(text)} characters, ceiling is {CHAR_CEILING}")
    return text


def run():
    reject_duplicates(DRAFTS)
    picked = choose(DRAFTS)
    text = emit(picked)
    digest = sha256(text.encode("utf-8")).hexdigest()
    print(f"{text} ({len(text)} chars, sha256 {digest[:16]}...)")
    return 0


sys.exit(run())
