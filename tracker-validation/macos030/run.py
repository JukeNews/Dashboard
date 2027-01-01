"""Native macOS ARM64 proof of the exact corrected detached Tracker Moon CLI."""
import hashlib, json, math, os, platform, shutil, struct, subprocess, sys, zipfile
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
CORRECTION = ROOT / "tracker-validation/js-parity-030"
SOURCE = "3d3995d744d3abb9f71fb8e7c992e3d6984cd34d3068d65ce74af2f572f32968"
PATCH = "8f9a39663bd515e31beeb9d950cd651dfbe4ea5984d3be5bc64d3183771adc60"
SEMANTIC = "2c7c628a52d95a7c2d1996a43b3f6df5711f5726f2ec374b89ab2150eff70882"
MANIFEST = "2172d0f7f8605deb27afed93b13ceb95795ffa62fe49c19b1d7eb61a04d82ce5"
LICENSE = "9b3ebae7cf6dc8db1d83744856391bc39680e39c8d77b4221994b9b2fef61f3a"
REFERENCE = "4572222c9d06ea2e736be6cd59db5a46064c6b2a76a9c8ded3486d8e0cac436a"
HELPERS = {
    "tools/blood/windows/pe_probe.py": "d7be789fff9b3d47cc5b3a2ec03e93c7d070e69f0137e1fa888ee918247dd953",
    "tools/blood/windows/win_observe.py": "6fae5cfa6be645d4a861e4e8e0f5facfab04aa3e162d0222633b0d3d3ce28bbc",
    "tools/blood/web/project_windows_smoke.py": "929cbd30575c4f614d1603ffd8a77634663ef89547fc7d7e92a8e58cb55031d5",
}
STAGE_PINS = {
    "census_arm.py": "60fb933453a9d5e0dddef6c6349734ef1daa0e4cd1d1b2b02d1ecc499ffe72b6",
    "mac-profile.json": "a25e76cded1ee90cf50364f675d44f30746fefb97f9e50693d2198a811db0fad",
}


def need(ok, reason):
    if not ok:
        raise RuntimeError(reason)


def h(data):
    return hashlib.sha256(data).hexdigest()


def sha(path):
    with Path(path).open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def canonical(v):
    return json.dumps(v, sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False).encode()


def pin(p, digest):
    need(p.is_file() and not p.is_symlink() and sha(p) == digest, "pinned file changed: " + p.name)


for _n, _d in STAGE_PINS.items():
    pin(HERE / _n, _d)
from census_arm import census


def run(argv, env, cwd, timeout=300):
    r = subprocess.run([str(x) for x in argv], cwd=cwd, env=env, capture_output=True, timeout=timeout)
    t = (r.stdout + r.stderr).decode("utf-8", "replace")
    print(t, end="", flush=True)
    need(r.returncode == 0, "command failed: " + Path(argv[0]).name + " rc=" + str(r.returncode))
    return t


def arm(path):
    p = Path(path).resolve(strict=True)
    with p.open("rb") as f:
        b = f.read(32)
    need(len(b) == 32 and b[:4] == bytes.fromhex("cffaedfe") and
         struct.unpack_from("<I", b, 4)[0] == 0x0100000c and
         struct.unpack_from("<I", b, 12)[0] == 2, "not a thin ARM64 Mach-O executable")
    r = subprocess.run(["/usr/bin/lipo", "-archs", str(p)], capture_output=True, text=True)
    need(r.returncode == 0 and r.stdout.split() == ["arm64"], "incorrect executable architecture")


def identity(p):
    st = p.stat()
    need(p.is_file() and not p.is_symlink(), "candidate executable not a regular image")
    return (st.st_dev, st.st_ino, st.st_mode, st.st_size, st.st_mtime_ns)


def unique(pairs):
    out = {}
    for k, v in pairs:
        need(k not in out, "duplicate JSON key")
        out[k] = v
    return out


def reject_const(v):
    raise ValueError("nonfinite JSON " + v)


def signed_int(s):
    return -0.0 if s == "-0" else int(s)


def num(x):
    return type(x) in (int, float) and math.isfinite(x)


def bits(x):
    need(num(x), "non-number phase field")
    return struct.pack(">d", float(x)).hex()


