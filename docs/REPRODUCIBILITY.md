# Reproduction and publication notes

This page describes the **unchanged 2024 snapshot** in `original/`. The maintained adaptation resolves its execution blockers separately; use the [pipeline guide](PIPELINE.md) to run that version. Neither version's training has been executed in this cleanup environment.

## Current state

The repository preserves an academic working snapshot, not a packaged application. Training was not run during the documentation cleanup. There is no original dependency lockfile or recorded environment, and installing current library versions does not establish compatibility with the 2024 experiments.

Imports identify these third-party packages: `torch`, `lightning`, `torchmetrics`, `pandas`, `numpy`, `scikit-learn`, `nltk`, and `httpx`. NLTK English stopwords are also needed. This is an inventory, not a tested installation specification.

## Known execution blockers and limitations

| Area | Evidence in the snapshot | Work needed for a runnable derivative |
| --- | --- | --- |
| Model import | `main.py` imports `GRUNN`, but the model file is named `GRUNN` without `.py` | Provide an importable module in a separate working copy |
| Training input | `rawCSV-OHE.csv` is absent | Generate one-hot author columns from the source CSV and verify CSV parsing, row counts, and class mapping |
| Embeddings | `utilsEmbedding.py` expects `../glove.6B/glove.6B.100d.txt` relative to the working directory | Supply the embeddings and check dimensions |
| Stopwords | English NLTK corpus data is not bundled | Install the corpus in the reproduction environment |
| Source book collection | Book and metadata folders are absent | Reconstruct them if rebuilding the corpus; check the historical API and its response schema first |
| Earlier preprocessing | Root scripts import absent `preprocessingUtils` | Recover the module from history or adapt the available helper functions in a separate copy |
| Paths | Scripts mix working-directory-relative paths and a developer's absolute Windows paths | Configure paths explicitly before running any data writer |
| Classes and metrics | Model dimensions and metric configuration assume 40 classes; the metric receives one-hot targets | Verify the actual label count and adapt metric targets/device handling for the selected library versions |
| Unknown words | The fallback uses the padding vector; the explicit unknown branch contains the key `'<UNK'` | Review and correct lookup behavior before interpreting new results |
| Evaluation device | Evaluation moves input tensors to the selected device without explicitly moving the model there | Place the model and inputs on the same device |
| Legacy helpers | `saveGloveBin()` calls `.save()` on a dictionary; the deprecated spelling helper is decorated with `DeprecationWarning` and references an unavailable spellchecker | Avoid these helpers or repair them in the derivative |

## Suggested reproduction workflow

1. Copy `original/` to a separate workspace so experiments leave the preserved snapshot intact.
2. Select compatible Python and library versions and record the environment. No exact original versions can be inferred from this checkout.
3. Resolve the model filename and missing inputs listed above. When running from the copied `main/` directory, the existing embedding path resolves to a sibling `glove.6B/` directory.
4. Validate the source CSV's encoding and quoting, then generate the one-hot CSV. Confirm the label count rather than assuming it matches the hard-coded 40 outputs.
5. Check a single dataset item, a batch, a forward pass, loss, and metric before launching training.
6. Train and save configuration, split identifiers, environment, checkpoint, and metrics together. For an evaluation on unseen books, retain book identifiers and split by book.

These are repair steps, not a tested quick-start command. The original sources remain unchanged so future reproduction work can be reviewed separately.

## Before making the repository public

- Review redistribution permissions for the PDFs and `Reuter-50_50.zip` in `original/References/`, and for the literary text in the paragraph archives and CSV. The repository does not record enough licensing information to establish permission for every bundled item.
- Confirm with the team that the report, slides, spreadsheet, and repository may be shared. Review the documents' access settings and contents; their links are preserved, not validated.
- Agree on a code license with the contributors if reuse is intended. This cleanup does not grant a license to team or third-party work.
- Review Git history as well as the current tree before publication. Moving a file into `original/` does not remove it from a public checkout or its history.

The repository visibility and external document sharing settings have not been changed.
