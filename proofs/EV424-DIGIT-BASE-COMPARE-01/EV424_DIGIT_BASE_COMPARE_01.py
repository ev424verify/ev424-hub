"""Compare the same 512 digit triples in base 10 and base 8."""
import datetime
import hashlib
import itertools
import json
import os
from pathlib import Path
import resource
import stat
import subprocess
import sys
import time

RUN = "EV424-DIGIT-BASE-COMPARE-01"
PREDICTION = {10: (512, 0), 8: (192, 320)}
THEOREMS = ("ev424_case_count", "ev424_decimal_rows", "ev424_octal_rows",
            "ev424_base_counts", "ev424_octal_witness")
LEAN = """import Init

set_option maxRecDepth 8192
set_option maxHeartbeats 8000000

namespace EV424.DigitBaseCompare01

abbrev Digits := Nat × Nat × Nat

def cases : List Digits :=
  (List.range 8).flatMap fun a =>
    (List.range 8).flatMap fun b =>
      (List.range 8).map fun c => (a, b, c)

def posMod (base : Nat) (xs : Digits) : Nat :=
  ((xs.1 * base + xs.2.1) * base + xs.2.2) % 3

def sumMod (xs : Digits) : Nat :=
  (xs.1 + xs.2.1 + xs.2.2) % 3

def octalPrediction (xs : Digits) : Nat :=
  (xs.1 + 2 * xs.2.1 + xs.2.2) % 3

def same (base : Nat) (xs : Digits) : Bool :=
  decide (posMod base xs = sumMod xs)

theorem ev424_case_count : cases.length = 512 := by decide

theorem ev424_decimal_rows : cases.all (same 10) = true := by decide

theorem ev424_octal_rows :
    cases.all (fun xs =>
      decide (posMod 8 xs = octalPrediction xs) &&
      (same 8 xs == decide (xs.2.1 % 3 = 0))) = true := by decide

theorem ev424_base_counts :
    (cases.filter (same 10)).length = 512 ∧
    (cases.filter (same 8)).length = 192 ∧
    (cases.filter (fun xs => !(same 8 xs))).length = 320 := by decide

theorem ev424_octal_witness : posMod 8 (0, 1, 0) = 2 ∧ sumMod (0, 1, 0) = 1 := by decide

end EV424.DigitBaseCompare01
"""


class Counterexample(Exception):
    def __init__(self, record):
        self.record = record


def compare():
    rows = ["base\tdigits\tvalue\tpos_mod3\tsum_mod3\tpredicted_pos_mod3\tpredicted_match\tmatch"]
    counts = {}
    for base, expected in PREDICTION.items():
        matches = 0
        first_mismatch = None
        for a, b, c in itertools.product(range(8), repeat=3):
            digits = f"{a}{b}{c}"
            value = (a * base + b) * base + c
            pos_mod = value % 3
            sum_mod = (a + b + c) % 3
            match = pos_mod == sum_mod
            predicted_pos = (a + (1 if base == 10 else 2) * b + c) % 3
            predicted_match = base == 10 or b in (0, 3, 6)
            if (pos_mod, match) != (predicted_pos, predicted_match):
                raise Counterexample(dict(base=base, digits=digits, value=value,
                    expected=dict(pos_mod3=predicted_pos, match=predicted_match),
                    actual=dict(pos_mod3=pos_mod, sum_mod3=sum_mod, match=match)))
            if not match and first_mismatch is None:
                first_mismatch = dict(digits=digits, pos_mod3=pos_mod, sum_mod3=sum_mod)
            matches += match
            rows.append(f"{base}\t{digits}\t{value}\t{pos_mod}\t{sum_mod}\t"
                        f"{predicted_pos}\t{int(predicted_match)}\t{int(match)}")
        observed = (matches, 512 - matches)
        if observed != expected:
            raise Counterexample(dict(base=base, digits="000..777", expected=expected,
                                      actual=observed))
        counts[base] = dict(matches=matches, mismatches=512-matches,
                            first_mismatch=first_mismatch)
    return ("\n".join(rows) + "\n").encode(), counts


def save(directory, name, data):
    path = directory / name
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW
    with os.fdopen(os.open(path, flags, 0o600), "wb") as stream:
        stream.write(data)
    digest = hashlib.sha256(data).hexdigest()
    print(f"PIN|{path}|BYTES={len(data)}|SHA256={digest}", flush=True)
    return {"bytes": len(data), "sha256": digest}


def json_bytes(value):
    return (json.dumps(value, indent=2, sort_keys=True) + "\n").encode()


