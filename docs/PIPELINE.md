# Maintained pipeline

The `authorship/` package provides preparation, training, evaluation, and console prediction stages. It preserves the project's GloVe-to-GRU approach and keeps the historical sources unchanged in `original/`. This is a runnable adaptation intended for new experiments, not an exact reproduction of undocumented 2024 results.

## Installation and input

Use Python 3.10+ in a virtual environment, then install from the repository root:

```shell
python -m pip install -e .
python -m nltk.downloader stopwords
python -m authorship --help
```

The dependency ranges in `pyproject.toml` are compatibility constraints, not a tested lockfile. For GPU training, install the appropriate PyTorch build for your system. For offline use, provision dependencies, embeddings, and NLTK stopwords in advance. None of the pipeline stages fetch network resources. `--keep-stopwords` skips NLTK corpus use, but changes the original preprocessing.

The included `original/main/rawCSV.csv` was inspected as UTF-8: 40,000 single-line paragraphs, 40 author labels, and 1,000 paragraphs per author. It contains unescaped internal quotes, so use `--legacy-csv` for that file. Legacy mode splits each line at its final comma, removes outer paragraph quotes, and requires a comma-free author field. It is specific to the archived format, not a general CSV repair tool.

New datasets should be standard quoted UTF-8 CSV with `Paragraphs` and `Author` columns and, optionally, `Book`. Omit `--legacy-csv` for these. Use `--encoding` for an explicitly known alternative encoding; no replacement decoding is performed.

## Prepare

```shell
python -m authorship prepare --input original/main/rawCSV.csv --legacy-csv --output data/processed/default
```

Preparation saves valid UTF-8 `train.csv` and `test.csv`, a sorted `labels.json`, and `metadata.json` containing input and output hashes, row counts, author counts, split settings, and exact text overlap counts. Each author needs at least two paragraphs. Defaults are a per-author 80/20 split and seed 3; for the bundled dataset this yields 32,000 training and 8,000 test paragraphs.

The split is author-stratified, so every author occurs on both sides. To evaluate unseen books, provide unique book identifiers with at least two books per author and add `--group-by-book`. Book grouping applies within each author, and a book identifier cannot belong to multiple authors. The requested fraction is then applied to book counts, so paragraph counts may not be 80/20.

The archived CSV has no book identifiers. Its default paragraph split can place passages from the same book on both sides; it cannot demonstrate unseen-book generalization. Exact duplicate text overlap is reported, not silently removed.

## Train

Supply an extracted GloVe text file, then run:

```shell
python -m authorship train --data data/processed/default --glove glove.6B/glove.6B.100d.txt --output runs/default
```

Defaults preserve the original 100-dimensional vectors, 50-word sequences, 128 hidden units, two GRU layers, batch size 10, Adam learning rate 0.001, and 10 epochs. Use `train --help` to override these or select `--accelerator cpu`. Class count is inferred from the saved labels.

The entire GloVe file is scanned to compute the original intended mean unknown-word vector; only vocabulary vectors and the mean are retained in memory. Padding remains zero. Unknown words now use the unknown vector instead of accidentally sharing padding. This fix can change results relative to the original implementation.

Training saves:

- `model.pt`: final-epoch model weights, loaded with PyTorch's restricted `weights_only=True` mode.
- `config.json`: model settings, complete stopword list, author ordering, dataset metadata, embedding hash, seed, Python version, and package versions.
- `model.sha256.json`: checkpoint checksum.
- `logs/`: Lightning CSV training metrics.

Training uses integer class indices instead of one-hot targets for cross-entropy and computes accuracy from those indices. Device placement is delegated to Lightning. Seeds and deterministic execution are requested, but cross-platform bitwise equivalence is not promised. Training runs on one device.

The held-out test set is not used for epoch selection. The pipeline saves the final epoch, with no validation tuning or early stopping. The state dictionary is an inference checkpoint, not a resumable optimizer checkpoint. Failed runs can leave partial outputs; use a new output directory when retrying.

## Evaluate

```shell
python -m authorship evaluate --data data/processed/default --glove glove.6B/glove.6B.100d.txt --run runs/default --output runs/default/evaluation
```

Evaluation reloads weights on CPU and verifies the dataset, author labels, embedding hash, and checkpoint hash. It saves `metrics.json` with accuracy in the range 0–1 and a confusion matrix, plus `predictions.csv` with source row IDs, true authors, and predicted authors. Confusion matrix rows are true labels; columns are predictions, in the saved label order.

All three commands require a new output directory to avoid overwriting results. Prepared input hashes are checked before training and evaluation. These hashes catch accidental changes; they are not signatures or evidence of tamper resistance.

## Predict text in the console

After training has saved `model.pt`, `config.json`, and `model.sha256.json` in a run directory:

```shell
python -m authorship predict --run runs/default --glove glove.6B/glove.6B.100d.txt
```

Enter one paragraph per line at `Text>`. Use `:quit`, Ctrl+C, or end-of-input to exit. To classify a single text without opening the prompt:

```shell
python -m authorship predict --run runs/default --glove glove.6B/glove.6B.100d.txt --text "It was a quiet evening by the river." --top-k 5
```

Prediction restores saved weights, label ordering, sequence length, and stopwords, so neither the source CSV nor NLTK corpus downloads are needed. It checks the weights and embedding hashes. The complete GloVe vocabulary is loaded once per session to handle arbitrary text, which uses more memory than training's vocabulary-filtered loader.

Output shows the top author and ranked softmax scores, plus the number of processed words used and words missing from GloVe. Scores are uncalibrated and are not evidence of actual authorship: the model always chooses among its trained authors. Inputs longer than the saved sequence length use only the first processed words (50 by default); shorter inputs are padded as during training. Empty inputs after preprocessing are rejected. Training must run first; this repository does not contain pretrained weights.

## Verification

```shell
python -m unittest discover -s tests -v
```

Tests cover legacy quoting, preprocessing order, deterministic disjoint splits, book separation, invalid inputs, source row identity, unknown/padding vectors, and a tiny synthetic train/save/reload/evaluate/predict round trip. Synthetic vectors are generated inside the test; no GloVe download is needed. Model tests skip if model dependencies are unavailable; CI installs those dependencies before testing. `python scripts/verify_original.py` independently verifies the archived files using only the Python standard library.

The GitHub Actions workflow runs these tests on Python 3.11 with CPU PyTorch. It has been added but not run as part of this local change. Local checks verified the source CSV structure, original-file checksums, and documentation links. Python tests and actual training remain unverified here because this environment exposes inaccessible Windows Python aliases and network lookup prevented provisioning a temporary interpreter. No new accuracy result is claimed.

## Scope

The maintained pipeline starts with the included paragraph CSV or a user-supplied CSV. The original collection scripts and raw-book preparation experiments remain available for study; their historical API integrations have not been rewritten. Console inference is included; book recommendation and a graphical UI are outside this implementation.
