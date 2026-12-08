"""Regression — F1 burn-state propagation (fix, 2026-12-08).

Defect (found by the Bitcoin paper's P-32 failure proofs): the
wired F5 governance burn destroyed only the v0.1 store epoch; the
F1 EpochKeyService record stayed ACTIVE with live threshold
shares and backup KEKs, so reconstruct_epoch_secret for the
burned epoch still returned its ANCHOR secret after the burn.

These tests pin the corrected behaviour: a burn — wired,
retired-outcome, or a direct store burn — makes every F1
material path for the burned epoch fail closed, destroys the
F1 shares/KEKs, and leaves live epochs and refused burns
unaffected.

Category (5) — governance/burn wiring, SIMULATED custodians,
REAL-KEM liboqs 0.16.0 seal/open limbs. Counts never summed
across categories.
"""

import pytest

from nirvq.epoch_service import EpochLifecycleError
from nirvq.errors import BurnRefused, OpenFailed, SealError


def _migrated(svc):
    """Seal one object in epoch 1 (threshold backend), rewrap to 2."""
    svc.create_epoch(1)
    svc.create_epoch(2)
    m = svc.seal_object(b"burn-propagation body", "VAULT", 1)
    svc.rewrap_object(m["object_id"], 2)
    return m["object_id"]


def _reconstruct(svc, epoch_id=1):
    return svc.reconstruct_epoch_secret(
        epoch_id, "ANCHOR", "customer", [0, 1, 2], "OPEN",
        batch_id="burn-propagation-test")


def test_burn_propagates_to_f1_and_refuses_reconstruction(
        threshold_service):
    """Wired burn (declared BURNED): the F1 record flips to
    BURNED, its shares and backup KEKs are destroyed, and every
    F1 material path for epoch 1 refuses — while epoch 2 still
    reconstructs."""
    svc = threshold_service
    oid = _migrated(svc)
    # Control: reconstruction works before the burn.
    assert isinstance(_reconstruct(svc, 1), int)

    audit = svc.burn_epoch(1)
    assert audit["declared"] == "BURNED"

    rec = svc.epoch_keys.epochs[1]
    assert rec.state == "BURNED"
    for sharing in rec.sharings.values():
        assert all(s.y == 0 for s in sharing.shares)
    for kek_rec in rec.backup_keks.values():
        assert all(b == 0 for b in kek_rec["kek"])
        assert all(s.y == 0 for s in kek_rec.get("shares", []))

    # Service-level reconstruction: SealError (domain error at the
    # service boundary), naming the burned state.
    with pytest.raises(SealError) as e:
        _reconstruct(svc, 1)
    assert "BURNED" in str(e.value)
    assert "reconstruction refused" in str(e.value)
    # F1-level reconstruction: EpochLifecycleError.
    with pytest.raises(EpochLifecycleError):
        svc.epoch_keys.reconstruct(1, "ML-KEM", "customer",
                                   [0, 1, 2], "OPEN")
    # Other material paths fail closed too.
    with pytest.raises(EpochLifecycleError):
        svc.epoch_keys.backup_epoch(1, "customer")
    with pytest.raises(EpochLifecycleError):
        svc.epoch_keys.refresh(1, "ANCHOR", "customer")
    blob = b"\x00" * 64
    assert svc.epoch_keys.restore_epoch(1, "customer", blob) == (
        "quarantined")
    # The predecessor envelope still refuses to open, and the
    # live epoch is unaffected.
    with pytest.raises(OpenFailed):
        svc.open_envelope_bytes(svc.get_object_envelope(oid, 1))
    assert isinstance(_reconstruct(svc, 2), int)
    assert svc.open_object(oid) == b"burn-propagation body"


def test_retired_burn_also_refuses_reconstruction(threshold_service):
    """A RETIRED-WITH-UNACCOUNTED-SHARES outcome (one unaccounted
    custodian per sharing) propagates the same way: keys are
    destroyed, the F1 record carries the RETIRED state, and
    reconstruction is refused (§31.8.5: sealed, never
    re-activated)."""
    svc = threshold_service
    _migrated(svc)
    audit = svc.burn_epoch(1, attest_missing=1)
    assert audit["declared"] == "RETIRED-WITH-UNACCOUNTED-SHARES"
    rec = svc.epoch_keys.epochs[1]
    assert rec.state == "RETIRED-WITH-UNACCOUNTED-SHARES"
    assert all(s.y == 0 for s in
               rec.sharings[("ANCHOR", "customer")].shares)
    with pytest.raises(SealError) as e:
        _reconstruct(svc, 1)
    assert "RETIRED-WITH-UNACCOUNTED-SHARES" in str(e.value)


def test_burn_refused_leaves_f1_material_live(threshold_service):
    """BURN_REFUSED (>= 2 unaccounted per sharing) destroys
    nothing: the F1 record stays ACTIVE and reconstruction still
    works — the propagation must not over-block."""
    svc = threshold_service
    _migrated(svc)
    with pytest.raises(BurnRefused):
        svc.burn_epoch(1, attest_missing=2)
    rec = svc.epoch_keys.epochs[1]
    assert rec.state == "ACTIVE"
    assert isinstance(_reconstruct(svc, 1), int)


def test_direct_store_burn_syncs_into_f1_on_next_use(
        threshold_service):
    """Defence in depth: a burn that bypasses the wired service
    entirely (LiveRegistry.burn_epoch on the store, the v0.1 core
    path) still cannot leave the F1 record behind — the next
    reconstruction syncs the store burn into the record, destroys
    the shares, and refuses."""
    svc = threshold_service
    _migrated(svc)
    assert isinstance(_reconstruct(svc, 1), int)
    # Core burn: no wired machine, no note_external_burn call.
    svc.registry.burn_epoch(svc.epoch_store, 1)
    assert svc.epoch_store.is_burned(1) is True
    assert svc.epoch_keys.epochs[1].state == "ACTIVE"  # not yet synced
    with pytest.raises(SealError) as e:
        _reconstruct(svc, 1)
    assert "BURNED" in str(e.value)
    rec = svc.epoch_keys.epochs[1]
    assert rec.state == "BURNED"  # synced by the refused attempt
    assert all(s.y == 0 for s in
               rec.sharings[("ANCHOR", "customer")].shares)


def test_note_external_burn_contract(threshold_service):
    """note_external_burn: unknown epoch -> False (nothing to
    propagate to); an invalid declared outcome is a domain error;
    a valid note flips the record and destroys material, and a
    repeat note is idempotent."""
    svc = threshold_service
    svc.create_epoch(1)
    keys = svc.epoch_keys
    assert keys.note_external_burn(999, "BURNED") is False
    with pytest.raises(EpochLifecycleError):
        keys.note_external_burn(1, "ACTIVE")
    assert keys.epochs[1].state == "ACTIVE"
    assert keys.note_external_burn(1, "BURNED") is True
    assert keys.epochs[1].state == "BURNED"
    assert keys.note_external_burn(1, "BURNED") is True
