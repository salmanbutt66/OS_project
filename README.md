# Module 11 — Configurable Time Quantum

**National University of Sciences & Technology (NUST) · SEECS**

CS-333 Operating Systems (2+1) · Fall 2026 · BSCS-14A · Gp-A15

Instructor — Engr Taufique-ur-Rehman

| Member | CMS ID | Assigned area |
| --- | --- | --- |
| Hina Maryam | 502680 | B · Scheduling |
| Ayesha Saddiqua | 515152 | C · Evaluation |
| Muhammad Salman Butt | 501307 | A · System call |

[Video recording script](VIDEO_DEMO.md) · [Report](CS333_Gp-A15_M11.pdf) · [Audit](AUDIT.md)

Submit `CS333_Gp-A15_M11.zip` and `CS333_Gp-A15_M11.pdf`. The archive contains the report and builds without a Git checkout.

## Source revision

The original import at `24d630e` matches all 82 file contents of MIT xv6-riscv `fa2ddcb7ca87a77af579380a6eafd5aff163b44f`. Two script executable modes lost in the import were restored. The submission includes uncommitted Module 11 changes on project commit `aabb83bd5c8c009b24494b44775c0017addd0460` (branch `memberB-preempt`). The team identified this xv6 base. Instructor approval has not been verified.

## Build and boot

Tested on Ubuntu 24.04.3 with riscv64-unknown-elf-gcc 13.2.0 and QEMU 8.2.2. On Ubuntu the dependencies are build-essential, gcc-riscv64-unknown-elf, binutils-riscv64-unknown-elf, qemu-system-misc, bc, perl and python3. Use a Linux filesystem. Run from the project root.

```sh
cd xv6-riscv
make clean
make -j4 kernel/kernel fs.img
make qemu CPUS=1
```

At the xv6 prompt run the demo below. Press Ctrl-A then X to quit QEMU. For three CPUs use `make qemu CPUS=3`. Run one instance per disk image. `make clean` removes the guest disk.

## Live demo · BSCS-14A · 30 December 2026, 10 am–1 pm

```text
ls
qtest
setquantum 5
setquantum 101
setquantum 1
schedtest
qbench 1
qbench 5
qbench 100
```

- A shows valid return 0 and invalid return -1. The command takes one decimal argument and exits 0 on success or 1 on error. qtest checks all valid values, failed calls, command status and preservation through call 24. Start qtest and schedtest at the boot default of 1.
- B shows nonzero timer yields for both paths, explains the third tick check and the live decrease, and repeats schedtest on three CPUs.
- C compares ROW lines. Fields in order are quantum, elapsed ticks, dispatches, wake count, cumulative wake delay in time CSR units, user timer yields and kernel timer yields. Divide delay by wakes and 1,000,000 for average delay in nominal tick periods. All three test programs restore 1 on normal completion. Run the benchmark alone on one CPU.

## Reproduce from the repository root

The driver uses the Makefile to boot a fresh kernel per invocation and terminates QEMU after the last prompt. It enforces a 90-second deadline per command and 900 seconds for usertests. These commands replace recorded outputs, so use a copy to preserve the originals.

```sh
make -C xv6-riscv clean
make -C xv6-riscv -j4 kernel/kernel fs.img
python3 run.py 1 ls qtest schedtest > results/validation1.log
python3 run.py 3 qtest schedtest > results/validation3.log
python3 run.py bench > results/bench.log
python3 analyse.py
python3 run.py 3 qtest schedtest 'usertests -q' > results/multi.log
```

Run `python3 verify.py` on the supplied files before replacing outputs. It checks the recorded quick tests, statistics, SVG and PDF. After new measurements, regenerate the report before verifying again.

For the optional migration check, run `python3 migration.py`. This builds a temporary copy with the current hart included in the snapshot. It requires three observed moves within 24 attempts. A run with too few moves is inconclusive. The submitted kernel has no hart probe.

The benchmark runs three rounds of 1, 5, 10, 20, 50 and 100. Analysis uses Python's standard library. The optional `python3 -B report.py` regenerates the PDF with libcairo2 and fonts-dejavu-core. Check the narrative and test outcomes against new data before distributing a regenerated report. Run `make -C xv6-riscv clean` then `python3 package.py` for a source ZIP.

## Results and design

[Report](CS333_Gp-A15_M11.pdf) · [Audit and viva](AUDIT.md) · [Raw measurements](results/raw.csv) · [Means and sample SD](results/summary.csv)

![Single-core completion, dispatches, rate and wake delay](results/plots.svg)

With three fixed CPU jobs and one sleeper, changing 1 to 5 reduced mean dispatches from 34 to 14. Average wake-to-dispatch delay rose from 2.01 to 3.84 nominal tick periods. Mean completion grew from 22.00 to 23.33 uptime ticks. Dispatches measure scheduling activity. We did not measure cycles spent in the scheduler.

## Contributions and AI use

| Team assignment | Recorded work |
| --- | --- |
| A · Muhammad Salman Butt | Commits 7a84f8e and aabb83b supplied syscall plumbing, initial programs, storage and bounds. |
| B · Hina Maryam | Scheduler and integration assignment. Personal contribution requires confirmation. |
| C · Ayesha Saddiqua | Experiment and report assignment. Independent contributions unverified. |

OpenAI Codex completed A's handler and programs, implemented B and C functionality, executed builds, QEMU tests and analysis, and prepared documentation and packaging. Team review and individual understanding remain human responsibilities. Sources are the supplied Gp-A15 work division (filename says Module 15), the [MIT xv6 reference](https://github.com/mit-pdos/xv6-riscv/commit/fa2ddcb7ca87a77af579380a6eafd5aff163b44f) and its included license, and local measurements. No third-party benchmark data was used.
