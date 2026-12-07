# S1-Q review against the official NPAD tutorial — 30 November 2026

The researcher requests review before performing the proposed resource update.
The official NPAD introduction, part 3, was retrieved successfully by a read-only
HTTPS request after the web reader failed. Both the multithreading and multiple
nodes sections were read. No tutorial commands were executed on NPAD.

Primary sources:

- [NPAD tutorial, multithreading](https://npad.ufrn.br/tutorials/intermediate/introduction_part_3/#script-para-multithreading).
- [NPAD tutorial, multiple nodes](https://npad.ufrn.br/tutorials/intermediate/introduction_part_3/#script-para-utilizacao-de-varios-nos).
- [SchedMD sbatch options](https://slurm.schedmd.com/sbatch.html).
- [SchedMD scontrol job parameters](https://slurm.schedmd.com/scontrol.html).

## Distinct interfaces and execution patterns

The NPAD examples use `#SBATCH` directives in a batch file. Nodes select the
node count, tasks describe launched processes, and CPUs per task reserve CPU
capacity for each process. The multiple-node example is a different execution
pattern from the shared-memory multithreading example. Its two nodes/two tasks
per node must not be copied into the finite, single-worker S1-Q qualification.

Our submitted public script already has the relevant directives:

```bash
#SBATCH --partition=intel-256
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
```

Four CPUs, rather than the tutorial's illustrative 32, are the reviewed public
software envelope and are enforced by the Linux admission. There is no
distributed Gurobi or MPI execution request. No second worker/rank is admitted.
The tutorial's OpenMP environment example is not evidence that Gurobi's native
Threads parameter should be changed. Keep the qualified automatic settings
and existing source/plan; do not add tuning or enlarge the allocation.

Separately, `NumNodes` is the documented scontrol job field/update parameter.
Its minimum/maximum representation `1-1` means one as both bounds, not two
nodes. It was never an intended `#SBATCH NumNodes=...` directive. The two
interfaces use different spellings; neither documentation makes the other's
syntax invalid. The batch script already follows the NPAD form.

## Correction of the earlier proposal

Reasserting the same one-node bounds was not a demonstrated diagnosis of the
pending `%D=2` discrepancy. The proposed update-plus-conditional-release recipe
is **withdrawn pending further diagnosis**. Do not run it. Its local helper is
disabled before any external command, with the prior text preserved separately.
No update/release has been reported by the operator; the last supplied snapshot
remains JobHeldUser, no NodeList, no runtime, Requeue=0 and Restarts=0.

The repeated scontrol one-node bounds/TRES and squeue two-node value are retained
as conflicting observations, without declaring a proven Slurm bug, a two-node
allocation or harmless display behavior. Reading the tutorial does not resolve
the discrepancy. Any next diagnosis should inspect client versions/raw scheduler
fields or site behavior read-only, rather than changing resources to match an
example or submitting another job.

There is no reason from these examples to cancel/recreate job 2303214, change
partition, request 32 CPUs, enable multiple tasks/nodes or edit the frozen
package. Preserve all original evidence and PR167. The user retains control
over every NPAD operation; no agent SSH/job action or optimization occurred.
