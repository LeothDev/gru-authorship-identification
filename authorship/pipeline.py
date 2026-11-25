"""Training and held-out evaluation with saved provenance and preprocessing."""

import importlib.metadata
import json
import platform
from pathlib import Path

import lightning as L
import torch
from lightning.pytorch.loggers import CSVLogger
from torch.utils.data import DataLoader

from .data import digest, read_rows, save_json, tokenize
from .embeddings import GutendexDataset, load_glove
from .model import GRUNN


def load_prepared(directory):
    directory = Path(directory)
    metadata = json.loads((directory / "metadata.json").read_text(encoding="utf-8"))
    for name, expected in metadata["files"].items():
        if digest(directory / name) != expected:
            raise ValueError(f"Prepared file changed: {name}; prepare a fresh dataset")
    labels = json.loads((directory / "labels.json").read_text(encoding="utf-8"))
    return read_rows(directory / "train.csv"), read_rows(directory / "test.csv"), labels, metadata


def make_dataset(rows, labels, glove_path, config):
    vocabulary = {word for row in rows for word in tokenize(row["Paragraphs"], set(config["stop_words"]))[:config["sequence_length"]]}
    glove = load_glove(glove_path, config["input_size"], vocabulary)
    return GutendexDataset(rows, labels, glove, config["sequence_length"], set(config["stop_words"]))


def train(args):
    train_rows, _, labels, metadata = load_prepared(args.data)
    stop_words = []
    if not args.keep_stopwords:
        from nltk.corpus import stopwords
        try:
            stop_words = sorted(stopwords.words("english"))
        except LookupError as error:
            raise ValueError("Install English stopwords: python -m nltk.downloader stopwords; or use --keep-stopwords") from error
    if min(args.embedding_dim, args.sequence_length, args.hidden_size, args.num_layers, args.batch_size, args.epochs) < 1 or args.lr <= 0:
        raise ValueError("Model sizes, batch size, epochs and learning rate must be positive")
    config = {"input_size": args.embedding_dim, "hidden_size": args.hidden_size,
              "num_layers": args.num_layers, "num_classes": len(labels), "lr": args.lr,
              "sequence_length": args.sequence_length, "stop_words": stop_words,
              "batch_size": args.batch_size, "epochs": args.epochs, "seed": args.seed,
              "glove_sha256": digest(args.glove), "labels": labels, "dataset": metadata,
              "python": platform.python_version(),
              "packages": {name: importlib.metadata.version(name) for name in ("torch", "lightning", "numpy", "nltk")}}
    dataset = make_dataset(train_rows, labels, args.glove, config)
    output = Path(args.output)
    output.mkdir(parents=True, exist_ok=False)
    save_json(output / "config.json", config)
    L.seed_everything(args.seed, workers=True)
    loader = DataLoader(dataset, batch_size=args.batch_size, shuffle=True, num_workers=0)
    model = GRUNN(**{key: config[key] for key in ("input_size", "hidden_size", "num_layers", "num_classes", "lr")})
    trainer = L.Trainer(max_epochs=args.epochs, accelerator=args.accelerator, devices=1,
                        deterministic=True, logger=CSVLogger(str(output), name="logs"),
                        enable_checkpointing=False, log_every_n_steps=1)
    trainer.fit(model, loader)
    # A plain state_dict supports restricted loading and avoids pickled model objects.
    torch.save({key: value.detach().cpu() for key, value in model.state_dict().items()}, output / "model.pt")
    save_json(output / "model.sha256.json", {"sha256": digest(output / "model.pt")})
    print(f"Saved final-epoch model and configuration to {output}")


def load_trained_model(run, glove_path):
    """Restore saved weights and settings without needing the source dataset."""
    run = Path(run)
    config = json.loads((run / "config.json").read_text(encoding="utf-8"))
    if digest(glove_path) != config["glove_sha256"]:
        raise ValueError("GloVe file does not match the training run")
    expected = json.loads((run / "model.sha256.json").read_text(encoding="utf-8"))["sha256"]
    if digest(run / "model.pt") != expected:
        raise ValueError("Model checkpoint changed")
    model = GRUNN(**{key: config[key] for key in ("input_size", "hidden_size", "num_layers", "num_classes", "lr")})
    model.load_state_dict(torch.load(run / "model.pt", map_location="cpu", weights_only=True))
    model.eval()
    return model, config, expected


def evaluate(args):
    model, config, expected = load_trained_model(args.run, args.glove)
    _, rows, labels, metadata = load_prepared(args.data)
    if labels != config["labels"] or metadata != config["dataset"]:
        raise ValueError("Dataset does not match the training run")
    dataset = make_dataset(rows, labels, args.glove, config)
    matrix = torch.zeros(len(labels), len(labels), dtype=torch.long)
    predictions = []
    with torch.inference_mode():
        for paragraphs, authors in DataLoader(dataset, batch_size=config["batch_size"], shuffle=False):
            predicted = model(paragraphs).argmax(dim=1)
            for actual, guess in zip(authors.tolist(), predicted.tolist()):
                matrix[actual, guess] += 1
                predictions.append(guess)
    output = Path(args.output)
    output.mkdir(parents=True, exist_ok=False)
    import csv
    with (output / "predictions.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["row_id", "author", "predicted_author"])
        for row, predicted in zip(rows, predictions):
            writer.writerow([row["row_id"], row["Author"], labels[predicted]])
    metrics = {"accuracy": matrix.diag().sum().item() / len(rows), "test_rows": len(rows),
               "labels": labels, "confusion_matrix": matrix.tolist(),
               "confusion_matrix_axes": "rows=true, columns=predicted",
               "split": metadata["split"], "model_sha256": expected}
    save_json(output / "metrics.json", metrics)
    print(json.dumps(metrics, indent=2))
