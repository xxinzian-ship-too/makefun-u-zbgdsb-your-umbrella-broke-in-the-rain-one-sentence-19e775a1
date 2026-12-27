#!/usr/bin/env python3
"""One-sentence umbrella excuse entry.

Writes the umbrella's single-sentence excuse to entry.txt inside the
output directory named by MAKEFUN_OUTPUT_DIR (falling back to
/output). Before writing, the text passes a small gate: non-empty,
exactly one line, and no longer than the character cap. The file is
produced atomically (temp file plus rename in the same directory) and
then read back and compared byte for byte against the intended
payload, so partial writes are caught instead of shipped.
"""

import os
import sys
import tempfile

TEXT = 'I survived a hundred drizzles for you, but today the wind promoted me to satellite dish, and frankly I saw my chance to finally hear something interesting.'
MAX_CHARS = 200
OUTPUT_NAME = "entry.txt"


def check_entry(text, limit):
    """Return text unchanged if it passes every gate, else raise."""
    if not text.strip():
        raise ValueError("entry text is blank")
    if len(text.splitlines()) != 1:
        raise ValueError("entry text must fit on one line")
    if len(text) > limit:
        raise ValueError(f"entry text runs {len(text)} chars, over the {limit} cap")
    return text


def destination():
    """Full path of the entry file in the configured output directory."""
    folder = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    return os.path.join(folder, OUTPUT_NAME)


def write_atomically(path, payload):
    """Persist payload at path without ever exposing a partial file."""
    folder = os.path.dirname(os.path.abspath(path))
    os.makedirs(folder, exist_ok=True)
    fd, scratch = tempfile.mkstemp(dir=folder, prefix=".entry-", suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(payload)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(scratch, path)
        os.chmod(path, 0o644)
    except BaseException:
        try:
            os.unlink(scratch)
        except OSError:
            pass
        raise


def main():
    check_entry(TEXT, MAX_CHARS)
    payload = (TEXT + "\n").encode("utf-8")
    target = destination()
    write_atomically(target, payload)
    with open(target, "rb") as stream:
        if stream.read() != payload:
            raise RuntimeError(f"read-back check failed for {target}")
    print(f"wrote {target}: {len(TEXT)}/{MAX_CHARS} chars, single line, read-back ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
