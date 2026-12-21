# CS-333 xv6 Project: Module 11 Work Division

**Module 11: Configurable Time Quantum** | Group: Gp-A15 | Section: BSCS-14A | Instructor: Engr Taufique-ur-Rehman

National University of Sciences & Technology (NUST) · SEECS · CS-333 Operating Systems (2+1) · Fall 2026

Working commit: `fa2ddcb` (latest xv6-riscv at setup). Replace it if the instructor names a different approved revision.

|  Member  |  Name  | CMS ID |
| -------- | ------ | ------ |
| Member A | Muhammad Salman Butt | 501307 |
| Member B | Hina Maryam | 502680 |
| Member C | Ayesha Saddiqua | 515152 |

## 1. What the project is (short version)

Module 11 modifies the xv6 kernel scheduler, so it is mostly **kernel code** plus a small user command and test programs. The handout asks us to:

- **Implement:** add a `setquantum` system call that sets a bounded, system-wide time quantum, and apply it consistently whenever a timer interrupt pre-empts a process.
- **Test and analyse:** compare the default quantum with a changed one on the same workload, and explain the effect on responsiveness and scheduling overhead.
- **Starting point:** xv6 currently pre-empts the running process on every timer interrupt, so its quantum is one tick, hard-coded. Our change makes that N ticks, and the default of 1 must behave exactly as before.

**Marks (20):** implementation 5, testing 3, analysis 5, report/demo 1, ethics 1, then individual viva 5 (practical 1, analytical 2, ethics/contribution 2). The viva is individual, so **every member must understand all of the code**, not just their own part.

## 2. Deliverables

1. **ZIP** of the modified xv6 tree, test programs/scripts and README (build/run steps, commit ID, build environment). Run `make clean` first. Name: `CS333_Gp-A15_M11.zip`
2. **PDF report** (3 to 5 pages plus appendices): problem, OS concept, design, changed files/functions, test results, analysis, limitations, references. Must include a results table, a trace or plot, and a **contribution table**. Name: `CS333_Gp-A15_M11.pdf`
3. **Live demo and individual viva** in the final teaching week: CS14C Mon 28 Dec (2 to 5 pm), CS14A Wed 30 Dec (10 am to 1 pm), CS14B Wed 30 Dec (2 to 5 pm). **Our section (BSCS-14A): Wed 30 Dec, 10 am to 1 pm.**
4. **AI-use declaration and attribution** in the README and report (cite anything external; say plainly if AI helped, and make sure you can explain every line).

Section, group ID, module number, names and CMS IDs go on the report and README.

## 3. Rough approach

1. **Read the existing code first**: `kernel/start.c` (`timerinit` sets the timer interval), `kernel/trap.c` (`usertrap`, `kerneltrap` and `clockintr` handle the timer interrupt and call `yield()`), `kernel/proc.c` (`yield`, `sched`, `scheduler`). Check the names against your commit.
2. **Agree the design and write it down**: units (ticks), default (1, so behaviour is unchanged), minimum and maximum, what `setquantum` returns, where the quantum variable lives, and when a process's tick count resets. A and B depend on this, so settle it on day one.
3. **System call plumbing** (copy how `uptime` is wired): number in `kernel/syscall.h`, table entry in `kernel/syscall.c`, `sys_setquantum` in `kernel/sysproc.c`, stub in `user/usys.pl`, prototype in `user/user.h`. Reject values outside the bounds.
4. **Pre-emption change**: add a per-process tick counter to `struct proc`. On each timer interrupt, increment it and call `yield()` only when it reaches the quantum. Reset it when the process is scheduled. Do this in both `usertrap` and `kerneltrap` so the quantum applies consistently.
5. **User command and test programs**: `user/setquantum.c` plus workload programs, all added to `UPROGS` in the Makefile.
6. **Tests (at least 3 reproducible)**: normal (default unchanged, a valid change takes effect), boundary (minimum and maximum), invalid input (0, negative, above the maximum are rejected and the quantum stays as it was). Record expected vs actual output.
7. **Experiment**: run the same workload (for example several CPU-bound processes plus one that sleeps and wakes) at several quantum values using `make qemu CPUS=1`. Measure context-switch count, total completion time, and how long the sleeper waits to run after waking. Repeat each at least 3 times.
8. **Analysis**: why a short quantum improves responsiveness but costs more context switches, why a long quantum does the opposite, tick granularity, and limitations (fixed hardware timer period, whole ticks only).
9. **Report, README, packaging, demo rehearsal.**

