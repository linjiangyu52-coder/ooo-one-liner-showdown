#!/usr/bin/env python3
"""Out-of-Office One-Liner Showdown entry.

Writes one short out-of-office auto-reply line to /output/entry.txt.
The line is warm, a little witty, and something a real person could
actually set as their auto-reply while away.

Self-checks before writing:
  * 1-120 characters, a single line, valid UTF-8 text
  * says the writer is away and names a return day
  * read-back: the file on disk must hold exactly the line

If the main line ever failed a check, a shorter backup line is used
instead of writing nothing, so the entry is never blank.
"""

import os
import sys

# The one line. Warmth (a full heart), wit (the inbox is on holiday
# too), and a real voice: a note left now gets a fresh-eyes reply later.
LINE = (
    "Out until Monday \u2014 my inbox is on holiday too. "
    "Leave a note and I'll reply with fresh eyes and a full heart."
)

# Shorter backup, kept in case the main line ever fails validation.
BACKUP_LINE = "Away until Monday \u2014 back soon, inbox and all."

MAX_CHARS = 120


def valid(text: str) -> str | None:
    """Return an error message, or None when the text is a good entry."""
    stripped = text.strip()
    if not stripped:
        return "line is empty"
    if len(stripped) > MAX_CHARS:
        return f"line is {len(stripped)} chars, over {MAX_CHARS}"
    if "\n" in stripped or "\r" in stripped:
        return "line must be a single line"
    lowered = stripped.lower()
    if "out" not in lowered and "away" not in lowered:
        return "line does not say the writer is away"
    if "monday" not in lowered:
        return "line does not name a return day"
    return None


def pick_line() -> str:
    """Choose the main line, falling back to the backup if needed."""
    error = valid(LINE)
    if error is None:
        return LINE.strip()
    print(f"warning: main line rejected ({error}); using backup",
          file=sys.stderr)
    backup_error = valid(BACKUP_LINE)
    if backup_error is not None:
        print(f"error: backup line also rejected ({backup_error})",
              file=sys.stderr)
        raise SystemExit(1)
    return BACKUP_LINE.strip()


def main() -> int:
    text = pick_line()

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)

    # Read-back: prove the file holds exactly the line we meant to write.
    with open(path, encoding="utf-8") as f:
        written = f.read()
    if written != text:
        print("error: read-back mismatch", file=sys.stderr)
        return 1

    print(f"wrote {len(text)} chars to {path} (read-back verified)")
    print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
