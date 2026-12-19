"""Build a solver-free handoff for one frozen h500/STO/P0/K1 comparison."""

import argparse
import subprocess
import sys
from hashlib import file_digest, sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile

SOURCE_SHA = "e2d46b5bb63b956f051dd8786f6dd0dcdc1270461b0f43fd9c64e63675408665"
MANIFEST_SHA = "4889bfee9928c86d91319edbbfca46c6be847f45898cae40f62f9b17c3861354"
K1_SHA = "71d018b4a3d81f9212e5d2cde55e1315ad83d8a71ce22b9ea3919ddc38310bc5"
ACK = "MVP3_H500_STO_P0_K1_ONE_CASE"
QUAL = "scripts/qualify_mvp3_h300.py"
WORKER = "scripts/run_mvp3_scale_case.py"
SLURM = r"""#!/usr/bin/env bash
#SBATCH --job-name=mvp3-s8-h500-k1
#SBATCH --partition=amd-3tb
#SBATCH --qos=preempt
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=32
#SBATCH --hint=nomultithread
#SBATCH --mem=983040M
#SBATCH --time=12:00:00
#SBATCH --no-requeue
set -euo pipefail
umask 077
STAGE=${1:?Package directory}
RUN=${2:?Fresh results directory}
BASE=/home/vrrcelestino/model-agrologistic-mvp30
PY=/home/vrrcelestino/venv313_g14/bin/python
BUNDLE="$BASE/mvp3-single-case-20261201-v2/inputs/normalized-v2"
test "$(id -un)" = vrrcelestino
test "${SLURM_JOB_PARTITION:-}" = amd-3tb
(
    cd -- "$STAGE"
    sha256sum -c --quiet SOURCE.sha256
)
printf '%s  %s\n' \
    4889bfee9928c86d91319edbbfca46c6be847f45898cae40f62f9b17c3861354 "$BUNDLE/manifest.json" |
    sha256sum -c -
unset GRB_LICENSE_FILE
srun --ntasks=1 --cpus-per-task=32 --hint=nomultithread --cpu-bind=verbose \
    "$PY" -X utf8 -I -B "$STAGE/scripts/run_mvp3_scale_case.py" run \
    --population 500 --cpus 32 --bundle "$BUNDLE" \
    --qualification "$STAGE/qualifications.json" --output "$RUN/P0-sto-K1" \
    --license-file /home/vrrcelestino/model-agrologistic/secrets/gurobi.lic \
    --ack MVP3_H500_STO_P0_K1_ONE_CASE
"""
PREFLIGHT = """
import importlib.abc
import json
import sys
from pathlib import Path

class NoNative(importlib.abc.MetaPathFinder):
    def find_spec(self, fullname, path=None, target=None):
        if fullname.split('.')[0] in {'gurobipy','highspy','pyscipopt','pyomo','cplex','ortools'}:
            raise RuntimeError('Native import during S8 check: ' + fullname)

sys.meta_path.insert(0,NoNative())
sys.path.insert(0,sys.argv[1])
from scripts.qualify_mvp3_h300 import qualify
result = qualify(Path(sys.argv[2]), 500)
assert result['case']['K'] == 1 and result['optimizer_called'] is False
assert result['case']['population'] == 500
print(json.dumps({'500':result},indent=2,allow_nan=False))
"""


def require(ok, message):
    if not ok:
        raise ValueError(message)


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def verified_files(source):
    require(digest(source) == SOURCE_SHA, "Expected frozen scale v2 source")
    files = {}
    with ZipFile(source) as archive:
        for line in archive.read("SOURCE.sha256").decode("ascii").splitlines():
            checksum, name = line.split("  ", 1)
            data = archive.read(name)
            require(sha256(data).hexdigest() == checksum, name)
            if name.startswith("src/") or name in {
                QUAL,
                WORKER,
                "scripts/run_mvp3_single_case.py",
                "scripts/postprocess_mvp3_return.py",
                "scripts/summarize_mvp3_resources.py",
            }:
                files[name] = data
    return files


def adjust(raw, changes):
    value = raw.decode("utf8").replace("\r\n", "\n")
    for key, target in changes.items():
        require(key in value, f"Frozen wrapper differs: {key}")
        value = value.replace(key, target)
    return value.encode("utf8")


def prepare(source, bundle, output):
    import json

    files = verified_files(source)
    files[QUAL] = adjust(
        files[QUAL],
        {
            "STO/P0/K4": "STO/P0/K1",
            "K=4": "K=1",
            '"K": 4': '"K": 1',
            '"fixed_K_comparison"': '"matched_h500_K1_contrast"',
        },
    )
    files[WORKER] = adjust(
        files[WORKER],
        {
            "STO/P0/K4": "STO/P0/K1",
            "MVP3_STO_P0_K4_ONE_SCALE_CASE": ACK,
            "not in BASELINES": "!= 500",
            '("sto", "P0", 4)': '("sto", "P0", 1)',
            '"K": 4': '"K": 1',
            '"fixed_reference_K_from_h215"': '"matched_h500_K1_contrast"',
            "choices=BASELINES": "choices=(500,)",
        },
    )
    files["scripts/npad_h500_k1.sh"] = SLURM.encode("utf8")
    with TemporaryDirectory(dir=output.parent) as tmp:
        work = Path(tmp)
        for name, content in files.items():
            dst = work / name
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_bytes(content)
        target = work / "bundle"
        target.mkdir()
        with ZipFile(bundle) as archive:
            prefix = "inputs/normalized-v2/"
            manifest = archive.read(prefix + "manifest.json")
            require(sha256(manifest).hexdigest() == MANIFEST_SHA, "Wrong normalized manifest")
            (target / "manifest.json").write_bytes(manifest)
            for name, checksum in json.loads(manifest)["files"].items():
                require(Path(name).name == name, name)
                data = archive.read(prefix + name)
                require(sha256(data).hexdigest() == checksum, name)
                (target / name).write_bytes(data)
        response = subprocess.run(
            [sys.executable, "-I", "-B", "-X", "utf8", "-c", PREFLIGHT, str(work), str(target)],
            check=True,
            capture_output=True,
        )
        case = json.loads(response.stdout)["500"]
        require(case["effective_input_sha256"] == K1_SHA, "Wrong h500/K1 identity")
        files["qualifications.json"] = response.stdout
    with ZipFile(output, "x", compression=ZIP_DEFLATED) as archive:
        for name, content in sorted(files.items()):
            archive.writestr(name, content)
        archive.writestr(
            "SOURCE.sha256",
            "".join(
                f"{sha256(content).hexdigest()}  {name}\n"
                for name, content in sorted(files.items())
            ),
        )
    return case


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("source", "bundle", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    result = prepare(args.source, args.bundle, args.output)
    print(result)


if __name__ == "__main__":
    main()
