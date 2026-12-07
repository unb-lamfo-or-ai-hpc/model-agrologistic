"""Verify scoped custody at each integration boundary on a develop-to-main promotion."""

import argparse
import os
import subprocess
from pathlib import Path

CUSTODY_SCRIPT = "scripts/verify_historical_custody.py"
SHARED_PROTECTED = (
    "src/logic",
    "data",
    "manuscript",
    "scripts/gurobi14_h215_compat.py",
    "scripts/h300_gurobi_root_campaign.py",
)
SCOPES = {
    "gurobi14": (
        (
            "experiments/gurobi14_shared106_inventory_20261120.json",
            "tests/test_gurobi14_shared_inventory.py",
            "scripts/npad_gurobi14_clone.sh",
            "scripts/gurobi14_h215_compat.py",
            "scripts/collect_gurobi14_2278573.sh",
            "scripts/npad_gurobi14_h215_compat.sh",
            "tests/test_gurobi14_environment_preparation.py",
            "tests/test_gurobi14_h215_compat.py",
            ".github/workflows/gurobi14-environment.yml",
        ),
        (
            "src/logic/optimization_gurobipy.py", "src/logic/optimization_gurobipy_stochastic.py",
            "src/logic/mathematical_contract.py", "src/logic/model_config.py",
            "src/logic/solution_validation.py", "experiments/mvp2_scalar_r3a_h215.yaml",
        ),
    ),
    "t1-hashdeps": (
        ("scripts/t1/verify_hash_dependencies.py", "scripts/t1/npad_t1_hashdeps.sh",
         "tests/test_t1_hashdeps_preparation.py", ".github/workflows/t1-hashdeps.yml"),
        SHARED_PROTECTED,
    ),
    "t2": (
        ("scripts/t2", "tests/t2", "docs/mvp3_t2_verification_protocol_20261123.md",
         "docs/mvp3_t3_protocol_readiness_20261123.md",
         "docs/evidence/mvp3_t3_readiness_20261123.json",
         ".github/workflows/t2-reconciliation.yml"),
        (*SHARED_PROTECTED, "pyproject.toml", "scripts/t1", "scripts/h215_policy_campaign.py"),
    ),
}


def is_promotion(env):
    return (
        env.get("GITHUB_EVENT_NAME") == "pull_request"
        and env.get("CUSTODY_BASE_REF") == "main"
        and env.get("CUSTODY_HEAD_REF") == "develop"
        and bool(env.get("GITHUB_REPOSITORY"))
        and env.get("CUSTODY_HEAD_REPOSITORY") == env["GITHUB_REPOSITORY"]
    )


def git(repository, *args):
    return subprocess.run(
        ["git", "-C", str(repository), *args], check=True, capture_output=True, text=True,
    ).stdout


def compare_protected(repository, base, head, paths):
    changed = git(repository, "diff", "--name-only", base, head, "--", *paths).splitlines()
    if changed:
        raise ValueError(f"Protected files changed at {head}: " + ", ".join(changed))


def verify(repository, group, base, head, *, promotion=False):
    controls, protected = SCOPES[group]
    if not promotion:
        compare_protected(repository, base, head, protected)
        return None

    git(repository, "merge-base", "--is-ancestor", base, head)
    revisions = git(repository, "rev-list", "--first-parent", "--reverse",
                    f"{base}..{head}").splitlines()
    verified = []
    for revision in revisions:
        parent = f"{revision}^1"
        if git(repository, "diff", "--name-only", parent, revision, "--",
               *controls, CUSTODY_SCRIPT).strip():
            compare_protected(repository, parent, revision, protected)
            verified.append(revision)
    return verified


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("group", choices=SCOPES)
    parser.add_argument("base")
    parser.add_argument("head")
    parser.add_argument("--repository", type=Path, default=Path.cwd())
    args = parser.parse_args()
    checked = verify(args.repository, args.group, args.base, args.head,
                     promotion=is_promotion(os.environ))
    if checked is None:
        print("Protected paths unchanged across the scoped pull request.")
    else:
        print(f"Verified {len(checked)} historical custody integrations.")
        for revision in checked:
            print(revision)


if __name__ == "__main__":
    main()
