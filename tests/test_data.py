import tempfile
import unittest
from pathlib import Path

from authorship.data import read_rows, split_rows, tokenize, write_rows


class DataTests(unittest.TestCase):
    def test_legacy_import_preserves_quotes_and_commas(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "legacy.csv"
            path.write_text('Paragraphs,Author\n"A "quoted" phrase, with commas",Alice.txt\n', encoding="utf-8")
            rows = read_rows(path, legacy=True)
            self.assertEqual(rows[0]["Paragraphs"], 'A "quoted" phrase, with commas')
            self.assertEqual(rows[0]["Author"], "Alice.txt")
            clean = Path(folder) / "clean.csv"
            rows[0]["row_id"] = 42
            write_rows(clean, rows)
            self.assertEqual(read_rows(clean), [{**rows[0], "Book": ""}])

    def test_split_is_repeatable_disjoint_and_keeps_all_authors(self):
        rows = [{"Author": author, "Paragraphs": str(i), "row_id": f"{author}{i}"}
                for author in ("a", "b") for i in range(10)]
        train, test = split_rows(rows)
        self.assertEqual((train, test), split_rows(rows))
        self.assertEqual(len(train), 16)
        self.assertEqual(len(test), 4)
        self.assertFalse({r["row_id"] for r in train} & {r["row_id"] for r in test})
        self.assertEqual({r["Author"] for r in test}, {"a", "b"})

    def test_book_split_never_shares_books(self):
        rows = [{"Author": author, "Paragraphs": str(i), "Book": f"{author}{book}"}
                for author in ("a", "b") for book in range(3) for i in range(2)]
        train, test = split_rows(rows, group_by_book=True)
        self.assertFalse({r["Book"] for r in train} & {r["Book"] for r in test})
        with self.assertRaises(ValueError):
            split_rows([{**row, "Book": "same"} for row in rows], group_by_book=True)

    def test_invalid_inputs_fail(self):
        rows = [{"Author": "a", "Paragraphs": "x"}, {"Author": "b", "Paragraphs": "y"}]
        with self.assertRaises(ValueError):
            split_rows(rows)
        with self.assertRaises(ValueError):
            split_rows(rows, test_fraction=1)
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "bad.csv"
            path.write_text("Paragraphs,Author\nx,a,unexpected\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                read_rows(path)

    def test_original_preprocessing_order(self):
        self.assertEqual(tokenize("The author's BOOK, isn't blue!", {"the", "isnt"}), ["authors", "book", "blue"])


if __name__ == "__main__":
    unittest.main()
