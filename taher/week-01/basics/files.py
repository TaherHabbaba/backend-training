"""files.py - text files, JSON, `with`, pathlib.

Replace each `...` line with your code, then run:  python files.py
The checks at the bottom use a temporary folder, so nothing is left on your disk.
"""
import json
import tempfile
from pathlib import Path


# Exercise 1 (write a text file)
def write_lines(path, lines):
    """Write each string in `lines` to the file, one per line (end each with \\n).
    Use `with open(...)`."""
    with open(path, "w") as f:
        for line in lines:
            f.write(line + "\n")


# Exercise 2 (read a text file)
def read_lines(path):
    """Return the lines of the file as a list of strings WITHOUT the trailing \\n."""
    with open(path) as f:
        return [line.rstrip("\n") for line in f]


# Exercise 3 (append)
def append_line(path, line):
    """Add one line to the END of the file without erasing it (mode "a")."""
    with open(path, "a") as f:
        f.write(line + "\n")


# Exercise 4 (JSON)
def save_json(path, data):
    """Write `data` (a dict/list) to the file as JSON."""
    with open(path, "w") as f:
        json.dump(data, f)


def load_json(path):
    """Read the JSON file and return the Python object."""
    with open(path) as f:
        return json.load(f)


# Exercise 5 (pathlib)
def count_by_suffix(folder):
    """`folder` is a pathlib.Path. Return a dict {suffix: how many files}
    for the files directly inside it (ignore sub-folders).
    Files "a.txt", "b.txt", "c.py" -> {".txt": 2, ".py": 1}
    Hints: folder.iterdir(), p.is_file(), p.suffix"""
    counts = {}
    for p in folder.iterdir():
        if p.is_file():
            counts[p.suffix] = counts.get(p.suffix, 0) + 1
    return counts


with tempfile.TemporaryDirectory() as tmp:
    base = Path(tmp)

    notes = base / "notes.txt"
    write_lines(notes, ["one", "two"])
    assert read_lines(notes) == ["one", "two"], "ex1/ex2"
    append_line(notes, "three")
    assert read_lines(notes) == ["one", "two", "three"], "ex3"

    data_file = base / "data.json"
    save_json(data_file, {"name": "Taher", "langs": ["python", "sql"]})
    assert load_json(data_file) == {"name": "Taher", "langs": ["python", "sql"]}, "ex4"

    (base / "a.txt").write_text("x")
    (base / "c.py").write_text("x")
    (base / "sub").mkdir()
    (base / "sub" / "ignored.md").write_text("x")
    # files in the folder now: notes.txt, data.json, a.txt, c.py (+ sub folder)
    assert count_by_suffix(base) == {".txt": 2, ".json": 1, ".py": 1}, "ex5"

print("files.py: all exercises passed")
