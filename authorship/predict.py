"""Console inference using saved GRU weights, labels, and preprocessing."""

import numpy as np
import torch

from .data import tokenize
from .embeddings import load_glove
from .pipeline import load_trained_model


class AuthorPredictor:
    def __init__(self, run, glove_path):
        self.model, self.config, _ = load_trained_model(run, glove_path)
        # Keep the full vocabulary once for arbitrary subsequent console inputs.
        self.glove = load_glove(glove_path, self.config["input_size"], vocabulary=None)
        self.stop_words = set(self.config["stop_words"])

    def classify(self, text, top_k=3):
        if top_k < 1:
            raise ValueError("--top-k must be at least 1")
        words = tokenize(text, self.stop_words)
        if not words:
            raise ValueError("Enter text containing words after punctuation and stopword removal")
        used = words[:self.config["sequence_length"]]
        unknown = sum(word not in self.glove for word in used)
        padded = used + ["<PAD>"] * (self.config["sequence_length"] - len(used))
        vectors = np.stack([self.glove.get(word, self.glove["<UNK>"]) for word in padded])
        with torch.inference_mode():
            scores = self.model(torch.from_numpy(vectors).unsqueeze(0)).softmax(dim=1)[0]
        values, indices = scores.topk(min(top_k, len(self.config["labels"])))
        return {"tokens": len(words), "used_tokens": len(used), "unknown_tokens": unknown,
                "rankings": [{"author": self.config["labels"][index], "score": score}
                             for score, index in zip(values.tolist(), indices.tolist())]}


def print_prediction(result):
    print(f"Predicted author: {result['rankings'][0]['author']}")
    for rank, entry in enumerate(result["rankings"], 1):
        print(f"  {rank}. {entry['author']}: {entry['score']:.2%}")
    print(f"Used {result['used_tokens']} of {result['tokens']} processed words; "
          f"{result['unknown_tokens']} missing from GloVe.")


def predict(args):
    if args.top_k < 1:
        raise ValueError("--top-k must be at least 1")
    print("Loading saved weights and GloVe embeddings...")
    predictor = AuthorPredictor(args.run, args.glove)
    print("Scores are uncalibrated model outputs. The model always chooses among its trained authors.")
    if args.text is not None:
        print_prediction(predictor.classify(args.text, args.top_k))
        return
    print("Enter one paragraph per line. Type :quit to exit (or press Ctrl+C).")
    while True:
        try:
            text = input("Text> ")
        except (EOFError, KeyboardInterrupt):
            print()
            return
        if text.strip() == ":quit":
            return
        try:
            print_prediction(predictor.classify(text, args.top_k))
        except ValueError as error:
            print(f"Error: {error}")
