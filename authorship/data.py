"""Dataset preparation; no model dependencies are needed for this stage."""

import csv
import hashlib
import json
import random
import string
from collections import Counter, defaultdict
from pathlib import Path


def digest(path):
    result = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            result.update(block)
    return result.hexdigest()


def save_json(path, value):
    Path(path).write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def read_rows(path, encoding="utf-8", legacy=False):
    """Legacy mode is only for single-line paragraphs followed by a comma-free author."""
    rows = []
    with Path(path).open(encoding=encoding, newline="") as stream:
        if legacy:
            if stream.readline().strip() != "Paragraphs,Author":
                raise ValueError("Legacy CSV must begin with Paragraphs,Author")
            for number, line in enumerate(stream, 2):
                line = line.rstrip("\r\n")
                if not line:
                    continue
                text, separator, author = line.rpartition(",")
                if not separator or not author.strip():
                    raise ValueError(f"Invalid legacy row {number}")
                if text.startswith('"') and text.endswith('"'):
                    text = text[1:-1]
                rows.append({"Paragraphs": text, "Author": author})
        else:
            reader = csv.DictReader(stream, strict=True)
            if not reader.fieldnames or not {"Paragraphs", "Author"}.issubset(reader.fieldnames):
                raise ValueError("CSV requires Paragraphs and Author columns (optional: Book)")
            for row in reader:
                if None in row or any(value is None for value in row.values()):
                    raise ValueError(f"Malformed CSV near line {reader.line_num}; use --legacy-csv only for the archived format")
                rows.append(row)
    if not rows:
        raise ValueError("Dataset is empty")
    for number, row in enumerate(rows, 1):
        if not row["Author"].strip() or not row["Paragraphs"].strip():
            raise ValueError(f"Empty paragraph or author in data row {number}")
        row["Author"] = row["Author"].strip()
        row["row_id"] = int(row.get("row_id", number))
    return rows


def tokenize(text, stop_words=()):
    # Preserve the original order: lowercase, delete punctuation, remove stopwords.
    return [word for word in text.lower().translate(str.maketrans("", "", string.punctuation)).split()
            if word not in stop_words]


def split_rows(rows, test_fraction=0.2, seed=3, group_by_book=False):
    if not 0 < test_fraction < 1:
        raise ValueError("test_fraction must be between zero and one")
    by_author = defaultdict(list)
    book_authors = {}
    for row in rows:
        by_author[row["Author"]].append(row)
        if group_by_book and row.get("Book"):
            previous = book_authors.setdefault(row["Book"], row["Author"])
            if previous != row["Author"]:
                raise ValueError("Each Book identifier must belong to a single author")
    if len(by_author) < 2:
        raise ValueError("Authorship classification requires at least two authors")
    train, test = [], []
    rng = random.Random(seed)
    for author, author_rows in sorted(by_author.items()):
        if group_by_book:
            if any(not row.get("Book", "").strip() for row in author_rows):
                raise ValueError("Book splitting requires a nonempty Book column for every row")
            grouped = defaultdict(list)
            for row in author_rows:
                grouped[row["Book"]].append(row)
            units = [grouped[key] for key in sorted(grouped)]
        else:
            units = [[row] for row in author_rows]
        if len(units) < 2:
            raise ValueError(f"Author {author!r} needs at least two {'books' if group_by_book else 'paragraphs'}")
        rng.shuffle(units)
        count = min(len(units) - 1, max(1, round(len(units) * test_fraction)))
        test.extend(row for unit in units[:count] for row in unit)
        train.extend(row for unit in units[count:] for row in unit)
    rng.shuffle(train)
    rng.shuffle(test)
    return train, test


def write_rows(path, rows):
    fields = ["row_id", "Paragraphs", "Author", "Book"]
    with Path(path).open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def prepare(args):
    rows = read_rows(args.input, args.encoding, args.legacy_csv)
    train, test = split_rows(rows, args.test_fraction, args.seed, args.group_by_book)
    # Refuse reuse: stale splits and checkpoints must never be mixed accidentally.
    output = Path(args.output)
    output.mkdir(parents=True, exist_ok=False)
    write_rows(output / "train.csv", train)
    write_rows(output / "test.csv", test)
    labels = sorted({row["Author"] for row in rows})
    save_json(output / "labels.json", labels)
    train_text = {row["Paragraphs"] for row in train}
    metadata = {
        "source": str(Path(args.input).resolve()), "source_sha256": digest(args.input),
        "encoding": args.encoding, "legacy_csv": args.legacy_csv,
        "seed": args.seed, "test_fraction": args.test_fraction,
        "split": "author-stratified book" if args.group_by_book else "author-stratified paragraph",
        "rows": len(rows), "train_rows": len(train), "test_rows": len(test),
        "authors": dict(sorted(Counter(row["Author"] for row in rows).items())),
        "test_rows_with_exact_text_in_train": sum(row["Paragraphs"] in train_text for row in test),
        "files": {name: digest(output / name) for name in ("train.csv", "test.csv", "labels.json")},
    }
    save_json(output / "metadata.json", metadata)
    print(json.dumps(metadata, indent=2))
