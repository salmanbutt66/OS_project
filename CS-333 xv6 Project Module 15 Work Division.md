# CS-333 xv6 Project: Module 15 Work Division

**&#32;Module 15: Pingpong and Pipe Sieve** | Group: 15 | Section: BSCS-14A | Instructor: Engr Taufique-ur-Rehman


|  Member  |  Name  | CMS ID |
| -------- | ------ | ------ |
| Member A | Salman | 501307 |
| Member B | Hina   |        |
| Member C | Ayesha |        |

## 1. What the project is (short version)

We modify or extend xv6-RISC-V, test it, and analyse the OS mechanism behind it. For Module 15 this is mostly **user-space programs** that use pipes, fork, exec, wait and close:

- **pingpong**: parent and child exchange a byte over **two pipes** (one per direction). Each side prints when it receives the byte.
- **Prime sieve**: a pipeline of processes that prints the primes up to 35. Each process keeps the first number it receives as a prime and passes on the numbers not divisible by it to the next process. Unused pipe ends must be closed and all children reaped.

**Marks (20):** implementation 5, testing 3, analysis 5, report/demo 1, ethics 1, then individual viva 5 (practical 1, analytical 2, ethics/contribution 2). The viva is individual, so **every member must understand all of the code**, not just their own part.

## 2. Deliverables

1. **ZIP** of the modified xv6 tree, test programs/scripts and README (build/run steps, commit ID, build environment). Run `make clean` first. Name: `CS333_Gp-<ID>_M15.zip`
2. **PDF report** (3 to 5 pages plus appendices): problem, OS concept, design, changed files/functions, test results, analysis, limitations, references. Must include a results table, a trace or plot, and a **contribution table**. Name: `CS333_Gp-<ID>_M15.pdf`
3. **Live demo and individual viva** in the final teaching week: CS14C Mon 28 Dec (2 to 5 pm), CS14A Wed 30 Dec (10 am to 1 pm), CS14B Wed 30 Dec (2 to 5 pm).
4. **AI-use declaration and attribution** in the README and report (cite anything external; say plainly if AI helped, and make sure you can explain every line).

Section, group ID, module number, names and CMS IDs go on the report and README.

## 3. Rough approach

1. **Setup**: clone xv6-riscv, record the commit ID the instructor approves, get `make qemu` running (use WSL2 Ubuntu on Windows).
2. **pingpong**: new file `user/pingpong.c`, add to `UPROGS` in the Makefile. Two pipes, `fork()`, close the unused ends in each process, `read`/`write` one byte, print PID plus "received ping" / "received pong", parent `wait()`s.
3. **primes**: new file `user/primes.c`, add to `UPROGS`. Feed 2..35 into the first pipe, and each stage forks the next stage. Close unused descriptors early and make sure every process exits and is reaped at EOF.
4. **Tests (at least 3 reproducible)**: normal run (order and exact prime list), boundary (e.g. 2 only, or 35 and a larger limit), invalid or failure handling (pipe/fork failure, bad arguments).
5. **Analysis**: blocking reads, how EOF reaches a reader only when all write ends are closed, descriptor and process limits in xv6 (`NOFILE`, `NPROC`) and why a larger sieve eventually fails, and cleanup (zombies, leaked descriptors). Support it with a results table or trace. Repeat any quantitative experiment at least 3 times.
6. **Report, README, packaging, demo rehearsal.**

## 4. Work division

Everyone gets a piece of implementation, testing, analysis and documentation, so the contribution table is balanced and everyone can answer viva questions.

|  | **Member A** | **Member B** | **Member C** |
| --- | --- | --- | --- |
| **Implementation** | Repo and environment setup, **pingpong** | **Prime sieve** (`primes.c`) | Test scripts / helper programs, sieve stress version for larger limits |
| **Testing** | pingpong tests (order, repeated runs, failure paths) | Sieve tests (exact prime list, boundary values) | Larger-input and failure tests, collects expected vs actual output |
| **Analysis** | Pipes, blocking, fork/wait, per-direction pipes | EOF behaviour, closing unused ends, process chain and cleanup | Descriptor and process limits, results table/trace, limitations |
| **Documentation** | README (build/run, commit ID), report sections: Problem and OS concept, Design | Report sections: Changed files/functions, sieve design | Report assembly and formatting, results and analysis section, contribution table, AI-use declaration, references, final ZIP and PDF |
| **Demo/viva prep** | Leads pingpong demo | Leads sieve demo | Leads test/analysis demo |

**Rules for the team**

- Each member reviews another's code once (A reviews B, B reviews C, C reviews A) and can explain it.
- Use one shared GitHub repo with one branch per member, merging into `main` only when it builds.
- Log your real contributions in the table below as you go, since the report needs it and the viva checks it.

## 5. Timeline (demos start Mon 28 Dec, so aim to finish by Sun 27 Dec)

| Dates | Goal | Owner |
| --- | --- | --- |
| Tue 15 to Thu 17 Dec | Confirm module and section, set up toolchain, `make qemu` works for all 3, shared repo, read xv6 book chapter 1 (pipes, fork, exec) | All (A leads) |
| Fri 18 to Mon 21 Dec | pingpong and sieve working | A, B |
| Mon 21 to Wed 23 Dec | Test programs/scripts, larger-input experiment, 3 runs each | C, with A and B |
| Thu 24 to Fri 25 Dec | Analysis, results table, trace | All |
| Sat 26 Dec | Report draft, README, contribution table, AI declaration | C leads |
| Sun 27 Dec | Clean build from scratch, `make clean`, package ZIP/PDF, full demo rehearsal, mock viva questions to each other | All |

## 6. Do this right now

- [x] Confirm with the CR that your group's module is 15, and which section/demo slot you have.
- [x] Check LMS or ask the instructor for the **approved xv6 commit ID**.
- [ ] All 3 install: `sudo apt install git build-essential gdb-multiarch qemu-system-misc gcc-riscv64-linux-gnu binutils-riscv64-linux-gnu`
- [ ] Member A clones `https://github.com/mit-pdos/xv6-riscv`, checks out the approved commit, creates a private shared repo and invites B and C.
- [ ] Everyone runs `make qemu`, then exits with Ctrl-A then X
- [ ] Everyone reads the xv6 book (https://github.com/mit-pdos/xv6-riscv-book) chapter 1 and the pipe section of chapter 6, and looks at `user/sh.c` to see how pipes are used.
- [ ] Create a shared notes file for the AI-use declaration and attribution from day one.

## 7. Contribution log

| Date | Member | What I did (implementation, testing, analysis, docs) | Files / sections |
| --- | --- | --- | --- |
|  |  |  |  |
|  |  |  |  |
|  |  |  |  |
