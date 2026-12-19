"""Check whether the observed population selection reproduces the registry prefixes."""

import argparse
import hashlib
import json
import runpy
from pathlib import Path

import pandas as pd


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("registry", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    source = args.registry
    assert (
        hashlib.sha256(source.read_bytes()).hexdigest()
        == "68b9933cc171541b151b7ea60c5d0501d5cecc01675819777af1ffefc11cbe7b"
    )
    pop = runpy.run_path("src/logic/warehouse_population.py")
    r = pd.read_excel(source, sheet_name="Registry", engine="openpyxl")
    cap = pop["STATIC_CAPACITY"]
    pool = r[(r.Status == "Candidato") & (r[cap] > 0)]
    anchor = pool[pool.Em_h215 == 1]
    print(len(pool), len(anchor))
    assert len(anchor) == 69
    ext = pop["_rank_candidates"](pool[pool.Em_h215 != 1], pop["DEFAULT_SELECTION_SEED"])
    observed = pool[pool.Em_h500 == 1]
    remaining = ext[~ext.CDA.isin(observed.CDA)]
    assert len(observed) == 354
    result = []
    for h in [215, 300, 400, 500, 600, 800, 900, 1000]:
        cand = pd.concat([anchor, ext.iloc[: h - 215]])
        if h <= 500:
            diff = set(cand.CDA) ^ set(pool.loc[pool["Em_h" + str(h)] == 1, "CDA"])
            print(h, len(diff))
            if h == 500:
                print(pool[pool.CDA.isin(diff)][["Município", "UF", cap, "Em_h500"]])
                cand = observed
            else:
                assert not diff
            assert (cand[cap] == cand.candidate_limit_t).all()
        else:
            cand = pd.concat([observed, remaining.iloc[: h - 500]])
        assert cand.CDA.nunique() == h - 146
        assert cand.Latitude.between(-34, 6).all() and cand.Longitude.between(-75, -31).all()
        result.append(
            dict(
                h=h,
                candidates=len(cand),
                registry_sum_t=float(cand[cap].sum()),
                extra_t=float(remaining.iloc[: h - 500][cap].sum()) if h > 500 else 0,
                status="matched" if h <= 500 else "registry_sensitivity_only",
            )
        )
    print(result)
    with args.output.open("x", encoding="utf-8") as stream:
        json.dump(result, stream, indent=2)


if __name__ == "__main__":
    main()
