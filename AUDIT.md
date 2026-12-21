# Module 11 acceptance record · 21 December 2026

The requirements come from the Module 11 contents of the Gp-A15 work division. This records implementation work separately from personal credit.

| Requirement | At aabb83b | Integrated result and evidence |
| --- | --- | --- |
| A · bounds, initial value, syscall registration | Implemented | Retained 1, MINQUANTUM, MAXQUANTUM and number 23. Added observation number 24 end to end. |
| A · setter and concurrent access | Partial, diagnostic only | sys_setquantum calls setquantum. Central bounds check precedes atomic store. Invalid values return -1 without changing state. No success convention was confirmed, so success is 0. |
| A · command | Partial | Shared decimal parser checks for overflow. Syntax and kernel rejections exit 1. Valid command exits 0. |
| A · normal, boundary, invalid and preservation tests | Partial, unregistered | qtest registered. Both validation logs show PASS for boot, min, max, retained 7, return values and command statuses. All 100 allowed values checked in a loop. |
| B · per-process slice and both traps | Missing | timertick charges the current process once per timer only. With q=1 both validation logs show user=1 and kernel=1. With q=3 schedtest saw used=2 before expiry and zero after dispatch. |
| B · resets and live update | Missing | allocproc initializes private counts. Scheduler resets used under the process lock. Test changed 100 to 1 after accumulating ticks, verified retention and subsequent expiry, waited for 70 children and observed sleep wakeups. |
| B · dispatch accounting and SMP | Missing | One atomic 64-bit increment per RUNNABLE selection. schedtest observed increasing dispatches. Six children each performed 3,000 valid writes, rejected 101 and checked the observed range. Passed at CPUS=1 and 3. |
| C · workloads and timing | Missing | qbench runs both worker types in one executable. Parent collects fixed records after reaping children. Four 32-byte records fit the 512-byte pipe. Counter differences exclude result printing. |
| C · repeated experiments, analysis and plots | Missing | 18 complete rows, five wakes each. Raw CSV, summary CSV, SVG and report page 3. |
| A/B/C · build, changed functions, design, test results, limitations, attribution, packaging and viva | Missing | README, four-page PDF with contribution table and references, this checklist, driver, analysis and ZIP. |

## Submission metadata and evidence

National University of Sciences & Technology (NUST) · SEECS · CS-333 Operating Systems (2+1) · Fall 2026 · BSCS-14A · Engr Taufique-ur-Rehman · Gp-A15.

The final metadata pass corrected the group identifier, filenames, institutional details and roster in the documents and generators. VIDEO_DEMO.md supplies the recording sequence. The kernel, workloads and benchmark inputs are unchanged. The 18 runs and 69 quick tests are retained execution evidence, rechecked by verify.py. The final archive is tested separately with a clean build, shell demo and multicore smoke tests.

## Verification details

- Initial kernel compilation found that this checkout requires the process size argument to copyout. Corrected and rebuilt from clean source. No temporary syscall or trap patch remains.
- results/single.log records a separate one-CPU shell demo. results/multi.log records three CPUs and all 69 quick tests ending in ALL TESTS PASSED, including preempt, fork, wait, kill, pipes, filesystem and memory tests. Slow usertests were outside the executed subset.
- results/bench.log records the audit rerun with per-worker wake checks and full command tests. All inputs were valid decimal numbers. results/validation1.log and validation3.log are clean rebuild checks with the expanded tests.
- Time is sampled beside the SLEEPING to RUNNABLE and RUNNABLE to RUNNING transitions under p->lock, excluding swtch and return to user space. Clock ticks advance on hart 0 only. Dispatch counts include unrelated activity. Timing assertions assume a lightly loaded guest. The isolated migration probe recorded three cross-hart resumes for PID 3, all with used moving from 2 to 0. See results/migration.log. The extra hart field exists only in the temporary diagnostic build.
- No individual reviews or instructor approval were inferred. The team still needs to confirm the base, record actual personal contributions, perform A reviews B, B reviews C, C reviews A, and rehearse individually. Branch creation and main integration were not performed.

## Viva prompts

**Why use >= instead of ==?** A new limit can already be below the ticks used. The next timer must still pre-empt.

**Why avoid a quantum lock?** A relaxed atomic load gives a single value without adding a lock to interrupt handling. No other state is published with that value. The latest competing store determines the shared limit.

**Why is used private?** A process runs on one CPU at a time. The interrupt handler runs with interrupts off. Dispatch holds the process lock. A migrated process starts with a fresh slice.

