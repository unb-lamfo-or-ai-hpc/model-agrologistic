"""Scoped software admission for literal S1-Q fixtures, never agricultural data."""

from contextlib import contextmanager
from contextvars import ContextVar
from dataclasses import asdict
from functools import lru_cache

from src.logic.effective_baseline import identity
from src.logic.native_public_controls import PublicNativeConfig, public_solver_config
from src.logic.parametric_scenarios import source_identity

_ACTIVE = ContextVar("s1q_literal_public_control", default=None)


class S1QPublicConfig(PublicNativeConfig):
    """Separate 60-second software profile; ordinary S1-I remains withheld."""


def public_config():
    return S1QPublicConfig(**asdict(public_solver_config()))


@lru_cache(maxsize=2)
def _literal_records(source):
    from scripts.s1q_public_controls import NATIVE_CONTROLS, public_case
    from src.logic.mathematical_contract import canonical_hash

    records = []
    for mode in ("det", "sto"):
        for name in NATIVE_CONTROLS:
            data, cfg = public_case(name, mode)
            records.append((f"s1q-{mode}-{name}", asdict(cfg), identity(data, cfg),
                            canonical_hash(data.metadata)))
    if source_identity() != source:
        raise ValueError("Source changed during literal public admission construction.")
    return tuple(records)


def verify_literal(data, config, solver):
    """Compare complete fixtures; rebuild the internal catalogue after any source drift."""
    from src.logic.mathematical_contract import canonical_hash

    if type(solver) is not S1QPublicConfig or asdict(solver) != asdict(public_config()):
        raise ValueError("S1-Q requires its exact public software profile.")
    actual = asdict(config), identity(data, config), canonical_hash(data.metadata)
    for control_id, *expected in _literal_records(source_identity()):
        if actual == tuple(expected):
            return control_id
    raise ValueError("S1-Q admits literal public fixtures only.")


def require_active(data, config, solver):
    control_id = verify_literal(data, config, solver)
    if _ACTIVE.get() != (id(solver), control_id):
        raise RuntimeError("S1-Q public worker scope is not active.")
    return control_id


@contextmanager
def public_control_scope(data, config, solver):
    """A worker-local lease; no global environment/boolean execution override."""
    if _ACTIVE.get() is not None:
        raise RuntimeError("Nested public admission is forbidden.")
    control_id = verify_literal(data, config, solver)
    token = _ACTIVE.set((id(solver), control_id))
    try:
        yield control_id
    finally:
        _ACTIVE.reset(token)
