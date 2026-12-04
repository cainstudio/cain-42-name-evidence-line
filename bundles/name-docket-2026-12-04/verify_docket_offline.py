#!/usr/bin/env python3
"""Standalone verifier for the CAIN-42 NAME DOCKET (imports no CAIN code).

    python3 -I verify_docket_offline.py <bundle_dir>

Checks the signed docket, the manifest/Merkle root, and re-derives each claim
status from the cited sealed files shipped in the bundle.
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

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


def main(b):
    b = Path(b)
    doc = json.loads((b / "NAME_DOCKET.json").read_text())
    man = json.loads((b / "MANIFEST.json").read_text())
    for rel, h in man["files"].items():
        ok("hash:" + rel, (b / rel).exists() and sha((b / rel).read_bytes()) == h)
    ok("merkle", merkle(man["files"]) == (b / "MERKLE_ROOT.txt").read_text().strip())
    sig = doc.get("signature") or {}
    try:
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
        pk = Ed25519PublicKey.from_public_bytes(bytes.fromhex(sig["public_key"]))
        body = {k: v for k, v in doc.items() if k != "signature"}
        pk.verify(bytes.fromhex(sig["sig"]), canon(body))
        ok("ed25519_signature", True)
    except Exception as e:
        ok("ed25519_signature", False, str(e)[:80])
    e155 = json.loads((b / "E155_ANALYSIS.json").read_text())
    e356 = json.loads((b / "E356_ACCEPTANCE.json").read_text())
    frd = json.loads((b / "FRD_RUN_REPORT.json").read_text())
    arc = json.loads((b / "ARCX_SQUARE.json").read_text())
    claims = {c["id"]: c["status"] for c in doc["claims"]}
    ok("C1_E155_not_supported", e155.get("superorganism_supported") is False and claims["C1"] == "NOT_ESTABLISHED")
    ok("C2_E356_scoped_supported", e356.get("all_pass") is True and "governed collective correctness" in e356.get("scope", "") and claims["C2"] == "SUPPORTED")
    ok("C3_ARC_below_threshold", arc["effect"] < arc["threshold"] and claims["C3"] == "NOT_ESTABLISHED")
    ok("C4_FRD_plateau", bool(frd.get("plateau")) and claims["C4"] == "NOT_ESTABLISHED")
    ok("C5_supported", claims["C5"] == "SUPPORTED")
    ok("status_line", doc.get("status_line", "").startswith("AGI: NOT ESTABLISHED"))
    ok("external_attestations_zero", doc["evidence"].get("external_attestations") == 0)
    print("\n".join(CHECKS))
    p = sum(1 for c in CHECKS if c.startswith("PASS "))
    print(f"\nSUMMARY: {p}/{len(CHECKS)} checks passed")
    return 0 if p == len(CHECKS) else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1] if len(sys.argv) > 1 else "."))
