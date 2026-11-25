# Preservation record

The presentation cleanup starts from Git commit `7d58855` and keeps its complete tracked file set under `original/`. Files retain their original contents and relative paths, including the original README and `.gitignore`. No source, dataset, reference, or document pointer was discarded.

The root README and ignore rules are new presentation and housekeeping files. The `authorship/` package, packaging metadata, tests, and CI workflow are a subsequent runnable adaptation of the team's approach. The original directory remains an archival snapshot. Existing imports and relative paths there retain their historical behavior when used with the same working-directory layout; pre-existing missing files are documented separately.

## Verify file contents

`original-files.sha256.json` records the path and SHA-256 digest of every tracked file immediately before the cleanup.

For a portable check, run `python scripts/verify_original.py` (Python standard library only). Git attributes disable line-ending conversion inside `original/` so the snapshot also retains its exact bytes after cloning on another platform.

Alternatively, from the repository root, this PowerShell snippet checks all preserved files without importing or executing project code:

```powershell
$manifest = Get-Content -LiteralPath docs/original-files.sha256.json -Raw | ConvertFrom-Json
foreach ($entry in $manifest) {
    $path = Join-Path original $entry.path
    $actual = (Get-FileHash -LiteralPath $path -Algorithm SHA256).Hash.ToLowerInvariant()
    if ($actual -ne $entry.sha256) {
        throw "Content changed: $($entry.path)"
    }
}
"Verified $($manifest.Count) original files."
```

## Inspect authorship and history

The cleanup does not rewrite history or create replacement authorship records. Git author identities can be inspected with:

```shell
git shortlog -sn 7d58855
git log --follow -- original/main/main.py
```

After committing the reorganization, Git can follow unchanged files across the move. Before that commit, use their original paths with `git log`. Names and comments inside the files are preserved; no individual contribution breakdown was invented.
