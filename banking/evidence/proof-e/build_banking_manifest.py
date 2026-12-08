#!/usr/bin/env python3
"""Track 27 (Proof E) - build BANKING-EVIDENCE-MANIFEST.json.
States honestly: proof-a (evidence/proof-a/, track23) NOT present at build
time, so no proof-a Passport log hash exists to include. The manifest is
the banking evidence root as it stood at build time: it binds the one
banking-paper artefact on disk (track11 REPORT.md) and the Bitcoin-paper
precedent anchor, and records the proof-a absence as an explicit field."""
import hashlib, json
from datetime import datetime, timezone
from pathlib import Path
ROOT = Path.home()/"workspace/nirvq-banking-paper"
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
t11 = ROOT/"track11"/"REPORT.md"
prec = Path.home()/"workspace/nirvq-bitcoin-paper/evidence/p30-anchor/PRECEDENT-979115-ANCHOR-MANIFEST.json"
prec_ots = Path(str(prec)+".ots")
m = {
 "purpose": "NIRVQ Banking paper Track 27 (Proof E) - banking evidence root manifest (existence anchor)",
 "paper": "NIRVQ-Banking paper (working title not yet fixed in the track files on disk; tracks 01-22 are empty directories except track11 at build time)",
 "track": "27 - Proof E (anchoring)",
 "run_utc": datetime.now(timezone.utc).isoformat(),
 "method": "Model: nirvq-bitcoin-paper/evidence/p30-anchor/ - a JSON manifest naming evidence files by SHA-256 is itself stamped with OpenTimestamps (ots v0.8.0, venv nirvq-prod-verify/nirvq-system-main/.venv).",
 "proof_a_status": "ABSENT at build time: ~/workspace/nirvq-banking-paper/evidence/proof-a/ does not exist and track23/ does not exist, so there is NO proof-a Passport log and NO proof-a original payload on disk to hash. Nothing is substituted for it. When proof-a lands, a successor manifest must be built and stamped; this manifest does not bind proof-a.",
 "object_stamped": "This manifest file itself (BANKING-EVIDENCE-MANIFEST.json). Its SHA-256 is the hash OpenTimestamps commits. It was stamped because it is the only well-defined banking evidence root available at build time.",
 "files": {
   "track11_report_hsm_key_ceremony": {"path": "track11/REPORT.md", "sha256": sha(t11), "bytes": t11.stat().st_size},
   "precedent_979115_anchor_manifest": {"path": "nirvq-bitcoin-paper/evidence/p30-anchor/PRECEDENT-979115-ANCHOR-MANIFEST.json", "sha256": sha(prec), "bytes": prec.stat().st_size},
   "precedent_979115_anchor_ots": {"path": "nirvq-bitcoin-paper/evidence/p30-anchor/PRECEDENT-979115-ANCHOR-MANIFEST.json.ots", "sha256": sha(prec_ots), "bytes": prec_ots.stat().st_size},
 },
 "precedent_anchor": "PRECEDENT-979115-ANCHOR-MANIFEST.json.ots decodes (ots info, Track 27) to BitcoinBlockHeaderAttestation(979115) - see precedent-979115-verify-output.log in evidence/proof-e/.",
}
out = ROOT/"evidence"/"proof-e"/"BANKING-EVIDENCE-MANIFEST.json"
out.write_text(json.dumps(m, indent=2)+"\n")
print(f"manifest written: {out} ({out.stat().st_size} B)")
print(f"manifest sha256 (THE HASH OPENTIMESTAMPS COMMITS): {sha(out)}")
