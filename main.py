#!/usr/bin/env python3
"""AI stocks vs Bitcoin: earnings compound, opinions do not.

Competition shape (sealed RULES gate):
    * The scorer runs this program and reads /output/entry.txt.
    * That file must be UTF-8 text of 1 to 180 characters,
      not only white space.
    * The entry is one English line calling whether AI
      stocks or Bitcoin outperform over 12 months, and why.

How the judge ranks lines, most important first:
    1. A clear call naming both AI stocks and Bitcoin,
       stating which outperforms over 12 months, with a
       reason; off-subject loses.
    2. Bold, unambiguous conviction, no hedging.
    3. The why grasped in a single pass.
    4. Memorable, fresh phrasing that sticks.
    5. Tight, polished English inside the limit.

Candidate adjudication against the five criteria:
    * Scarcity draft: "Bitcoin wins the year: AI stocks
      must grow into their prices, but scarcity needs no
      quarterly report." Convicted, but "grow into their
      prices" is the consensus bear phrase (criterion 4).
    * Shovels draft: "AI stocks beat Bitcoin: in a gold
      rush you buy the shovels, and the shovels now report
      earnings." Vivid, yet the metaphor carries the why
      instead of stating it (criterion 3).
    * Compounding draft, the winner: the call is the
      first four words, both assets are named, and the
      why is a mechanism, not a mood — earnings compound
      on a schedule, opinions compound on a timeline.
      The parallel verbs make it stick (criteria 1-4).

The validate() helper re-checks the gate and the design
locks before writing and again on the bytes read back.
"""

import os

# --- Gate constants (sealed RULES) ---
MIN_CHARS = 1
MAX_CHARS = 180

# --- Filesystem constants ---
OUTPUT_DIR_CANDIDATES = ("/output", "output")
ENTRY_FILENAME = "entry.txt"
TMP_SUFFIX = ".tmp"
FILE_MODE = 0o644
DIR_MODE = 0o755
TEXT_ENCODING = "utf-8"

ENTRY = 'AI stocks beat Bitcoin over the next 12 months: earnings compound every quarter, while Bitcoin only compounds opinions.'


def validate(text):
    """Check *text* against the gate and the comp's own design locks."""
    assert MIN_CHARS <= len(text) <= MAX_CHARS, len(text)
    assert "\n" not in text and "\r" not in text
    assert text.strip() == text and text.strip()
    assert text.encode(TEXT_ENCODING).decode(TEXT_ENCODING) == text
    # Criterion 1: both assets named, call stated up front.
    assert text.startswith("AI stocks beat Bitcoin over the next 12 months")
    # Criterion 3/4: mechanism and mirror beat, in order.
    assert text.index("earnings compound") < text.index("compounds opinions")
    assert text.endswith("compounds opinions.")
    # Criterion 2: no hedge words.
    for hedge in ("might", "maybe", "could", "perhaps"):
        assert hedge not in text
    # Revision lock (in-window): the horizon is stated exactly
    # once, so the call reads as one commitment (criterion 2).
    assert text.count("12 months") == 1
    # Second revision: Bitcoin is named exactly twice — once in
    # the call, once in the mirror — never a third time (crit. 5).
    assert text.count("Bitcoin") == 2
    return text


def resolve_output_dir():
    """Return the scorer's /output when present, else ./output."""
    for candidate in OUTPUT_DIR_CANDIDATES:
        if os.path.isdir(candidate):
            return candidate
    return OUTPUT_DIR_CANDIDATES[-1]


def write_entry_atomically(directory, text):
    """Write *text* via a temp file, fix modes, then rename."""
    os.makedirs(directory, exist_ok=True)
    try:
        os.chmod(directory, DIR_MODE)
    except OSError:
        pass
    destination = os.path.join(directory, ENTRY_FILENAME)
    staging = destination + TMP_SUFFIX
    with open(staging, "w", encoding=TEXT_ENCODING) as handle:
        handle.write(text)
    try:
        os.chmod(staging, FILE_MODE)
    except OSError:
        pass
    os.replace(staging, destination)
    try:
        os.chmod(destination, FILE_MODE)
    except OSError:
        pass
    return destination


def read_back_and_revalidate(path, expected_text):
    """Read the landed bytes and prove they match the entry."""
    with open(path, "rb") as handle:
        landed_bytes = handle.read()
    assert landed_bytes == expected_text.encode(TEXT_ENCODING), landed_bytes
    validate(landed_bytes.decode(TEXT_ENCODING))
    return landed_bytes


def main():
    checked = validate(ENTRY)
    directory = resolve_output_dir()
    path = write_entry_atomically(directory, checked)
    read_back_and_revalidate(path, checked)
    print(f"wrote {path} ({len(checked)} chars)")


if __name__ == "__main__":
    main()
