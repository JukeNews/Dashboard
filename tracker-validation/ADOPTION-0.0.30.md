# Tracker Moon CLI — detached 0.0.30 source adoption proposal

**Status: source adoption prepared, not applied to Personal-Tracker.** The corrected optional Blood CLI has separate native Linux x64, Windows x64, macOS ARM64 and Linux ARM64 compatibility evidence. The existing web application remains authoritative.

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
| `blood/moon_core/README.md` | Exact text at end of this proposal | 2,447 | `5c20b5cb78e258c48667ed605e268e9528f9e90c12820071f6a7b58ca83e7e09` |

Only the proposed README digest was updated from the earlier adoption note to record the new native host proofs. The four source/support-file identities remain the same.

The archive is a JSON object mapping paths to public source text (not base64). Verify the full original archive is exactly 296,923 bytes, SHA-256 `3d3995d744d3abb9f71fb8e7c992e3d6984cd34d3068d65ce74af2f572f32968`, then extract only the named guarded CLI entry using its UTF-8 encoding and verify its independent file digest. Do not copy the archive, older lib entry, historical workflows, validation fixtures, compiled packages or binaries to the target.

The root license is unchanged; its current SHA-256 `9b3ebae7cf6dc8db1d83744856391bc39680e39c8d77b4221994b9b2fef61f3a` matches the archived Tracker license. The authoritative pure JS reference [moon-phase.js](https://github.com/JukeNews/Personal-Tracker/blob/a353bfd1d3bb151f226da9978d2668c74f879949/js/weather/moon-phase.js) SHA-256 `4572222c9d06ea2e736be6cd59db5a46064c6b2a76a9c8ded3486d8e0cac436a` also matches the corrected oracle.

## Actual corrected four-host proof

Each of the four hosts ran the same corrected compiled source with the exact 98,310-byte semantic oracle, including 18 tests in each of VM, native development and native release modes (54 test executions per host), and 474 synthetic CLI requests (413 accepted, 61 rejected). The checked outcomes include exact binary64 age and phase bits, English/Spanish labels, illumination, night fallback, JSON schema, native exit status and fixed invalid-input diagnostics.

| Native host | Observed proof | Actual executable SHA-256 |
| --- | --- | --- |
| Linux x64 | Local native check, 54/54 tests and 474/474 cases; no public hosted run | `70bb3bca4919bb7c6c598379c587664a8d1fc75210a158ef24b1c7bfe41f03d4` |
| Windows x64 | [Run 53096914025](https://github.com/JukeNews/Dashboard/actions/runs/53096914025), commit `d10e1c646d333cac3c6cd4741cf31879f8330b73`, Blood `#29ac5249` | `aaea9374540801bb780d3b060fb29c3a48643cb7871a51b6cfb8837e35bcc887` |
| macOS ARM64 | [Run 53101685933](https://github.com/JukeNews/Dashboard/actions/runs/53101685933), commit `c2cbbc705a7c6fc3e7e932b399382ad236ed3afa`, Blood `#76630ce8` | `272752df70a2ff20bc71c8ca81ef6817714bce06bd7fde7f853afce00ad44d07` |
| Linux ARM64 | [Run 53101976709](https://github.com/JukeNews/Dashboard/actions/runs/53101976709), commit `fb976a6ef5742ddb5eef811e5472ab18afb25cf2`, Blood `#a0f93d20` | `bdfceed1cba48559f9871a8dc37333878054f00c6e4f5bc209ea79be72455457` |

- **Current corrected semantic oracle / actual ledger**: `2c7c628a52d95a7c2d1996a43b3f6df5711f5726f2ec374b89ab2150eff70882` ([exact semantic.json](https://github.com/JukeNews/Dashboard/blob/d10e1c646d333cac3c6cd4741cf31879f8330b73/tracker-validation/js-parity-030/semantic.json)). The three hosted proofs emitted this exact actual ledger digest. The local x64 run matched all 474 oracle rows and bit fields; no separate public CI receipt is attached.
- **Raw stdout/stderr hash ledger**: `22aea42d6fd1c46ce0c6360a68c2199d5f191ff80f6decee2a0c314365d480e0` exactly matched across the three public hosted proofs (Windows x64, macOS ARM64, Linux ARM64). The local Linux x64 verification did not retain a raw I/O ledger hash in this evidence; do not attribute that equality to it.
- Each hosted proof used the exact pinned official Blood 0.0.30 archive, matching store vintage `#0a10e4f8`, and an actual newly built, privately staged and extracted executable. Windows used store census `d38ca5365b9f53000c72fba54d249bae3fe527cb021a64beb2f229758f86518e`; macOS used `200a672d7c351b09bdfee10c856b131f05e7f9937d4a1aa6e0e0f8a2844b9024`; Linux ARM64 used `07907a13f59d6c757905e263680cfd702aa2190943c924c059077da155757414`. These hashes identify ephemeral tested binaries, not downloadable production packages.
- Historical archive .30 Windows run [53095251674](https://github.com/JukeNews/Dashboard/actions/runs/53095251674) remains a separate 462-case proof, not the corrected current-JS result. No need to repeat the same native tests solely to move identical compiled source files.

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

The detached corrected CLI was tested with Blood 0.0.30 on Linux x64 (local proof), native Windows x64, native macOS ARM64 and native Linux ARM64. Each host passed 18 tests in each of three compiler modes and 474 synthetic CLI cases (413 valid and 61 rejected), including exact binary64 phase and label boundaries. No account, network data, app deployment or updater release was tested.

- [Reference JavaScript, pinned main](https://github.com/JukeNews/Personal-Tracker/blob/a353bfd1d3bb151f226da9978d2668c74f879949/js/weather/moon-phase.js)
- [Corrected native Windows proof](https://github.com/JukeNews/Dashboard/actions/runs/53096914025)
- [Corrected native macOS ARM64 proof](https://github.com/JukeNews/Dashboard/actions/runs/53101685933)
- [Corrected native Linux ARM64 proof](https://github.com/JukeNews/Dashboard/actions/runs/53101976709)
- [Exact semantic oracle](https://github.com/JukeNews/Dashboard/blob/d10e1c646d333cac3c6cd4741cf31879f8330b73/tracker-validation/js-parity-030/semantic.json)
- [Official Blood 0.0.30](https://github.com/anomalyco/blood/releases/tag/v0.0.30)

Historical compiler/CLI evidence remains separate; the old byte oracle is not re-labeled as the corrected result.
~~~~
