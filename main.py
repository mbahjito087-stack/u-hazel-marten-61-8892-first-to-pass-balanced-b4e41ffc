"""Balanced brackets checker.

Reads the single file in /input and writes the matching file in /output.
One verdict per input line: "true" when the line's brackets are balanced
and properly nested, otherwise "false".

Design notes (my own reasoning while building this):
- Work on raw bytes, never decoded text. The six bracket characters are
  plain ASCII, and UTF-8 continuation/lead bytes never collide with ASCII
  byte values, so scanning bytes finds exactly the bracket characters and
  ignores everything else: BOM, NUL, emoji, U+2028, quotes, backslashes.
- A line ends at LF (byte 10) and nowhere else. Splitting the whole file
  on b"\\n" therefore preserves empty lines anywhere, including a final
  empty line (file ending in two LFs). The one trailing LF that ends the
  last line produces a spurious empty piece after the split, which is
  dropped exactly once. No trimming, no splitlines.
- Keep the open brackets on a plain list used as a stack, so nesting
  10,800 deep costs memory, not call-stack depth.
"""

import os

# Byte values of the six characters that count.
OPEN_TO_CLOSE = {40: 41, 91: 93, 123: 125}  # ( -> )   [ -> ]   { -> }
CLOSERS = frozenset((41, 93, 125))
# Every byte except the six brackets, for bytes.translate(delete=...):
# filtering a long prose line down to its brackets then happens in C
# instead of one Python iteration per character. Short lines skip the
# filter, where its fixed cost would outweigh the saving.
NON_BRACKETS = bytes(b for b in range(256) if b not in b"()[]{}")
FILTER_ABOVE = 64


def line_is_balanced(line):
    """Return True when the brackets in one line (bytes, no LF) balance."""
    if len(line) > FILTER_ABOVE:
        line = line.translate(None, NON_BRACKETS)
        # An odd number of brackets can never pair up.
        if len(line) & 1:
            return False
    stack = []
    push = stack.append
    pop = stack.pop
    for byte in line:
        expected = OPEN_TO_CLOSE.get(byte)
        if expected is not None:
            push(expected)
        elif byte in CLOSERS:
            if not stack or pop() != byte:
                return False
    return not stack


def main():
    names = os.listdir("/input")
    # The harness places exactly one "<id>.in" file in /input.
    in_name = next(name for name in names if name.endswith(".in"))
    stem = in_name[:-3]
    with open(os.path.join("/input", in_name), "rb") as handle:
        data = handle.read()

    if data:
        lines = data.split(b"\n")
        # Every line ends with LF, so the piece after the final LF is not
        # a line. Dropping only that piece keeps a trailing empty line.
        if lines and lines[-1] == b"":
            lines.pop()
    else:
        lines = []

    out = bytearray()
    for line in lines:
        out += b"true\n" if line_is_balanced(line) else b"false\n"

    os.makedirs("/output", exist_ok=True)
    with open(os.path.join("/output", stem + ".out"), "wb") as handle:
        handle.write(out)


if __name__ == "__main__":
    main()
