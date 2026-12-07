import subprocess

import pytest

from scripts.verify_historical_custody import is_promotion, verify


def commit(repository, title, changes):
    for filename, text in changes.items():
        file = repository / filename
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(text, encoding="utf-8")
    subprocess.run(["git", "-C", str(repository), "add", "--", "."], check=True)
    subprocess.run(["git", "-C", str(repository), "commit", "-qm", title], check=True)
    return subprocess.check_output(
        ["git", "-C", str(repository), "rev-parse", "HEAD"], text=True,
    ).strip()


def test_promotion_checks_historical_change_boundaries(tmp_path):
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    for name, value in {"user.email": "test@example.invalid", "user.name": "Test"}.items():
        subprocess.run(["git", "-C", str(tmp_path), "config", name, value], check=True)
    base = commit(tmp_path, "baseline", {"model.txt": "baseline"})
    source = commit(tmp_path, "T2 controls", {"scripts/t2/verify.py": "original"})
    later = commit(tmp_path, "unrelated scientific update", {
        "src/logic/optimization_gurobipy.py": "later approved source",
        "scripts/effective_ci_scope.py": "other routing",
    })

    assert verify(tmp_path, "t2", base, later, promotion=True) == [source]
    with pytest.raises(ValueError, match="Protected files changed"):
        verify(tmp_path, "t2", base, later)

    mixed = commit(tmp_path, "mixed T2 and protected changes", {
        "scripts/t2/verify.py": "changed control",
        "src/logic/optimization_gurobipy.py": "changed together",
    })
    with pytest.raises(ValueError, match="Protected files changed"):
        verify(tmp_path, "t2", base, mixed, promotion=True)
    with pytest.raises(subprocess.CalledProcessError):
        verify(tmp_path, "t2", mixed, base, promotion=True)


def test_promotion_requires_same_repository_and_exact_branch_pair():
    event = {
        "GITHUB_EVENT_NAME": "pull_request",
        "GITHUB_REPOSITORY": "owner/project",
        "CUSTODY_HEAD_REPOSITORY": "owner/project",
        "CUSTODY_HEAD_REF": "develop",
        "CUSTODY_BASE_REF": "main",
    }
    assert is_promotion(event)
    assert not is_promotion({**event, "CUSTODY_HEAD_REPOSITORY": "fork/project"})
    assert not is_promotion({**event, "CUSTODY_HEAD_REF": "feature"})
    assert not is_promotion({**event, "CUSTODY_BASE_REF": "develop"})
