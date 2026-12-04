#!/usr/bin/env python3
"""Standalone verifier for NAME-EVIDENCE-2. Imports no CAIN code."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

STATUS = "AGI: NOT ESTABLISHED \u00b7 RSI: EXPERIMENTAL \u00b7 LEVEL E: NOT ESTABLISHED"
CHECKS = []


def ok(n, c, d=""):
    CHECKS.append(("PASS " if c else "FAIL ") + n + (f" ({d})" if d else ""))
    return bool(c)


def sha(b):
    return hashlib.sha256(b).hexdigest()


def canon(d):
    return json.dumps(d, sort_keys=True, separators=(",", ":")).encode()


def merkle(files):
    layer = [hashlib.sha256(b"\x00" + f"{k}:{v}".encode()).digest() for k, v in sorted(files.items())]
    while len(layer) > 1:
        layer = [hashlib.sha256(b"\x01" + layer[i] + layer[i + 1]).digest() if i + 1 < len(layer) else layer[i]
                 for i in range(0, len(layer), 2)]
    return layer[0].hex()


def main(b: Path) -> int:
    man = json.loads((b / "MANIFEST.json").read_text())
    files, root = man["files"], (b / "MERKLE_ROOT.txt").read_text().strip()
    ok("merkle", merkle(files) == root)
    ok("file set", set(files) == {p.name for p in b.iterdir() if p.is_file()
                                  and p.name not in ("MANIFEST.json", "MERKLE_ROOT.txt", "SIGNATURE.json")})
    ok("file hashes", all(sha((b / n).read_bytes()) == h for n, h in files.items()))
    sig = json.loads((b / "SIGNATURE.json").read_text())
    try:
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
        pk = Ed25519PublicKey.from_public_bytes(bytes.fromhex(sig["public_key"]))
        pk.verify(bytes.fromhex(sig["signature"]), canon({"files": files, "merkle_root": root,
                                                          "schema": man.get("schema")}))
        ok("signature", True)
    except Exception as e:  # noqa: BLE001
        ok("signature", False, str(e)[:60])

    d = json.loads((b / "NAME_EVIDENCE_V2.json").read_text())
    arc = json.loads((b / "ARC2_RUN.json").read_text())
    ok("status line", d["status_line"] == STATUS)
    ok("verdict is not upgraded", d["verdict"] == "NOT_PROVEN_UNQUALIFIED")
    ok("claim is scoped", "scoped" in d["scoped_claim"].lower())
    ok("arc total", arc["total"] == 120)
    ok("arc counts", arc["solved"] == sum(1 for r in arc["rows"] if r["solved"]) and
       arc["train_fit"] == sum(1 for r in arc["rows"] if r["train_fit"]))
    ok("arc no false upgrade", arc["solved"] == 0, f'{arc["solved"]}/120')
    ok("agi not established", next(c for c in d["components"] if c["term"] == "AGI")["status"] == "NOT_ESTABLISHED")
    ok("rsi experimental", next(c for c in d["components"] if c["term"] == "RSI")["status"] == "EXPERIMENTAL")
    ok("superorganism scoped", next(c for c in d["components"] if c["term"] == "superorganism")["status"] == "SCOPED_ONLY")
    tri = json.loads((b / "TRINITY_GATES.json").read_text())
    ok("trinity recorded", set(tri.get("all_three", {})) >= {"falsework_clean", "keystone_fix_proved", "proofloop_rejected"})
    ok("keystone proof is a fail->pass", tri["keystone"]["reference_test_before"]["exit"] != 0 and
       tri["keystone"]["reference_test_after"]["exit"] == 0)
    ok("falsework clean", tri["falsework"]["grade"] == "REAL" and tri["falsework"]["total_findings"] == 0)

    failed = [c for c in CHECKS if c.startswith("FAIL")]
    print("\n".join(CHECKS))
    print(f"\nSUMMARY: {len(CHECKS)-len(failed)}/{len(CHECKS)} checks passed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1] if len(sys.argv) > 1 else ".")))
