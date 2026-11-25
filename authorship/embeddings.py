"""GloVe loading and fixed-length paragraph vectors, adapted from utilsEmbedding.py."""

from pathlib import Path

import numpy as np
import torch

from .data import tokenize


def load_glove(path, dimension, vocabulary):
    vectors = {}
    total = np.zeros(dimension, dtype=np.float64)
    count = 0
    with Path(path).open(encoding="utf-8") as stream:
        for number, line in enumerate(stream, 1):
            fields = line.split()
            if len(fields) != dimension + 1:
                raise ValueError(f"GloVe line {number}: expected {dimension} dimensions")
            vector = np.asarray(fields[1:], dtype=np.float32)
            if not np.isfinite(vector).all():
                raise ValueError(f"Nonfinite GloVe vector at line {number}")
            total += vector
            count += 1
            if vocabulary is None or fields[0] in vocabulary:
                vectors[fields[0]] = vector
    if not count:
        raise ValueError("GloVe file is empty")
    # Match the original intended unknown vector without retaining the full dictionary.
    vectors["<UNK>"] = (total / count).astype(np.float32)
    vectors["<PAD>"] = np.zeros(dimension, dtype=np.float32)
    return vectors


class GutendexDataset(torch.utils.data.Dataset):
    def __init__(self, rows, labels, glove, sequence_length, stop_words):
        self.labels = {author: index for index, author in enumerate(labels)}
        self.examples = []
        for row in rows:
            words = tokenize(row["Paragraphs"], stop_words)[:sequence_length]
            words += ["<PAD>"] * (sequence_length - len(words))
            self.examples.append((words, self.labels[row["Author"]]))
        self.glove = glove

    def __len__(self):
        return len(self.examples)

    def __getitem__(self, index):
        words, author = self.examples[index]
        vectors = np.stack([self.glove.get(word, self.glove["<UNK>"]) for word in words])
        return torch.from_numpy(vectors), torch.tensor(author, dtype=torch.long)