## 4. Work division

Everyone gets a piece of implementation, testing, analysis and documentation, so the contribution table is balanced and everyone can answer viva questions.

|  | **Member A** | **Member B** | **Member C** |
| --- | --- | --- | --- |
| **Implementation** | `setquantum` system call (syscall number, `sysproc.c`, `usys.pl`, `user.h`), bounds checking, `user/setquantum.c` command | Per-process tick counter in `struct proc`, timer handling in `usertrap` and `kerneltrap`, context-switch counter | Workload programs (CPU-bound and sleeping), timing and measurement helpers, run scripts |
| **Testing** | Invalid input (0, negative, above max), boundary values (min, max), return values | Default behaviour unchanged, quantum applied in both trap paths, counter resets | Same-workload comparison at several quantum values, 3 runs each |
| **Analysis** | Syscall path and argument validation, why bounds are needed | Timer interrupt, pre-emption, `yield` and `sched`, tick granularity | Responsiveness vs overhead results, plot, limitations |
| **Documentation** | README (build/run, commit ID), report sections: Problem, OS concept, syscall design | Report sections: scheduler design, changed files/functions | Report assembly, results table and plot, contribution table, AI-use declaration, references, final ZIP and PDF |
| **Demo/viva prep** | Leads the syscall demo | Leads the pre-emption demo | Leads the experiment demo |

**Rules for the team**

- Each member reviews another's code once (A reviews B, B reviews C, C reviews A) and can explain it.
- Use one shared GitHub repo with one branch per member, merging into `main` only when it builds.
- Log your real contributions in the table below as you go, since the report needs it and the viva checks it.

## 5. Timeline (demo is Wed 30 Dec, so aim to finish by Sun 27 Dec)

| Dates | Goal | Owner |
| --- | --- | --- |
| Sun 20 to Mon 21 Dec | Everyone builds in WSL, read the code listed in the approach, agree the design decisions, create branches | All |
| Mon 21 to Tue 22 Dec | Syscall plumbing, tick counter and trap changes, workload programs | A, B, C |
| Wed 23 Dec | Integrate on `main`, basic tests pass | All (B leads) |
| Thu 24 to Fri 25 Dec | Experiments at several quantum values, 3 runs each, results table and plot | C, with A and B |
| Sat 26 Dec | Analysis, report draft, README, contribution table, AI declaration | C leads |
| Sun 27 Dec | Clean build from scratch, `make clean`, package ZIP/PDF, full demo rehearsal, mock viva questions to each other | All |

## 6. Do this right now

- [x] Confirm Module 11 is our module.
- [ ] Confirm the instructor-approved xv6 commit (currently `fa2ddcb`).
- [ ] Everyone can build and run `ls` in xv6 from a clone in the WSL home folder.
- [ ] Create branches: `memberA-syscall`, `memberB-preempt`, `memberC-tests`.
- [ ] Everyone reads `kernel/trap.c`, `kernel/proc.c` (`yield`, `sched`, `scheduler`) and `kernel/start.c` (`timerinit`), and traces how `uptime` goes from `user/usys.pl` to `kernel/syscall.c` to `kernel/sysproc.c`.
- [ ] Agree the design decisions together: default, minimum, maximum, return value, where the counter lives.
- [ ] Start a shared notes file for the AI-use declaration and attribution.

## 7. Contribution log

| Date | Member | What I did (implementation, testing, analysis, docs) | Files / sections |
| --- | --- | --- | --- |
|  |  |  |  |
|  |  |  |  |
|  |  |  |  |