def audit(proof):
    output = proof.stdout.decode().splitlines()
    for line in output[:40]:
        print(f"LEAN_STDOUT|{line[:560]}", flush=True)
    if proof.returncode or proof.stderr or len(output) != len(THEOREMS):
        raise ValueError("LEAN_AUDIT")
    allowed = {"propext", "Classical.choice", "Quot.sound"}
    head = "depends on axioms: ["
    for theorem, line in zip(THEOREMS, output):
        prefix = f"'EV424.DigitBaseCompare01.{theorem}' "
        if not line.startswith(prefix):
            raise ValueError("LEAN_THEOREM")
        report = line[len(prefix):]
        if report == "does not depend on any axioms":
            continue
        if (not report.startswith(head) or not report.endswith("]") or
                not set(report[len(head):-1].split(", ")).issubset(allowed)):
            raise ValueError("LEAN_AXIOM")


def main():
    if len(sys.argv) != 3 or not all(Path(a).is_absolute() for a in sys.argv[1:]):
        raise ValueError("ABSOLUTE_PATHS_REQUIRED")
    lean, directory = map(Path, sys.argv[1:])
    if not stat.S_ISREG(lean.lstat().st_mode) or not os.access(lean, os.X_OK):
        raise ValueError("LEAN_BINARY")
    start = time.perf_counter_ns()
    now = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9)))
    day = "월화수목금토일"[now.weekday()]
    print(f"RUN|{RUN}|{now.isoformat()}|{day}요일", flush=True)
    print("SCOPE|BASE=10,8|DIGITS=0..7|CASES_PER_BASE=512|LEAN_JOBS=1|NETWORK=0|RETRY=0", flush=True)
    directory.mkdir(mode=0o700)
    try:
        rows, counts = compare()
    except Counterexample as exc:
        save(directory, "COUNTEREXAMPLE.json", json_bytes(exc.record))
        print("COUNTEREXAMPLE|" + json.dumps(exc.record, sort_keys=True), flush=True)
        print(f"RESULT|FAIL|{RUN}", flush=True)
        return 1
    for base, row in counts.items():
        print(f"CHECK|BASE={base}|MATCH={row['matches']}|MISMATCH={row['mismatches']}", flush=True)
    witness = counts[8]["first_mismatch"]
    print(f"CONTROL|BASE=8|DIGITS={witness['digits']}|POS_MOD3={witness['pos_mod3']}"
          f"|SUM_MOD3={witness['sum_mod3']}", flush=True)
    lean_name = "DigitBaseCompare01.lean"
    lean_text = LEAN + "".join(f"#print axioms EV424.DigitBaseCompare01.{n}\n" for n in THEOREMS)
    artifacts = {"ROWS.tsv": save(directory, "ROWS.tsv", rows),
                 lean_name: save(directory, lean_name, lean_text.encode())}
    version = subprocess.run([str(lean), "--version"], cwd=directory,
                             capture_output=True, timeout=20, check=False)
    for name, payload in (("LeanVersion.stdout", version.stdout), ("LeanVersion.stderr", version.stderr)):
        artifacts[name] = save(directory, name, payload)
    version_string = version.stdout.decode().strip()
    if version.returncode or version.stderr or not version_string.startswith("Lean (version 4.36.0,"):
        raise ValueError("LEAN_VERSION")
    print(f"LEAN_VERSION|{version_string}", flush=True)
    lean_start = time.perf_counter_ns()
    proof = subprocess.run([str(lean), "-j", "1", str(directory / lean_name)], cwd=directory,
                           capture_output=True, timeout=60, check=False)
    lean_ns = time.perf_counter_ns() - lean_start
    peak = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss
    for name, payload in (("Lean.stdout", proof.stdout), ("Lean.stderr", proof.stderr)):
        artifacts[name] = save(directory, name, payload)
    print(f"LEAN|EXIT={proof.returncode}|NS={lean_ns}|CHILD_MAXRSS_KiB={peak}", flush=True)
    audit(proof)
    total = time.perf_counter_ns() - start
    receipt = dict(run=RUN, result="PASS", started_kst=now.isoformat(), total_ns=total,
                   lean_ns=lean_ns, child_max_rss_kib=peak, lean_version=version_string,
                   theorems=THEOREMS, counts=counts, artifacts=artifacts,
                   scope="finite comparison only; no V1 composition proof")
    save(directory, "FINAL.json", json_bytes(receipt))
    print(f"TIME|NS={total}", flush=True)
    print(f"RESULT|PASS|{RUN}", flush=True)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, subprocess.TimeoutExpired) as exc:
        print(f"RESULT|HOLD|{str(exc).replace(chr(10), ' ')[:400]}", flush=True)
        sys.exit(1)
