#!/usr/bin/env python3
"""Emit one debugging rule for the make.fun bounty.

The rule targets the flaky-state trap: a failure that will not repeat
invites guesswork edits. The program writes the rule verbatim, then
re-reads the file it just wrote and checks it against the gate
(UTF-8 text, 1-200 characters, not only whitespace) before exiting.
"""

import sys
from pathlib import Path

# Revised rule: shorter trigger ("won't fail twice"), a hard stop on
# guesswork edits, a four-item pin list anyone can run today, and a
# closing boundary so the fix stays scoped to the failing replay.
RULE = (
    "If it won't fail twice, stop editing: pin the exact input, seed, "
    "clock, and versions, replay until it fails on demand, then fix "
    "that replay and nothing else."
)

GATE_MIN = 1
GATE_MAX = 200
DEFAULT_TARGET = Path("/output/entry.txt")


def check_gate(text: str) -> None:
    """Raise SystemExit if the text would fail the sealed gate."""
    if not (GATE_MIN <= len(text) <= GATE_MAX):
        raise SystemExit(f"gate: {len(text)} characters, need 1-200")
    if not text.strip():
        raise SystemExit("gate: text is only whitespace")
    text.encode("utf-8")  # raises if not encodable as UTF-8


def emit(target: Path) -> str:
    check_gate(RULE)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(RULE.encode("utf-8"))
    # Read back what landed on disk and gate-check that, not the constant.
    landed = target.read_bytes().decode("utf-8")
    check_gate(landed)
    if landed != RULE:
        raise SystemExit("gate: file on disk differs from the rule")
    return landed


def main(argv: list[str]) -> int:
    target = Path(argv[1]) if len(argv) > 1 else DEFAULT_TARGET
    written = emit(target)
    print(f"wrote {len(written)} characters to {target}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
