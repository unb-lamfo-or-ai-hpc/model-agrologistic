# Local input drafts

Run the input editor from the repository root with the dependencies used by
the Dash results viewer. Supply a local, verified normalized bundle and a
separate draft directory.

```powershell
python -m src.visualization.workbench_input_page `
  --bundle 'C:/path/to/normalized-v2' `
  --warehouse-db 'C:/path/to/agrologistic_s8_cases_v4.sqlite3' `
  --draft-dir 'C:/path/to/local-drafts'
```

Open [the local editor](http://127.0.0.1:8063/) and choose English,
Português or Español. The optional SQLite enables the Warehouses tab.
The S9-A results viewer runs separately.

Choose a reference population and mode, then download its quantity CSV
to see the valid keys and the `t/period` unit. Open the edited file,
review the totals and select **Save draft**. The domestic balance
subtracts domestic demand from supply. The export column shows the
sum of the upper bounds on export, which are optional flows.

The warehouse tab can preview an archived population or a custom,
ordered list of CDAs from the local registry. Review the existing
and candidate counts before saving. Each save writes a new JSON
draft with the source fingerprint. Keep the JSON and the source
bundle together for reuse. These drafts feed the next input
preparation step. Road qualification and optimizer admission are
separate workflows.
