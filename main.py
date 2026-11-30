"""Write the funniest excuse for skipping a meeting to entry.txt.

Pure Python standard library only. No network, no third-party packages.
"""

import os
import tempfile

ENTRY = "Sorry, I can't make it \u2014 my goldfish booked a one-on-one and, unlike this meeting, it has an agenda."


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)

    data = ENTRY.encode("utf-8")
    text = ENTRY
    assert 1 <= len(text) <= 140, "entry must be 1-140 characters"
    assert text == text.strip(), "no leading/trailing whitespace"
    assert text.count("\n") == 0 and text.count("\r") == 0, "single line only"
    assert len(text.splitlines()) == 1, "must be exactly one line"
    assert all(ord(c) >= 0x20 for c in text), "no control characters"
    assert not text.isspace(), "must not be only whitespace"

    fd, tmp_path = tempfile.mkstemp(dir=out_dir, prefix=".entry-", suffix=".tmp")
    try:
        os.chmod(tmp_path, 0o644)
        with os.fdopen(fd, "wb") as f:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        os.chmod(tmp_path, 0o644)
        final_path = os.path.join(out_dir, "entry.txt")
        os.replace(tmp_path, final_path)
        os.chmod(final_path, 0o644)
        mode = os.stat(final_path).st_mode & 0o777
        assert mode == 0o644, "final file mode must be 0644, got %o" % mode
    except BaseException:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
        raise

    with open(final_path, "rb") as f:
        read_back = f.read()
    assert read_back == data, "read-back mismatch"
    decoded = read_back.decode("utf-8")
    assert decoded == text, "read-back text mismatch"
    assert decoded == decoded.strip(), "read-back has stray whitespace"
    assert len(decoded) == len(text) and 1 <= len(decoded) <= 140

    print("chars: %d" % len(text))
    print("bytes: %d" % len(data))
    print("entry: %s" % text)


if __name__ == "__main__":
    main()
