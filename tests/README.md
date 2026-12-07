# Verification guide

The tests cover workbook and graph definitions, the optimization formulations, independent physical and economic validation, provenance, resource telemetry and the reviewed document build. Use the repository's Python 3.13 environment.

## Public, no-solver starting point

Run this from the repository root after [installing the test dependencies](../docs/mvp3_reproduction.md#public-checks-without-a-solver-license).

```shell
python -m pytest -q tests/test_mvp3_chronology.py tests/test_mvp3_s1i_refusal.py
```

These tests use fixtures and mocked native boundaries to check calendar order, cumulative supply and refusal before entering the solver. For changes to K or policy admission, select the relevant fixture tests in `test_mvp3_s1i.py`, `test_mvp3_s1i_refusal.py` and `test_effective_policy.py`. Read the test's scope and prerequisites before extending the selection.

## Evidence and release checks

- [Quality](../.github/workflows/quality.yml) checks lint, tests and distribution packaging. Use `python -m ruff check .` for the repository lint command. The complete suite includes backend-dependent tests, so record the environment and any skips.
- [Effective-data qualification](../.github/workflows/effective-data.yml) runs the covered data contract without a native solver. [Scope routing](../.github/workflows/ci-scope.yml) determines which checks apply to a PR.
- [Reviewed-manuscript tests](test_author_review_publication.py) and [Pages tests](test_pages_publication.py) check source custody, publication gating and public download integrity.
- The accepted small public native qualification and the full scientific experiments have separate scopes. Consult the [MVP3.0 evidence](../docs/mvp3_evidence.md) for accepted scientific results and their archive identities.

Tests that compare frozen evidence should retain the original expected values, units and acceptance criteria. Record a new reviewed lineage when inputs, executable source or controls change.