def main():
    need(platform.system() == "Darwin" and platform.machine() == "arm64" and
         os.environ.get("RUNNER_ARCH") == "ARM64" and struct.calcsize("P") == 8 and
         not sys.flags.optimize, "native macOS ARM64 host/caller required")
    translated = subprocess.run(["/usr/sbin/sysctl", "-in", "sysctl.proc_translated"],
                                capture_output=True, text=True)
    need(translated.returncode == 0 and translated.stdout.strip() in ("", "0"), "Rosetta or unknown translation state")
    caller = Path(sys.executable).resolve(strict=True)
    a = subprocess.run(["/usr/bin/lipo", "-archs", str(caller)], capture_output=True, text=True)
    need(a.returncode == 0 and "arm64" in a.stdout.split(), "wrong Python executable architecture")
    archive, scratch = map(lambda s: Path(s).resolve(strict=True), sys.argv[1:3])
    profile = json.loads((HERE / "mac-profile.json").read_text(encoding="ascii"))
    tc = scratch / "toolchain"
    census(archive, "macos-arm64", tc, profile)
    for n in ("blood", "blood-dev"):
        p = tc / n
        arm(p)
        run(["/usr/bin/codesign", "--verify", "--strict", p], os.environ.copy(), scratch)

    source = ROOT / "tracker-validation/source.json"
    license = ROOT / "tracker-validation/Tracker-LICENSE.txt"
    patch = CORRECTION / "lib.blood"
    semantic = CORRECTION / "semantic.json"
    for p, d in ((source, SOURCE), (license, LICENSE), (patch, PATCH), (semantic, SEMANTIC)):
        pin(p, d)
    need(source.stat().st_size == 296923 and patch.stat().st_size == 8127 and
         semantic.stat().st_size == 98310, "source/overlay census")
    bundle = json.loads(source.read_bytes(), object_pairs_hook=unique, parse_constant=reject_const)
    manifest_name = "blood/qa/moon_core/manifest.json"
    need(type(bundle) is dict and len(bundle) == 34 and h(bundle[manifest_name].encode()) == MANIFEST,
         "archive or manifest identity")
    m = json.loads(bundle[manifest_name], object_pairs_hook=unique, parse_constant=reject_const)
    need(len(m["pins"]) == 12 and m["tests"] == 14 and m["native_case_count"] == 462 and
         m["source"] == "blood/moon_core", "historical manifest census")
    # Verify every historical pinned string, but stage only the five component
    # source members. No historical Windows helper or app file is executed here.
    for n, d in {**m["pins"], **HELPERS}.items():
        need(type(bundle[n]) is str and h(bundle[n].encode()) == d, "archived member changed: " + n)
    effective = {n[len(m["source"]) + 1:]: d for n, d in m["pins"].items() if n.startswith(m["source"] + "/")}
    need(set(effective) == {".gitignore", "README.md", "main.blood", "package.blood", "lib.blood"} and
         effective["lib.blood"] == "76f9fd2ebecfe66a80bb55adf52054e56d700e4d1bbfb8fdcd0c245b1854551c",
         "historical source identity")
    work = scratch / "corrected-source"
    work.mkdir()
    for n, d in effective.items():
        need(str(PurePosixPath(n)) == n and len(PurePosixPath(n).parts) == 1, "unsafe source selector")
        p = work / n
        p.write_bytes(bundle[m["source"] + "/" + n].encode())
        pin(p, d)
    shutil.copyfile(patch, work / "lib.blood")
    effective["lib.blood"] = PATCH
    for n, d in effective.items():
        pin(work / n, d)

    for n in ("home", "tmp", "cache", "cases"):
        (scratch / n).mkdir()
    cc = Path(os.environ["BLOOD_CC"])
    sdk = Path(os.environ["SDKROOT"])
    need(cc.is_absolute() and cc.is_file() and sdk.is_dir(), "native clang or SDK unavailable")
    env = {
        "HOME": str(scratch / "home"), "TMPDIR": str(scratch / "tmp"),
        "PATH": str(cc.parent) + ":/usr/bin:/bin:/usr/sbin", "SDKROOT": str(sdk),
        "DEVELOPER_DIR": os.environ["DEVELOPER_DIR"], "BLOOD_TOOLCHAIN": "local",
        "BLOOD_STD_STORE": str(tc / "std-store"), "BLOOD_CC": str(cc),
        "BLOOD_PKG_CACHE": str(scratch / "cache"), "BLOOD_OFFLINE": "1",
        "BLOOD_NO_VERDICT_CACHE": "1", "SOURCE_DATE_EPOCH": "0",
    }
    compiler = tc / "blood"
    compiler_digest = sha(compiler)
    need(run([compiler, "--version"], env, work).strip() == profile["banner"], "compiler banner differs")
    run([compiler, "check", "--offline"], env, work)
    run([compiler, "--frozen", "check", "--offline"], env, work)
    for eng, mode in (("vm", "--dev"), ("native", "--dev"), ("native", "--release")):
        t = run([compiler, "--frozen", "test", "--engine", eng, mode, "--offline"], env, work)
        need("picked=18 executed=18 passed=18 failed=0 skipped=0 refused=0" in t, "incomplete suite")
    exe = work / "moon-core"
    run([compiler, "--frozen", "build", "moon_phase.main", "--release", "--offline", "-o", exe], env, work)
    arm(exe)
    eh = sha(exe)

    # Verify the privately staged temporary package, then actually execute the
    # extracted program. These output bytes are not uploaded or distributed.
    pack = scratch / "private.zip"
    members = {
        "moon_phase": exe.read_bytes(),
        "LICENSE": license.read_bytes(),
        "SOURCE-MANIFEST.json": canonical(dict(
            historical_archive_sha256=SOURCE, semantic_oracle_sha256=SEMANTIC,
            effective_source_sha256=effective, compiler_sha256=compiler_digest, exe_sha256=eh)),
    }
    with zipfile.ZipFile(pack, "x", zipfile.ZIP_DEFLATED) as z:
        for n, b in sorted(members.items()):
            z.writestr(n, b)
    dest = scratch / "extracted"
    dest.mkdir()
    with zipfile.ZipFile(pack) as z:
        need(z.testzip() is None and sorted(z.namelist()) == sorted(members), "temporary package census")
        for n, b in members.items():
            need(z.read(n) == b, "temporary package bytes differ")
            (dest / n).write_bytes(b)
    app = (dest / "moon_phase").resolve(strict=True)
    app.chmod(0o755)
    pin(app, eh)
    arm(app)
    actual_identity = identity(app)
    child_env = {k: env[k] for k in ("HOME", "TMPDIR", "PATH")}
    fixtures = json.loads(semantic.read_bytes(), object_pairs_hook=unique, parse_constant=reject_const)
    need(type(fixtures) is list and len(fixtures) == 474 and h(canonical(fixtures)) == SEMANTIC,
         "semantic fixture canonical identity")
    counts = {0: 0, 2: 0}
    results = []
    raw = hashlib.sha256()
    for i, row in enumerate(fixtures):
        args, rc = row["args"], row["rc"]
        need(type(args) is list and all(type(q) is str and "\0" not in q for q in args) and
             type(rc) is int and rc in counts, "fixture type")
        need(identity(app) == actual_identity, "extracted image identity changed before process")
        p = subprocess.run([str(app), *args], cwd=scratch / "cases", env=child_env,
                           capture_output=True, timeout=30)
        need(identity(app) == actual_identity, "extracted image identity changed after process")
        need(type(p.returncode) is int and p.returncode == rc, "actual process exit differs at " + str(i))
        so, se = p.stdout, p.stderr
        raw.update(canonical(dict(index=i, rc=p.returncode, stdout_sha256=h(so), stderr_sha256=h(se))) + b"\n")
        if rc == 2:
            need(set(row) == {"args", "rc", "stdout", "stderr"} and row["stdout"] == "" and
                 (so, se) == (row["stdout"].encode(), row["stderr"].encode()), "exact invalid diagnostic changed")
            got = {"args": args, "rc": p.returncode, "stdout": so.decode("utf-8"), "stderr": se.decode("utf-8")}
        else:
            need(set(row) == {"args", "rc", "expected"} and not se and so.endswith(b"\n") and
                 so.count(b"\n") == 1, "one JSON result line required")
            v = json.loads(so.decode("utf-8"), object_pairs_hook=unique, parse_constant=reject_const, parse_int=signed_int)
            want = row["expected"]
            need(type(v) is dict and set(v) == {"unix_ms", "age_days", "fraction", "label", "illumination_pct", "night_fallback"},
                 "actual field schema")
            need(type(v["unix_ms"]) is int and type(v["label"]) is str and
                 type(v["night_fallback"]) is bool and num(v["illumination_pct"]), "actual field types")
            need(type(want["illumination_tenths"]) is int and v["illumination_pct"] == want["illumination_tenths"] / 10.0,
                 "exact one-decimal illumination mismatch")
            got = {"args": args, "rc": p.returncode, "expected":
                   {"unix_ms": v["unix_ms"], "age_bits": bits(v["age_days"]),
                    "fraction_bits": bits(v["fraction"]), "label": v["label"],
                    "illumination_tenths": int(round(v["illumination_pct"] * 10)), "night_fallback": v["night_fallback"]}}
        if canonical(got) != canonical(row):
            raise RuntimeError("semantic JS fixture mismatch at index " + str(i) + ": " +
                               json.dumps({"got": got, "want": row}, sort_keys=True))
        results.append(got)
        counts[p.returncode] += 1
    ledger = h(canonical(results))
    need(len(results) == 474 and counts == {0: 413, 2: 61} and ledger == SEMANTIC,
         "actual semantic ledger mismatch")
    need(sha(app) == sha(exe) == eh and sha(compiler) == compiler_digest and
         not any((scratch / "cases").iterdir()), "runtime drift")
    for p, d in ((source, SOURCE), (license, LICENSE), (patch, PATCH), (semantic, SEMANTIC)):
        pin(p, d)
    for n, d in effective.items():
        pin(work / n, d)
    for name, size, digest, ticks in profile["store_rows"]:
        p = tc / "std-store" / name
        need(p.stat().st_size == size and sha(p) == digest and p.stat().st_mtime_ns == int(ticks),
             "compiler store or proof timestamp drift")
    print(json.dumps(dict(
        scope="detached corrected Tracker Moon CLI, pure JS parity only",
        route="macos-arm64-native-host", translated=False, caller_sha256=sha(caller),
        original_archive=SOURCE, corrected_lib=PATCH, reference_js=REFERENCE,
        compiler=profile["banner"], compiler_sha256=compiler_digest, store=profile["store_sha256"],
        suite_each=18, suite_runs=3, observed_calls=474, accepted=413, rejected=61,
        semantic_oracle=SEMANTIC, actual_semantic_ledger=ledger,
        raw_io_ledger=raw.hexdigest(), exe_sha256=eh, temporary_zip_sha256=sha(pack),
        exact_extracted_image_path=True, release=False), sort_keys=True))


if __name__ == "__main__":
    main()
