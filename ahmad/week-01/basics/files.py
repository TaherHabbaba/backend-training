import json
from pathlib import Path


def write_note(path: Path, content: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        f.write(content)
    return path


def read_note(path: Path) -> str:
    with path.open("r", encoding="utf-8") as f:
        return f.read()


def save_json_report(path: Path, payload: dict) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)
    return path


def load_json_report(path: Path) -> dict:
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


if __name__ == "__main__":
    tmp_dir = Path("ahmad/week-01/basics/_tmp_test")
    txt_file = tmp_dir / "note.txt"
    json_file = tmp_dir / "report.json"

    write_note(txt_file, "مرحباً بمنصة التبرعات")
    assert read_note(txt_file) == "مرحباً بمنصة التبرعات"

    sample = {"campaign": "Relief", "total": 1250}
    save_json_report(json_file, sample)
    assert load_json_report(json_file) == sample

    # تنظيف ملفات الاختبار المؤقتة
    for p in (txt_file, json_file):
        if p.exists():
            p.unlink()
    if tmp_dir.exists():
        tmp_dir.rmdir()
