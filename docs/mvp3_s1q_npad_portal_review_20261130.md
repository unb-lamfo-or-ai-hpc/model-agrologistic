# S1-Q review of the NPAD tutorials portal — 30 November 2026

The researcher requests the portal to be reviewed before further NPAD job
action. The index and all **20 tutorial articles** linked in its navigation
were retrieved by public HTTPS and their complete extracted article text read.
The local snapshot manifest records each URL, status, length and HTML SHA-256.
Linked external projects, videos and image-only details were not independently
audited. No tutorial program, installer, transfer or cluster command was run.

This supplements the earlier part-3 review. It does not authorize another
submission or release the already held job 2303214.

## Coverage and disposition

| Official page | Relevance to the existing S1-Q contract |
| --- | --- |
| [Portal](https://npad.ufrn.br/tutorials/) | Index and coverage inventory. |
| [Asking for help](https://npad.ufrn.br/tutorials/beginner/pedindo-ajuda/) | Preserve exact text, username, job ID, path and attempted command for site diagnosis. No message is sent. |
| [Introduction 1](https://npad.ufrn.br/tutorials/beginner/introduction_part_1/) | SSH access and keys; existing researcher credentials/session remain untouched. |
| [Introduction 2](https://npad.ufrn.br/tutorials/beginner/introduction_part_2/) | Batch execution, login/compute distinction, stdout and partition choice. |
| [Gnome Files](https://npad.ufrn.br/tutorials/beginner/gnome_files/) | Reviewed alternative transfer client; no switch from MobaXterm. |
| [WinSCP](https://npad.ufrn.br/tutorials/beginner/winscp/) | Reviewed alternative transfer client; no installation/conversion. |
| [SCP](https://npad.ufrn.br/tutorials/beginner/scp/) | Port-aware alternative; superseded by the researcher's manual transfer choice. |
| [rsync](https://npad.ufrn.br/tutorials/beginner/rsync/) | Reviewed; no synchronization or remote mutation. |
| [PuTTY](https://npad.ufrn.br/tutorials/beginner/putty/) | Reviewed; no new key/session configuration. |
| [MobaXterm](https://npad.ufrn.br/tutorials/beginner/mobaxterm/) | Existing session uses the site's host/4422/private-key configuration. Manual SFTP remains selected. |
| [Introduction 3](https://npad.ufrn.br/tutorials/intermediate/introduction_part_3/) | CPU/task/node distinction, memory, time, shared files and temporary storage. |
| [Slurm commands](https://npad.ufrn.br/tutorials/intermediate/slurm_commands/) | Queue states/resources/priority; example partition names are not a fresh inventory. |
| [GPU](https://npad.ufrn.br/tutorials/intermediate/gpu/) | Read; outside this CPU qualification. |
| [Application installation](https://npad.ufrn.br/tutorials/intermediate/install_apps/) | Read; no install/build needed in the verified existing environment. |
| [Conda](https://npad.ufrn.br/tutorials/intermediate/conda/) | Environment selection matters inside a batch job; no clone, pip/Conda change or ambiguous python executable. |
| [OpenMP](https://npad.ufrn.br/tutorials/advanced/openmp/) | Shared-memory threading on one node; not permission to set Gurobi tuning from an OpenMP example. |
| [MPI](https://npad.ufrn.br/tutorials/advanced/mpi/) | Multiple coordinated processes are a distinct execution model; do not launch duplicate independent workers. |
| [Job arrays](https://npad.ufrn.br/tutorials/advanced/job_array/) | Repeat a script for independent elements; excluded by the one-job/one-worker contract. |
| [Rust/tch-rs](https://npad.ufrn.br/tutorials/advanced/tch-rs/) | Read; unrelated GPU/deep-learning compilation example, no execution. |
| [Jupyter](https://npad.ufrn.br/tutorials/advanced/jupyter/) | Read; no server, tunnel or interactive replacement of the finite worker. |
| [Singularity](https://npad.ufrn.br/tutorials/advanced/singularity/) | Read; no container build/download or change of runtime basis. |

## Review against the prepared execution

The prepared batch file already requests one node, one task and four CPUs per
task. This matches the relevant execution pattern; the 32-CPU example is not a
site minimum. Gurobi Method=-1/Threads=0 and remaining native defaults remain
unchanged. MPI, arrays, distributed workers and unrelated tutorial examples
are not adopted. Keep 16 native controls plus 16 non-native guards sequential.

The explicit 4G memory request is distinct from per-CPU defaults. The 46-minute
allocation and 2,700-second parent timeout remain the reviewed public envelope.
General tutorial tables do not replace the fresh accepted scheduler request.
Documented CPU preemption time guidance likewise does not prove a current job
outcome or override the observed QOS/association. Keep no-requeue/one-use guards.

The Conda tutorial emphasizes choosing the environment used by batch execution.
Here the worker invokes the known interpreter by absolute path instead of
relying on an unqualified python command. Installed metadata was accepted;
actual loaded engine, dependencies, license and disposal still need the compute
receipts. No activation/install/module changes are inferred as necessary.

User directions take precedence over generic examples: every new artifact
stays inside model-agrologistic-mvp30, transfer remains manual MobaXterm, and
the existing environment/license are referenced in place. The tutorial's
scratch example is not applied to move originals or leave accepted evidence
in temporary storage. No keys, shell profiles, home-root files or packages change.

Some portal examples use historical partitions (such as test/cluster/service)
not present in the supplied current sinfo. Do not copy them or their example
resource sizes blindly. Read the actual association/partition/job receipts.
One part-3 task-count sentence is ambiguous between total/per-node tasks;
the dedicated MPI example and Slurm option definitions distinguish those
quantities explicitly. No extra processes are inferred from that sentence.

## Unresolved held-job discrepancy and withdrawn action

NumNodes=1-1 is the documented scontrol minimum/maximum representation of one
node, whereas #SBATCH --nodes=1 is the batch-file spelling. Both are valid in
their respective interfaces. The tutorial does not explain why this pending
job's squeue %D remains 2 while scontrol bounds/TRES remain one and NodeList is
empty. The root cause is still unknown; no two-node allocation or display-only
bug is asserted.

The earlier resource-reassertion/conditional-release proposal remains withdrawn
and its helper disabled. Reading this portal does not restore that proposal.
No resources, job ID, source bytes, claim or plan were changed. The last supplied
snapshot of 2303214 is still JobHeldUser with no running solver/result.

Next diagnosis should be read-only: compare client versions and raw scheduler
fields, or use the site's support route with a concrete evidence package.
No mail/contact is sent without explicit instructions. Do not resubmit, cancel,
edit frozen job files or release the job solely because a tutorial example is
syntactically similar. Site explanation or consistent raw allocation/request
fields are still needed to close that review.

## Preserved scope

PR167 remains preserved, as do original inputs, public v1–v4 and all consumed
attempts. No h215, new solver invocation, cluster connection, scheduler update,
release, submission or merge was performed during this public documentation
review. The HTML/text snapshots are local reading artifacts, not new research
inputs or a redistributed copy of the portal in the scientific package.
