# Local access observation and recovery diagnostics — 30 November 2026

The local environment returned successfully during this session. Get-Location,
Git, file reads and the existing Python interpreter completed with exit code 0.
No system recovery command was necessary. The initial symptoms were long or
intermittent tool latency, not a demonstrated filesystem denial or a proven
PowerShell defect. Root cause remains unknown.

The investigation used the openai-docs skill and the official
[Windows sandbox guide](https://learn.chatgpt.com/docs/windows/windows-sandbox).
That guide separates permission profiles from approval policy and recommends
checking effective restrictions rather than disabling the sandbox. This session
did not change sandbox configuration, ACLs, packages or machine settings.

## If the symptom recurs

Open an ordinary external PowerShell without a profile (`powershell.exe
-NoLogo -NoProfile`). From the repository, use read-only checks:

```powershell
Get-Location
Get-Content -LiteralPath .\PROJECT_STATE.md -TotalCount 3
git branch --show-current
```

Then invoke the already installed venv313 interpreter with `-B -c
"print('LOCAL_PYTHON_OK')"`, using its actual existing path. No model or solver
import is needed. These diagnose directory access, Git and Python; they do not
repair a daemon or assert a particular cause.

If these work externally while the app still cannot complete the same checks,
save the work and close/reopen the app normally when other active tasks can be
left safely. There is no reason from the present evidence to terminate all
Python/PowerShell processes, reset Git, reinstall dependencies, change license
configuration or relax the sandbox. No guessed service/daemon reset command is
prescribed. Further platform-specific remediation needs an actual error or log.
