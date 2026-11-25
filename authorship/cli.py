"""Command-line entry points. Heavy dependencies load only when needed."""

import argparse


def main():
    parser = argparse.ArgumentParser(description="Prepare, train, evaluate, and predict with the original GloVe/GRU approach")
    sub = parser.add_subparsers(dest="command", required=True)
    prepare = sub.add_parser("prepare", help="Validate source CSV and save reproducible author-stratified splits")
    prepare.add_argument("--input", required=True)
    prepare.add_argument("--output", required=True)
    prepare.add_argument("--encoding", default="utf-8")
    prepare.add_argument("--legacy-csv", action="store_true")
    prepare.add_argument("--group-by-book", action="store_true")
    prepare.add_argument("--test-fraction", type=float, default=0.2)
    prepare.add_argument("--seed", type=int, default=3)
    train = sub.add_parser("train", help="Train a final-epoch GRU without consulting the test set")
    train.add_argument("--data", required=True)
    train.add_argument("--glove", required=True)
    train.add_argument("--output", required=True)
    train.add_argument("--embedding-dim", type=int, default=100)
    train.add_argument("--hidden-size", type=int, default=128)
    train.add_argument("--num-layers", type=int, default=2)
    train.add_argument("--sequence-length", type=int, default=50)
    train.add_argument("--batch-size", type=int, default=10)
    train.add_argument("--epochs", type=int, default=10)
    train.add_argument("--lr", type=float, default=0.001)
    train.add_argument("--seed", type=int, default=3)
    train.add_argument("--keep-stopwords", action="store_true")
    train.add_argument("--accelerator", choices=["auto", "cpu", "gpu"], default="auto")
    evaluate = sub.add_parser("evaluate", help="Evaluate a saved model on its held-out split on CPU")
    evaluate.add_argument("--data", required=True)
    evaluate.add_argument("--glove", required=True)
    evaluate.add_argument("--run", required=True)
    evaluate.add_argument("--output", required=True)
    predict = sub.add_parser("predict", help="Classify text once or interactively using saved weights")
    predict.add_argument("--run", required=True)
    predict.add_argument("--glove", required=True)
    predict.add_argument("--text", help="Classify once; omit to open the console prompt")
    predict.add_argument("--top-k", type=int, default=3)
    args = parser.parse_args()
    try:
        if args.command == "prepare":
            from .data import prepare as execute
        elif args.command == "predict":
            from .predict import predict as execute
        else:
            from . import pipeline
            execute = getattr(pipeline, args.command)
        execute(args)
    except (ValueError, OSError) as error:
        parser.exit(2, f"Error: {error}\n")
