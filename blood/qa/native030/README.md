# Dashboard CSV component — Blood 0.0.30 native evidence ledger

**Scope:** isolated, optional CSV structural checker only. All inputs are synthetic. This evidence does not qualify the Streamlit/Pandas dashboard, production datasets, installers, deployment, or a release.

## Shared source and oracle

- Historical source manifest: [`blood/qa/dashboard_csv/manifest.json`](../dashboard_csv/manifest.json) (primary compiler 0.0.24, 0.0.28 regression-only). The historical checker and vendored files remain unchanged in Git.
- For all four native 0.0.30 checks, the workflow staged the pinned historical source and replaced the eight vendor `.blood` entries only in the isolated build directory, using [official Blood commit `c28f09053cb2fdabfd3bd6ee6aa8222ad3614309`](https://github.com/anomalyco/blood/tree/c28f09053cb2fdabfd3bd6ee6aa8222ad3614309/pkg/csv). No silent compiler or vendor repin in the original checkout.
- Effective source: 14 files, 206,105 bytes; canonical inventory SHA-256 `5a8861bbacea04825dd4399aab6f5f4e931ea435a63ee92cff7cf79938dde93a`.
- Exact fixture script SHA-256 `83b8c5b9bcb1dfe30a0c556a29629499a4a9d6218c91d95285bee8186c63df15`; fixture JSON SHA-256 `4cc51388521f514b7ba10694750cab2a44a7cea05170c004cb41e370481eaf45`.
- Each target executed 690 synthetic cases from the extracted component: 229 accepted, 461 rejected. All returned the same expected outputs and exit codes. Output aggregate SHA-256 `74e7efa5c5c413fdd83ac5b1626d775ad7864cc820bd33cf9fbbc0ea10768904`; oracle ledger SHA-256 `e97ca35e43aae4d0bd035974b8777c83e243f039c54d110a7b9f34dfb0f53ba2`. Windows normalizes CRLF for comparison; macOS and both Linux targets compare exact stdout/stderr without normalization.

## Actual hosted native checks

| Host / executable architecture | Exact proof commit | Hosted CI | Component suites | Compiler known-answer suite | Extracted CLI |
| --- | --- | --- | ---: | ---: | ---: |
| Windows x64 (native AMD64 PE; no WOW64) | [47522f20](https://github.com/JukeNews/Dashboard/commit/47522f2083bb0e9718b8b76126c0cda0737830db) | [53094085834](https://github.com/JukeNews/Dashboard/actions/runs/53094085834) | 3 × 3 | not in this run | 690/690 actual observed |
| macOS ARM64 (thin Mach-O ARM64; no Rosetta) | [1a389257](https://github.com/JukeNews/Dashboard/commit/1a38925716ab8adc4a128790caafbf243fc55e54) | [53099866781](https://github.com/JukeNews/Dashboard/actions/runs/53099866781) | 3 × 3 | 3 × 5 | 690/690 |
| Linux ARM64 (native Python/compiler/component ELF64 AArch64) | [f7ab074c](https://github.com/JukeNews/Dashboard/commit/f7ab074c1a98be62e6ff5bbf57773954a2b402fe) | [53100160829](https://github.com/JukeNews/Dashboard/actions/runs/53100160829) | 3 × 3 | 3 × 5 | 690/690 |
| Linux x86_64 (native Python/compiler/component ELF64 x86-64) | [4540e76f](https://github.com/JukeNews/Dashboard/commit/4540e76f13e27d4af7e1774124c5b8378ee62a2e) | [53100612074](https://github.com/JukeNews/Dashboard/actions/runs/53100612074) | 3 × 3 | 3 × 5 | 690/690 |

Each component suite ran the same three tests under VM dev, native dev, and native release. The listed compiler known-answer suites additionally ran five tests in each of those modes and the native known-answer executable (SHA-256 of its output: `f79a30c211c71bdc07923e1d9babe6317f1b8ccd5d7057eba7458ab783b805e0`). Both Linux targets linked only `libc.so.6` and the corresponding native Linux dynamic interpreter; macOS linked the system libSystem. Binaries were built, packed in temporary archives, extracted, and executed inside the runners. There are no uploaded binaries or release assets associated with these proofs.

## Exact identities

All four toolchains are the versioned [official Blood 0.0.30 release](https://github.com/anomalyco/blood/releases/tag/v0.0.30), standard-store vintage `#0a10e4f8`.

| Host | Compiler banner hash | Compiler executable SHA-256 | Exact standard-store fingerprint SHA-256 |
| --- | --- | --- | --- |
| Windows x64 | `#29ac5249` | `b140ce823490fffd26022b20d885490147b599a667d5eb3be40050dd8a7fad71` | `d38ca5365b9f53000c72fba54d249bae3fe527cb021a64beb2f229758f86518e` (31 files) |
| macOS ARM64 | `#76630ce8` | `f2e9986967b3ada0822e812c0e2bb3642258170ad10f06b35ed996df7ad625c8` | `200a672d7c351b09bdfee10c856b131f05e7f9937d4a1aa6e0e0f8a2844b9024` (39 files) |
| Linux ARM64 | `#a0f93d20` | `6619fcfba4e84a667992238244ff1f5ee4976969926751c405ee6ff948d14f4e` | `07907a13f59d6c757905e263680cfd702aa2190943c924c059077da155757414` (39 files) |
| Linux x86_64 | `#b47e811c` | `40aa10632fa7fbcbbbd40fef9c830db6f9e4e7b67546ec5d76a7f82db5a077d4` | `15566757746fd75ac8c4f19610eb5ddc523a4fc22cdfca8f5a33debdecf73364` (41 files) |

Each fingerprint refers to the exact platform-specific census in that proof (the Windows census uses its own canonical representation). These are not expected to be identical across targets. The native executable SHA-256 values from the actual jobs are:

- Windows x64: `05d690b2ff0ab383184ec4a37c28a74d7e2a2e6e4ed8b655032fd49750a957bf`.
- macOS ARM64: `ec6e239a4670313e8e7e9951365eaa095e61d5f613c629d46d762b7af02fe194`.
- Linux ARM64: `c7e2566f43dcce212e677f005496af76ba67edf9858d36770e5f39607e524ce0`.
- Linux x86_64: `4d6b3b257e8be73289181cf6fb6588747037f94330a1a53c965effb5dcf85c12`.

## Historical Linux x86_64 proof, separate scope

An earlier isolated Linux x86_64 run on historical [source `1ac854c0`](https://github.com/JukeNews/Dashboard/commit/1ac854c09a865ba7d7eb0917dd4cbaf24651ff8c) used official compiler 0.0.30 `#b47e811c` with Clang 19.1.7. It passed the three VM and three native tests and two independent 690-case runs; its two executable builds had the same SHA-256 `f30a560ac92549aab561c797567ad8a6f162d304c3dc1c1c67bb41f0459283ff`. The independently checked local case-receipt hash is `dad44e26f33bc3be1f6c29fde7adaac7945a149858831723f6879887fe737feb`. It retained historical CSV vendor 0.0.24; it is deliberately not counted in the four-target same-source table above. The newer hosted Linux x64 result is the exact updated-vendor proof.

## Remaining scope

- No official native Windows ARM64 compiler archive appears among the 0.0.30 release assets; do not label x64-on-ARM emulation as native ARM64.
- No application integration, user data migration, packaging for distribution, CI artifact/installer delivery, tag, release, main-branch update, or deployment was performed. Pandas remains the authoritative validator.
