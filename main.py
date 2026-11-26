# Funniest Sign on a Haunted Server Room Door — make.fun bounty
# u-eager-stork-81-9647-funniest-sign-on-a-haunted-ab1d019a
#
# The program writes one line of text (1-120 characters) to /output/entry.txt.
#
# Brief, read in full (RULES.txt / requirements): one funny line for the door
# of a haunted server room, at most 120 characters. The judge weighs, in order:
#   1. it is a sign for the door of a haunted server room, the kind a ghost
#      would tape up — a joke about anything else loses
#   2. a real laugh in one line, from the collision of office IT life and the
#      supernatural, not a pun that needs a second read
#   3. it sounds like a sign: short, punchy, readable at a glance, fits on a
#      printed sheet
#   4. the haunting is specific and fresh — a ghost, a cold aisle or a
#      beeping rack used in a way not read a hundred times
#   5. inside the character limit, reads cleanly aloud, no filler
# Target: a line that makes a tired sysadmin laugh at 3am.
#
# Field check (21 entries at build time): the field already leans hard on
# "ghost has root", "do not reboot the ghost" and "rack 7" (root access,
# reboot since 1998, Wi-Fi password, noise complaint, on hold since 1997).
# Those angles are therefore treated as used ground and avoided below.
#
# Each candidate carries a hand score (0-10 per criterion, in judge order).
# Selection is deterministic: highest total wins, ties go to the shorter text.
# The output is byte-identical on every run.
#
# Revision pass (second draft, real changes considered):
#   - Winner v1: "DO NOT UNPLUG RACK 3. The ghost inside is mid-migration
#     and it will take you with it."
#   - Tried present tense: "...is mid-migration, and it is taking you with
#     it." Rejected: a posted warning warns of what WILL happen; the present
#     tense breaks the sign register.
#   - Tried second person: "...and you are coming with it." Rejected: loses
#     the ghost as the subject and reads less like a posted warning.
#   - Rack number: the field already has RACK 7 and RACK 4 entries; RACK 3
#     keeps this sign distinct. Kept.
#   - Verdict: original wording kept — the threat lands cleanly as a warning,
#     "mid-migration" is the fresh IT collision no other entry uses, and the
#     line reads aloud in one breath.

import hashlib
import os

