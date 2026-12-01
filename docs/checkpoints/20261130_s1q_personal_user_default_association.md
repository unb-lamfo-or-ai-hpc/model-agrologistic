# S1-Q personal user/default association and test-only return — 30 November 2026

The operator requests all submissions under personal user vrrcelestino, omitting
explicit reference to the group association. Preserve that preference. Slurm's
user identity and resource accounting association are distinct. Omit --account
and clear inherited SBATCH_ACCOUNT in the command's child environment; do not
invent a Slurm account named vrrcelestino or impersonate a different user. The
default accounting field may still resolve to sxdsouza under existing policy.

The frozen controller's `submit` phase explicitly passes the historical billing
account, so it is superseded for submission by the reviewed user-default recipe.
Do not edit/reupload the frozen ZIP, prepared claim or old admission.json. Use
the same exclusive submission-intent.json/job-id.txt paths so both submission
routes cannot create new jobs independently. Existing release/status/collect
phases remain reusable because they contain no account/user override.

The supplied output is the previous sbatch --test-only return. Identifier
2303201, start 2026-11-30T16:56:53 and node r1i3n10 are scheduler test predictions,
not proof of a submitted job. The operator's sacct query returned a header only.
No real job is inferred, released or cancelled. Never manually release that
test-only identifier. See the [preserved report](../evidence/mvp3_s1q_npad_admission_test_reported_20261130.json).

The new recipe verifies id -un=vrrcelestino, current source/plan and original
job-script bytes, refuses any prior submission/start receipts, repeats the
non-submitting test with the default association, then can submit exactly one
held public job with explicit --no-requeue. It records the actual returned job
ID, distinct from any prediction, and stops before release. No solver change,
package change, new data or extra qualification run is introduced.

Official [sbatch reference](https://slurm.schedmd.com/sbatch.html) defines
--account as resource charging and --test-only as a non-submitting scheduling
estimate. Final UserId, default Account, Requeue and resource paths must be
read from the actual held job before manual release. The site may override
requeue settings; the original one-use claim guard remains mandatory.

No agent NPAD connection/submission, h215, native optimization, PR mutation or
merge occurred. PR167, all originals, v1–v4 and the Windows consumed attempt
remain preserved.
