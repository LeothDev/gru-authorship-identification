"""A real tiny train/save/reload/evaluate round trip; no external downloads."""

import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from authorship.data import write_rows


@unittest.skipUnless(all(importlib.util.find_spec(name) for name in ("torch", "lightning", "numpy")),
                     "Install project dependencies for the training integration test")
class PipelineTests(unittest.TestCase):
    def test_training_and_evaluation_round_trip(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            source = root / "source.csv"
            write_rows(source, [{"row_id": i + offset, "Paragraphs": text, "Author": author}
                                for author, text, offset in (("a", "red red unknown", 0), ("b", "blue blue unknown", 10))
                                for i in range(1, 7)])
            glove = root / "glove.txt"
            glove.write_text("red 1 0\nblue 0 1\n", encoding="utf-8")

            def command(*args, success=True, input_text=None):
                result = subprocess.run([sys.executable, "-m", "authorship", *map(str, args)], capture_output=True, text=True, input=input_text)
                self.assertEqual(result.returncode == 0, success, result.stdout + result.stderr)
                return result

            data, run, result = root / "data", root / "run", root / "result"
            command("prepare", "--input", source, "--output", data)
            command("train", "--data", data, "--glove", glove, "--output", run,
                    "--embedding-dim", 2, "--hidden-size", 4, "--sequence-length", 4,
                    "--epochs", 1, "--batch-size", 4, "--keep-stopwords", "--accelerator", "cpu")
            command("evaluate", "--data", data, "--glove", glove, "--run", run, "--output", result)
            metrics = json.loads((result / "metrics.json").read_text())
            self.assertEqual(sum(map(sum, metrics["confusion_matrix"])), metrics["test_rows"])
            self.assertGreaterEqual(metrics["accuracy"], 0)
            self.assertLessEqual(metrics["accuracy"], 1)
            self.assertTrue((run / "model.pt").exists())
            predicted = command("predict", "--run", run, "--glove", glove,
                                "--text", "red blue unknown", "--top-k", 2)
            self.assertIn("Predicted author:", predicted.stdout)
            self.assertIn("1 missing from GloVe", predicted.stdout)
            prompted = command("predict", "--run", run, "--glove", glove,
                               input_text="!!!\nblue blue\n:quit\n")
            self.assertIn("Error: Enter text", prompted.stdout)
            self.assertIn("Predicted author:", prompted.stdout)
            command("predict", "--run", run, "--glove", glove, "--text", "!!!", success=False)
            from authorship.predict import AuthorPredictor
            predictor = AuthorPredictor(run, glove)
            first = predictor.classify("red blue unknown extra truncated", top_k=10)
            self.assertEqual(first["used_tokens"], 4)
            self.assertEqual(len(first["rankings"]), 2)
            self.assertEqual(first, predictor.classify("red blue unknown extra truncated", top_k=10))
            # Existing results cannot be overwritten; changed embeddings are rejected.
            command("evaluate", "--data", data, "--glove", glove, "--run", run, "--output", result, success=False)
            glove.write_text("red 0 0\nblue 0 1\n", encoding="utf-8")
            rejected = command("evaluate", "--data", data, "--glove", glove, "--run", run,
                               "--output", root / "wrong", success=False)
            self.assertIn("GloVe file does not match", rejected.stderr)

    def test_unknown_and_padding_vectors(self):
        from authorship.embeddings import GutendexDataset, load_glove
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "glove.txt"
            path.write_text("known 2 4\nother 4 6\n", encoding="utf-8")
            glove = load_glove(path, 2, {"known"})
            data = GutendexDataset([{"Author": "a", "Paragraphs": "known missing"}], ["a"], glove, 3, set())
            vectors, label = data[0]
            self.assertEqual(vectors.tolist(), [[2, 4], [3, 5], [0, 0]])
            self.assertEqual(label.item(), 0)


if __name__ == "__main__":
    unittest.main()
