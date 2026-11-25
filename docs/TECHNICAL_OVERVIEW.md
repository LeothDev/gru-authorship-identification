# Technical overview

This page describes the original 2024 implementation. See the [pipeline guide](PIPELINE.md) for the maintained adaptation and its deliberate changes.

This overview is based on the checked-in source. It does not infer results from the external report, slides, or spreadsheet.

## Data preparation

`original/Gutendex/gutendex.py` contains functions for fetching metadata, extracting plain-text URLs, creating author directories, and downloading books. The collector queries a historical API endpoint and selects up to four text resources per author. Its main block does not run the pipeline automatically.

The snapshot includes several preparation experiments rather than one unified pipeline:

- `original/Gutendex/GetParagraphs&CSV/getParagraphs.py` contains text cleaning, splitting, padding, and extraction helpers.
- `original/raw_paragraphs.py` and `original/extract_1000.py` depend on an absent `preprocessingUtils` module.
- `original/Gutendex/GetParagraphs&CSV/getCSV.py` writes paragraph/author rows from per-author text files.
- `original/get paragraphs/` contains an earlier CSV conversion experiment with machine-specific paths.
- Three ZIP archives retain paragraph variants named `115`, `145`, and `latin-1`. Their names alone do not establish which variant produced the final experiment.

`original/main/rawCSV.csv` has `Paragraphs` and `Author` columns. The training entry point instead expects a generated `rawCSV-OHE.csv`, with the paragraph followed by one-hot author columns. `writeCSV()` in `utilsEmbedding.py` implements that conversion but is not invoked by its main block.

## Model and training configuration

| Setting | Value in `original/main/main.py` |
| --- | --- |
| Input representation | GloVe, 100 dimensions per word |
| Paragraph sequence length | 50 words after preprocessing |
| Recurrent model | GRU, 2 layers |
| Hidden size | 128 |
| Classifier | Linear layer over the last GRU output |
| Output classes | 40, hard-coded |
| Batch size | 10 |
| Optimizer | Adam |
| Learning rate | 0.001 |
| Epochs | 10 |
| Train/test split | 80% / 20%, `random_state=3` |
| Training framework | Lightning |
| Evaluation | Paragraph-level accuracy |

The dataset wrapper tokenizes paragraphs by whitespace and returns embedded tokens with one-hot author targets. The embedding utility defines a zero padding vector and a mean GloVe vector for unknown words, although its lookup behavior needs correction before relying on the latter.

## What the evaluation can establish

The entry point splits rows at paragraph level. It does not group by book, and does not request a stratified split. Paragraphs from the same source book can therefore appear in both training and test sets; this setup does not establish generalization to unseen books. There is no separate validation split in this entry point.

The model's final output is an author class. No recommendation engine is implemented in these training files. No checkpoint, local metrics export, or verified final accuracy is included in this snapshot, so this documentation makes no performance claim.