**What does sched do?** yield sets RUNNABLE and calls sched under p->lock. sched saves the process context and switches to the CPU scheduler. A new selection counts once.

**Why can a long slice slow the whole job?** Once CPU bursts fit within a slice, further increases save no timer yields. A late sleeper may finish its remaining pauses after the other workers exit.

**What would improve confidence?** Use longer bursts, randomized order, more repetitions and direct measurements of switch cost. Explain the automation and distinguish assigned work from verified authorship.

## Final quality-control audit

**Decision** — Technical submission passes the executed checks. Human sign-off is outstanding. The confirmed submission identifier is Gp-A15 for Module 11, BSCS-14A. The historical work-division filename refers to Module 15. Paths below are relative to xv6-riscv for C code and the repository root for scripts and documents. V1 and V3 denote results/validation1.log and results/validation3.log.

| Check | Implementation or control | Evidence and submission location | Outcome |
|---|---|---|---|
| 1 · A, B and C scope | A calls and CLI, B kernel and tests, C worker roles and evaluation as mapped below | README, Makefile UPROGS, PDF pp. 1–4 and this record | Pass for technical scope |
| 2 · Syscall contract | kernel/syscall.h numbers 23 and 24, syscall.c table, sysproc.c sys_setquantum and sys_schedstat, user/usys.pl and user/user.h | user/qtest.c main, command and current, V1/V3, PDF p. 1 | 0 on success, -1 on rejection. CLI exits 0 or 1 |
| 3 · Global synchronization | kernel/param.h MINQUANTUM and MAXQUANTUM, proc.c static quantum, setquantum and getquantum | user/schedtest.c race, V1/V3, PDF pp. 1–2 | Only atomic loads and stores after initialization |
| 4 · Charge once | kernel/trap.c devintr returns 2 for a timer. usertrap or kerneltrap calls proc.c timertick once. clockintr only handles timekeeping and rearming | schedtest main accumulates 2 then dispatches on 3, V1/V3 | Pass for running, pre-emptible processes |
| 5 · Default compatibility | timertick uses ++used >= getquantum(). At 1 every eligible event yields. Original killed branch exits first, idle hart has no process | schedtest spin and getpid phases, results/multi.log, PDF p. 2 | Same policy, extra instrumentation costs |
| 6 · Process lifecycle | kernel/proc.h fields, proc.c allocproc, kfork, scheduler, yield, sched, sleep, wakeup, kkill and freeproc | 70 fork/wait pairs exceed NPROC=64, pause and live change, migration.py and results/migration.log | Pass including diagnostic migration |
| 7 · Concurrency | Scheduler updates under p->lock. Running process owns its private counters. getschedstat uses push_off and pop_off before copyout. No new lock in clockintr or yield | proc.c, spinlock.c, trap.c, race and 69 regressions | No new inversion, race or unsafe interrupt call found. Exhaustive interleavings unverified |
| 8 · Dispatch definition | proc.c scheduler increments one relaxed 64-bit counter before RUNNING. No increments in swtch | user/qbench.c main differences, schedtest dispatch progress, PDF pp. 2–4 | Counts selections including same PID |
| 9 · Wake latency | wakeup and kkill timestamp genuine sleeping transitions. scheduler consumes timestamp once at selection under lock | kernel/schedstat.h, qbench worker per-child checks, migration.log and bench.log | Five sleeper wakes, no worker wakes. Excludes return to user |
| 10 · Fixed work | qbench worker runs 200 million volatile iterations per CPU child, three seeds, sleeper first with five pause(1) calls | run.py bench, results/bench.log and PDF p. 4 | Same work all 18 times |
| 11 · Timing | qbench main samples uptime then schedstat before first fork and after final wait, reads pipe and prints afterwards | raw.csv, PDF p. 4 | Includes creation, child writes and reaping. Reads can straddle a tick. Worker yield deltas cover child bodies only |
| 12 · Recalculation | analyse.py analyse and independent verify.py check_data | bench.log to raw.csv to summary.csv | 18/18 rows and 72/72 statistics agree within CSV rounding |
| 13 · Plots and PDF | analyse.py plot and report.py Cairo table and chart | verify.py checks SVG labels, heights and SD spans, PDF text and bar widths | 24 SVG bars, 24 PDF value pairs and 12 PDF bars |
| 14 · Interpretation | README results and PDF p. 3 | Compare single-core means and sample SD | No direct switch-cost or throughput inference |
| 15 · Executed tests | run.py waits for guest prompts and pass markers | results/single.log, V1, V3, multi.log, migration.log | Pass, migration separately instrumented |
| 16 · Regression count | user/usertests.c quicktests and drivetests | verify.py check_tests compares names in order, per-test OK and suite marker | All 69. Expected child faults in protection tests end in OK |
| 17 · Provenance | Fresh QEMU runs, deterministic transforms and independent checks | results/bench.log and verify.py | No discrepancy found. Historical authenticity cannot be proved from unsigned logs alone |
| 18 · ZIP | package.py after make clean | CS333_Gp-A15_M11.zip includes tree, README, report, scripts, evidence and licenses | Clean extraction tested |
| 19 · Report | report.py start, table, page and text bounds | CS333_Gp-A15_M11.pdf | Four pages, correct name, chart, results and contribution tables |
| 20 · Identity | README header and PDF pp. 1, 4 | Confirmed roster | Pass. Hina Maryam 502680, Ayesha Saddiqua 515152, Muhammad Salman Butt 501307 |
| 21 · Reproduction | README build and live demo, run.py | Clean extracted build, one-CPU demo and three-CPU validation | Pass |
| 22 · Hygiene | make clean, package.py file checks and final manifest comparison | ZIP, git diff --check | Source tree and requested deliverables only. No detected credentials or guest binaries |
| 23 · Completeness | user/qticks.h parse_ticks, setquantum.c main, qtest command and range tests | V1/V3, including empty, extra, malformed, overflow, valid and rejected inputs | No required stub or TODO found |
| 24 · Base | Original project import 24d630e compared to MIT fa2ddcb | Provenance below | Contents match. Instructor approval unverified |
| 25 · Remote | Read-only git ls-remote origin refs/heads/main | Provenance below | Same as HEAD at check time. Local edits remain outside main |