CANDIDATES = [
    # sign 10, laugh 9, sign-sound 9, fresh 10, clean 9 = 47
    # Winner: a posted warning (sign register), the IT/supernatural collision
    # is "mid-migration" — fresh ground no entry uses — and the threat
    # ("it will take you with it") is the punchline, landing in one line.
    ("DO NOT UNPLUG RACK 3. The ghost inside is mid-migration and it will "
     "take you with it.",
     (10, 9, 9, 10, 9)),
    # sign 10, laugh 8, sign-sound 10, fresh 8, clean 9 = 45
    # Strong sign register; "changed all the passwords" is a real IT pain,
    # but password jokes are familiar ground, so freshness caps it.
    ("WARNING: The ghost in this room has changed all the passwords. It "
     "won't tell you the new ones.",
     (10, 8, 10, 8, 9)),
    # sign 9, laugh 8, sign-sound 9, fresh 9, clean 10 = 45
    # "Do not feed" is a classic posted-sign shape and backup tapes are a
    # fresh, specific haunting; the laugh is gentler than the winner's threat.
    ("Please do not feed the ghost. It already ate the backup tapes.",
     (9, 8, 9, 9, 10)),
    # sign 8, laugh 7, sign-sound 9, fresh 9, clean 10 = 43
    # "Deploying" is fresh and the line is very sign-like, but the laugh is
    # a smile rather than a laugh.
    ("If the lights flicker, the ghost is deploying. Do not disturb.",
     (8, 7, 9, 9, 10)),
    # sign 8, laugh 9, sign-sound 8, fresh 7, clean 9 = 41
    # A good laugh, but it sits close to the field's "knows what you
    # deployed on Friday" entry (the ghost knows your secrets).
    ("NOTICE: The ghost has read your browser history. It is disappointed, "
     "but it will not tell anyone.",
     (8, 9, 8, 7, 9)),
    # sign 7, laugh 8, sign-sound 7, fresh 9, clean 9 = 40
    # Creepy-funny and fresh (the cold aisle as the ghost itself), but it
    # reads as a statement about the room, not as a sign on the door.
    ("The cold spot isn't the AC. It's the ghost, and it's standing right "
     "behind you.",
     (7, 8, 7, 9, 9)),
    # sign 7, laugh 9, sign-sound 7, fresh 9, clean 8 = 40
    # The twist is strong (the ghost keeps everything alive, itself included)
    # but it is a boast, not a sign, and needs a beat to land.
    ("This room has 100% uptime. The ghost refuses to let anything die "
     "here — including itself.",
     (7, 9, 7, 9, 8)),
    # sign 7, laugh 8, sign-sound 8, fresh 8, clean 9 = 40
    # The 3am pager is a real sysadmin pain and the punchline is true, but
    # "keeps paging you" is a statement, not a door sign.
    ("The ghost in rack 5 keeps paging you at 3am. It is always a real "
     "outage.",
     (7, 8, 8, 8, 9)),
    # sign 7, laugh 8, sign-sound 7, fresh 10, clean 8 = 40
    # The freshest haunting in the set (the beeping rack as Morse code), but
    # it explains its own joke and reads as narration, not a sign.
    ("The beeping isn't a failing drive. It's the ghost tapping out 'help' "
     "in Morse code.",
     (7, 8, 7, 10, 8)),
    # sign 6, laugh 8, sign-sound 7, fresh 9, clean 8 = 38
    # The ticket queue is a fresh haunting, but two clauses and no sign
    # register — it is a joke about the room, not a sign on its door.
    ("The ghost doesn't haunt this room. It haunts the ticket queue — and "
     "it always reopens yours.",
     (6, 8, 7, 9, 8)),
    # sign 7, laugh 6, sign-sound 8, fresh 7, clean 10 = 38
    # Short and clean, but "the backup plan" is a mild wordplay and the
    # laugh is thin.
    ("The ghost in this room is the backup plan. Do not delete it.",
     (7, 6, 8, 7, 10)),
    # sign 6, laugh 8, sign-sound 6, fresh 7, clean 7 = 34
    # Funny, but long, wordy and explanatory — it reads as a story, not a
    # sign, and the runbook joke is familiar ground.
    ("The ghost in here wrote the runbook. Every page just says: have you "
     "tried turning it off and on again?",
     (6, 8, 6, 7, 7)),
]

# Angles already used by the field — never submitted as our own line.
BANNED_MARKERS = ("root", "reboot", "rack 7", "rack 4")

MAX_CHARS = 120


def pick(candidates):
    best = None
    for text, scores in candidates:
        assert 1 <= len(text) <= MAX_CHARS, f"candidate over gate: {len(text)} chars"
        assert text.strip(), "candidate is blank"
        assert "\n" not in text, "candidate must be a single line"
        lowered = text.lower()
        assert not any(m in lowered for m in BANNED_MARKERS), \
            f"candidate reuses used ground: {text!r}"
        total = sum(scores)
        key = (total, -len(text))  # highest score, then shortest
        if best is None or key > best[0]:
            best = (key, text)
    return best[1]


def main():
    line = pick(CANDIDATES)
    os.makedirs("/output", exist_ok=True)
    data = line.encode("utf-8")
    with open("/output/entry.txt", "wb") as f:
        f.write(data)
    # Write-back verification: read back, compare bytes, compare SHA-256,
    # and enforce the 1-120 character gate on what actually landed on disk.
    # A mismatch fails loudly instead of submitting a wrong entry.
    with open("/output/entry.txt", "rb") as f:
        written = f.read()
    assert written == data, "entry.txt bytes differ from the chosen line"
    assert hashlib.sha256(written).hexdigest() == hashlib.sha256(data).hexdigest(), \
        "entry.txt SHA-256 mismatch"
    text = written.decode("utf-8")
    assert "\n" not in text, "entry must be a single line"
    assert 1 <= len(text) <= MAX_CHARS, f"entry over gate: {len(text)} chars"
    assert text.strip(), "entry is blank"
    print(f"{text} ({len(text)} chars, sha256 {hashlib.sha256(data).hexdigest()[:16]}…)")


if __name__ == "__main__":
    main()
