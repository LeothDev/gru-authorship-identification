# Authorship Identification

A collaborative bachelor's degree AI Lab project exploring authorship classification from literary text, developed in April–May 2024.

The project brings together book collection, paragraph preparation, GloVe word embeddings, and a recurrent neural network built with PyTorch and Lightning. Its training code predicts an author from a paragraph; the project history also records an interest in book recommendation.

The maintained implementation is in `authorship/`; the unchanged 2024 coursework is in `original/`. The pipeline supports dataset preparation, training, evaluation, and interactive author prediction.

## Run the pipeline

Use Python 3.10 or newer in a virtual environment, from the repository root. Download and extract `glove.6B.100d.txt` from the [GloVe project](https://nlp.stanford.edu/projects/glove/) into `glove.6B/` before training.

```shell
python -m pip install -e .
python -m nltk.downloader stopwords
python -m authorship prepare --input original/main/rawCSV.csv --legacy-csv --output data/processed/default
python -m authorship train --data data/processed/default --glove glove.6B/glove.6B.100d.txt --output runs/default
python -m authorship evaluate --data data/processed/default --glove glove.6B/glove.6B.100d.txt --run runs/default --output runs/default/evaluation
python -m authorship predict --run runs/default --glove glove.6B/glove.6B.100d.txt
```

Training automatically saves model weights to `runs/default/model.pt`. The `predict` command reloads them and opens an interactive text prompt; type `:quit` to exit. Add `--text "Your paragraph here"` for a single prediction. A trained run is required; pretrained weights are not bundled.

No books or embeddings are downloaded automatically. See the [pipeline guide](docs/PIPELINE.md) for inputs, outputs, configuration, and changes from the original implementation.

## Tests

```shell
python -m unittest discover -s tests -v
python scripts/verify_original.py
```

The test suite includes a tiny synthetic train/save/reload/predict round trip without downloading GloVe. GitHub Actions installs model dependencies and runs the tests on CPU. Local Python execution was unavailable during this revision, so the suite and training have not yet been verified; no trained accuracy result is claimed.

## Approach

1. Collect book metadata and text using the historical Gutendex collection scripts.
2. Prepare paragraphs and associate each paragraph with an author.
3. Lowercase text, remove punctuation and English stopwords, and pad or truncate to 50 words.
4. Represent words with 100-dimensional GloVe embeddings.
5. Train a two-layer GRU followed by a linear author classifier.
6. Evaluate paragraph-level classification accuracy on a held-out split.

These steps describe the original approach retained by the maintained pipeline. See the [technical overview](docs/TECHNICAL_OVERVIEW.md) for the original configuration and evaluation caveats. No verified accuracy figure is available in the local repository.

## Repository guide

| Location | Contents |
| --- | --- |
| [`authorship/`](authorship/) | Maintained preparation, GloVe, dataset, GRU, training, evaluation, and CLI modules |
| [`tests/`](tests/) | Data validation tests and a synthetic train/save/reload/evaluate integration test |
| [`scripts/`](scripts/) | Standalone original-file checksum verification |
| [`original/main/`](original/main/) | Dataset wrapper, embeddings, GRU model, training and evaluation code, and source CSV |
| [`original/Gutendex/`](original/Gutendex/) | Book collection, author list, and paragraph/CSV utilities |
| [`original/get paragraphs/`](original/get%20paragraphs/) | Early CSV extraction experiment and small sample inputs |
| [`original/`](original/) | Original paragraph archives, root scripts, README, ignore rules, and document link files |
| [`original/References/`](original/References/) | Papers, web shortcuts, and a Reuters dataset archive collected during the project |
| [`docs/`](docs/) | Technical explanation, reproduction notes, and preservation record |

## Report, slides, and experiment log

The original repository stores links rather than local exports of these documents:

- [Project report](https://docs.google.com/document/d/1WignvzOSfJXgFKMUMQqfKPcE0-yZ6NuwnfKwGu8kLAQ/edit)
- [Presentation slides](https://docs.google.com/presentation/d/17ALLilCv-aCwCmRY1eK-b8dkq3k_uK7XwI1YwGUTrOk/edit?usp=sharing)
- [Experiment spreadsheet](https://docs.google.com/spreadsheets/d/1Xd-bXzA2C4peX_xyB20y7lE0qKPD2TroIIWlw-ngr28/edit?usp=sharing)

Access depends on the documents' sharing settings. Their contents and availability have not been verified as part of this cleanup.

## Team and provenance

This was a team project. Contributor names recorded in Git history are **LeothDev**, **ang**, **walter**, and **LucaDev**; the history and source comments retain the original attribution. These are Git author identities, not a claim about each person's role.

Every file tracked before the presentation cleanup is preserved byte-for-byte in `original/`, including its relative path within that snapshot. The [preservation record](docs/PRESERVATION.md) explains how to inspect and verify it. The maintained pipeline adapts the original implementation separately; it does not replace the original work or imply that new experiments were run in 2024.

## Reuse and publication

No project license was present in the original checkout, and none has been added. Bundled papers, literary extracts, and third-party datasets have their own rights and terms. Before making this repository public, review those materials for redistribution and confirm that the linked team documents are suitable for public access. See the specific outstanding items in the [reproduction and publication notes](docs/REPRODUCIBILITY.md#before-making-the-repository-public).
