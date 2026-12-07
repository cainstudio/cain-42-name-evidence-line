# Name evidence — the AGI–RSI superorganism docket

**CAIN-42 is an AGI–RSI research organism on a Byzantine trust fabric.** It doesn't read prompts; it gates actions.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**

Sealed name-claim evidence: the docket and the second evidence record, with their verdicts and limits.

This repository holds **2 sealed bundles** copied byte-for-byte from CAIN-42's published evidence. Each bundle carries its own signed `MANIFEST`, `MERKLE_ROOT.txt`, preregistration, run report, limitations and standalone offline verifier. Positive, partial and negative results are all here; a negative is labelled, never deleted or upgraded.

Full list: [INDEX.md](INDEX.md) · machine-readable [INDEX.json](INDEX.json) · the seals themselves: [SEAL_INDEX.json](SEAL_INDEX.json)

## Audit it yourself

```bash
git clone --depth 1 https://github.com/cainstudio/cain-42-name-evidence-line && cd cain-42-name-evidence-line
python3 -m venv v && v/bin/pip install -r requirements-audit.txt
v/bin/python verify_all.py --full        # run every bundle's verifier (can take several minutes)
v/bin/python verify_all.py               # quick: integrity checks; a skipped verifier shows as PARTIAL, not PASS
```

For each bundle, `verify_all.py` checks the OMEGA seal's Ed25519 signature, recomputes the Merkle root inside that seal, hashes every file, compares all names and bytes with a signed content ledger, and runs the bundle's own verifier on a clean copy. Exit code 0 means every bundle passed; 1 means a check failed; 2 means something was not checked.

**Our own full run: 2 of 2 PASS, 0 FAIL, 0 PARTIAL, 0 UNSUPPORTED, 0 BLOCKED** (`REFERENCE_RESULTS.json`).

PASS means the published records are intact and internally consistent. It does not re-run the experiments and is not a third-party review: the seals, ledger, verifiers and this script all come from CAIN-42.

**Correction, 2026-12-07:** kit 1 counted skipped verifiers as passes, did not check seal signatures and did not fail on a root mismatch. Kit 2 fixes this. The earlier results are superseded.

## Honesty

These are constructed or benchmark microcosms unless a bundle says otherwise. They are **not** AGI, not a certified capability, and not a third-party audit. A seal proves CAIN-42 re-ran the bundle's own verifier and the IP guard at sealing time; it is not proof that a claim about the world is true. External reviewer attestations: **0**.

**AGI: NOT ESTABLISHED · RSI: EXPERIMENTAL**
