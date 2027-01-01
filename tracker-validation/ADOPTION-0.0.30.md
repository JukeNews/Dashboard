# Tracker Moon CLI — detached 0.0.30 source adoption proposal

**Status: source adoption prepared, not applied to Personal-Tracker.** The corrected optional Blood CLI has separate Linux x64 and native Windows x64 compatibility evidence. The existing web application remains authoritative.

## Target and release boundary

- Target only [Personal-Tracker main `a353bfd1d3bb151f226da9978d2668c74f879949`](https://github.com/JukeNews/Personal-Tracker/tree/a353bfd1d3bb151f226da9978d2668c74f879949), tree `dbfdc9635e39c0aaf169534e7c17392c08a8a810`. Proposed branch: `blood/moon-core-030-js-parity`; **not created**.
- Public GitHub Pages is enabled. Existing workflow history shows main-based Pages deployment; the Pages publishing configuration and external branch-preview hooks could not be established. Therefore, do not push the proposed branch until its deployment isolation is verified. Do not open a PR or dispatch any workflow as part of assembling this candidate.
- Do not merge the historical `blood/rewrite` branch; it has an older application tree. Do not change application JS, storage, network, Supabase, updater, deployment configuration, dependencies, root license, default branch, tags or releases.

## Exact five additions

Use UTF-8 with original LF bytes; verify every SHA-256 before staging. Paths below are relative to the target repository, not this Dashboard validation carrier.

| Target path | Source (public pinned reference) | Bytes | SHA-256 |
| --- | --- | ---: | --- |
| `blood/moon_core/.gitignore` | [Historical public source](https://github.com/JukeNews/Personal-Tracker/blob/5648670caab9659bca3a13cabc643ac44526149e/blood/moon_core/.gitignore) | 48 | `20514b32399c5a58cdcd897fe62f321fa0bbd1d7b6aa99676c089494e441b3a8` |
| `blood/moon_core/package.blood` | [Historical public source](https://github.com/JukeNews/Personal-Tracker/blob/5648670caab9659bca3a13cabc643ac44526149e/blood/moon_core/package.blood) | 82 | `48effac47698cdc24e010adf81891aefade115710177a7c8f684009b3e3187d9` |
| `blood/moon_core/main.blood` | Guarded archive entry, exact key `blood/moon_core/main.blood` in [source.json](https://github.com/JukeNews/Dashboard/blob/d10e1c646d333cac3c6cd4741cf31879f8330b73/tracker-validation/source.json); **not** the old live CLI | 5,263 | `bdbbebef489fb9c0e890b7ad022bc7669d7042d68d406f8a66040756e14ce2b3` |
| `blood/moon_core/lib.blood` | [Corrected current-JS parity overlay](https://github.com/JukeNews/Dashboard/blob/d10e1c646d333cac3c6cd4741cf31879f8330b73/tracker-validation/js-parity-030/lib.blood) | 8,127 | `8f9a39663bd515e31beeb9d950cd651dfbe4ea5984d3be5bc64d3183771adc60` |
| `blood/moon_core/README.md` | Exact text at end of this proposal | 2,170 | `d4e3e5185761582d6f0b4e9064d60cdf3cfa44df4111ad0a33f7fcf89a7cb7cb` |

The archive is a JSON object mapping paths to public source text (not base64). Verify the full original archive is exactly 296,923 bytes, SHA-256 `3d3995d744d3abb9f71fb8e7c992e3d6984cd34d3068d65ce74af2f572f32968`, then extract only the named guarded CLI entry using its UTF-8 encoding and verify its independent file digest. Do not copy the archive, older lib entry, historical workflows, validation fixtures, compiled packages or binaries to the target.

The root license is unchanged; its current SHA-256 `9b3ebae7cf6dc8db1d83744856391bc39680e39c8d77b4221994b9b2fef61f3a` matches the archived Tracker license. The authoritative pure JS reference [moon-phase.js](https://github.com/JukeNews/Personal-Tracker/blob/a353bfd1d3bb151f226da9978d2668c74f879949/js/weather/moon-phase.js) SHA-256 `4572222c9d06ea2e736be6cd59db5a46064c6b2a76a9c8ded3486d8e0cac436a` also matches the corrected oracle.

## Evidence

- [Corrected native Windows x64 run 53096914025](https://github.com/JukeNews/Dashboard/actions/runs/53096914025), exact carrier commit `d10e1c646d333cac3c6cd4741cf31879f8330b73`: all 18 tests in VM, native development and native release modes passed; 474 actual extracted CLI cases (413 accept, 61 reject). The exact semantic oracle is [semantic.json](https://github.com/JukeNews/Dashboard/blob/d10e1c646d333cac3c6cd4741cf31879f8330b73/tracker-validation/js-parity-030/semantic.json), SHA-256 `2c7c628a52d95a7c2d1996a43b3f6df5711f5726f2ec374b89ab2150eff70882`.
- The corrected source also passed 54 test executions and all 474 semantic cases in the separate native Linux x64 local verification. That proof is not a public hosted Linux run. The Windows public run checks exact binary64 phase values and labels, exact process exit/rejection behavior, and the temporary extracted executable; no production app or service was deployed.
- Historic archive .30 Windows run [53095251674](https://github.com/JukeNews/Dashboard/actions/runs/53095251674) is a separate 462-case proof, not the corrected current-JS parity result. No need to repeat the same native tests solely to move identical compiled source files.

After branch-deployment isolation is established, compare the exact current main before staging. Require A5 (five added files and no changes/deletions) against that base. Build outputs must stay out of any commit, and the component remains opt-in and source-only. No real account or app data is required.

## Exact proposed README

Copy just the next block's contents, including its final newline; exclude the surrounding Markdown fence. Verify the README digest above.

~~~~markdown
# Optional Blood moon phase CLI

A source-only, offline developer experiment using Blood 0.0.30. It mirrors the numeric phase, English/Spanish labels and hour-based night fallback in the current Tracker moon widget. The web application, SVG renderer, IndexedDB, Supabase and updater remain unchanged; this is not a second app runtime.

## Run locally

Use the exact official Blood 0.0.30 release and matching standard store. The compiler is pre-alpha. From `blood/moon_core`, verify the compiler before building:

```sh
blood --version
blood check --offline
blood --frozen check --offline
blood --frozen test --engine vm --dev --offline
blood --frozen test --engine native --dev --offline
blood --frozen test --engine native --release --offline
blood --frozen build moon_phase.main --release --offline -o moon_phase
```

On Windows x64, use `--target x86_64-pc-windows-msvc` and output `moon_phase.exe`. The CLI accepts one to three arguments: a signed decimal Unix timestamp in milliseconds (inclusive JavaScript Date limits), optional `en|es`, and optional hour 0-23. Example: `moon_phase 947182440000 en 5`. Valid requests produce one JSON result; invalid requests exit 2, leave stdout empty and print a fixed diagnostic.

## Verification

The detached corrected CLI was tested with Blood 0.0.30 on Linux x64 and native Windows x64: 18 tests in each of three compiler modes and 474 synthetic CLI cases (413 valid and 61 rejected), including exact binary64 phase and label boundaries. No account, network data, app deployment or updater release was tested.

- [Reference JavaScript, pinned main](https://github.com/JukeNews/Personal-Tracker/blob/a353bfd1d3bb151f226da9978d2668c74f879949/js/weather/moon-phase.js)
- [Corrected native Windows proof](https://github.com/JukeNews/Dashboard/actions/runs/53096914025)
- [Exact semantic oracle](https://github.com/JukeNews/Dashboard/blob/d10e1c646d333cac3c6cd4741cf31879f8330b73/tracker-validation/js-parity-030/semantic.json)
- [Official Blood 0.0.30](https://github.com/anomalyco/blood/releases/tag/v0.0.30)

Historical compiler/CLI evidence remains separate; the old byte oracle is not re-labeled as the corrected result.
~~~~