### Findings by severity

- **Critical** — None found.
- **Major** — The original evaluator accepted five aggregate wakes without enforcing their origin. No evidence showed contaminated original data. The worker now checks its own wake count and timing and the parent verifies both quantum endpoints. Repeated the entire sweep. Report generation now checks the logs and derives yield values from data. The new 10-tick runs contained one worker timer yield in total.
- **Minor** — The old kernel-loop assertion could count an earlier kernel yield. It now takes a fresh baseline. Tests check setters and pause, and qtest explicitly logs the 100-value sweep. Moved wake totals out of a misleading lock-only field group without changing runtime ownership. Restored the two imported executable modes. Added independent evidence checks and restricted packaged result files.
- **Unverified** — Slow usertests, crash tests, every possible scheduling interleaving, independent human review and instructor approval. The linker reports RWX segments for the xv6 kernel and _forktest. The project leaves upstream linker scripts unchanged.
- **Administrative** — Confirm individual contributions, base approval, individual WSL builds, team agreement, member branches, peer review cycle, full rehearsal and mock viva. Integration on main is outside this authorization. Demo leads A, B and C cover the syscall, pre-emption and evaluation respectively using the README sequence. BSCS-14A is scheduled for 30 December, 10 am to 1 pm per the supplied plan.

### Provenance and inventory

On 21 December 2026, git ls-remote origin refs/heads/main returned aabb83bd5c8c009b24494b44775c0017addd0460, also HEAD on memberB-preempt. GitHub's [MIT commit](https://github.com/mit-pdos/xv6-riscv/commit/fa2ddcb7ca87a77af579380a6eafd5aff163b44f) has [tree 5330945](https://api.github.com/repos/mit-pdos/xv6-riscv/git/trees/5330945742117f63ccea4ac64ef75f33907e63e9?recursive=1). All 82 blob IDs match the import at 24d630e:xv6-riscv. Tree hashes differed because test-xv6.py and user/usys.pl were imported with mode 100644 instead of 100755. This establishes content equivalence to the team reference only.

Changes relative to aabb83b include the work-division metadata, README.md, xv6-riscv/Makefile, kernel/{defs.h,proc.c,proc.h,syscall.c,syscall.h,sysproc.c,trap.c}, user/{qtest.c,setquantum.c,user.h,usys.pl} and the mode of test-xv6.py. New source files are kernel/schedstat.h and user/{qbench.c,qticks.h,schedtest.c}. New supporting files are AUDIT.md, VIDEO_DEMO.md, run.py, analyse.py, verify.py, migration.py, report.py, package.py, the nine files in results and both named submission artifacts. Existing kernel/param.h bounds were retained.
