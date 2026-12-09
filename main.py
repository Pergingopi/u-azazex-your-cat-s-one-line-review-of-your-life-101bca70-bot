"""Your Cat's One-Line Review of Your Life Choices.

A program that writes one line, at most 199 characters: the review a cat
would write about its human's life choices, in the cat's own voice.

The review is composed from a rating and three charges, one per thing the
cat actually judges: the hours (sleep traded for a glowing rectangle),
the money (the landlord paid on time, dinner late), and the relationships
(taking orders from a phone that never feeds anyone).

Run:  python3 main.py
Writes:  /output/entry.txt  (or $MAKEFUN_OUTPUT_DIR/entry.txt)
"""

import os
import tempfile
from pathlib import Path

MAX_CHARS = 199

# The verdict, kept as labelled grievances: what the cat judges, and how.
VERDICT = {
    "stars": "Two",
    "grievances": [
        {"about": "hours", "charge": "he traded sleep for a glowing rectangle"},
        {"about": "money", "charge": "pays the landlord on time but dinner late"},
        {"about": "loyalty", "charge": "takes orders from a phone that never feeds me"},
    ],
}


def render_verdict(verdict):
    """Turn the verdict into the single submitted line.

    "Two stars: charge, charge, and charge." — the charges keep the
    order the sentence tells them in, and the last one carries the turn.
    """
    charges = [g["charge"] for g in verdict["grievances"]]
    parts = []
    for i, charge in enumerate(charges):
        if i == 0:
            parts.append(charge)
        elif i == len(charges) - 1:
            parts.append(", and " + charge)
        else:
            parts.append(", " + charge)
    return f"{verdict['stars']} stars: " + "".join(parts) + "."


def check_line(text):
    """The gate, applied before anything is written."""
    if not (1 <= len(text) <= MAX_CHARS):
        raise ValueError(f"entry must be 1-{MAX_CHARS} chars, got {len(text)}")
    if not text.strip():
        raise ValueError("entry must not be only whitespace")


def publish(text):
    """Write the line to entry.txt, atomically, then read it back.

    The destination is $MAKEFUN_OUTPUT_DIR, else /output. The folder
    itself is never deleted: only entry.txt is replaced, through a
    temporary file created beside it.
    """
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output")
    path = out_dir / "entry.txt"
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", newline="",
            dir=str(path.parent), prefix=".entry-", suffix=".tmp",
            delete=False,
        ) as handle:
            handle.write(text)
            tmp = Path(handle.name)
        os.chmod(tmp, 0o644)
        os.replace(tmp, path)
    except BaseException:
        if tmp is not None:
            tmp.unlink(missing_ok=True)
        raise
    if path.read_text(encoding="utf-8") != text:
        raise ValueError("read-back mismatch: entry.txt is not the line built")
    return path


def main():
    line = render_verdict(VERDICT)
    check_line(line)
    path = publish(line)
    print(f"wrote {path} ({len(line)} chars)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
