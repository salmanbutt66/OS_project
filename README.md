# Module 11 — Configurable Time Quantum

**CS-333 Operating Systems (2+1) · Gp-A15 · BSCS-14A · Fall 2026**

National University of Sciences & Technology (NUST) · SEECS
Instructor — Engr Taufique-ur-Rehman

## Objective and design

This project adds a configurable system-wide time quantum to xv6-riscv and measures how slice length affects scheduling activity, completion time and responsiveness.

- `int setquantum(int ticks)` (syscall 23) accepts **1–100 ticks** and returns `0` on success. An invalid value returns `-1` and leaves the setting unchanged. The boot default of **1** preserves xv6's original timer preemption policy.
- In `kernel/proc.c`, atomic loads and stores share the quantum across CPUs. The scheduler resets each process's tick count on dispatch. Both user and kernel timer paths in `kernel/trap.c` call `timertick`, which yields when the count reaches or exceeds the current quantum. A change takes effect at the next timer check without resetting the count.
- `schedstat` (syscall 24) exposes the quantum, global dispatch count and per-process statistics for testing. A dispatch counts one scheduler selection of a runnable process.

Paths above are relative to `xv6-riscv/`. Implementation commit `edf1f0c539cffa4082e247604fba600d0cd69fee` builds on [MIT xv6-riscv at fa2ddcb](https://github.com/mit-pdos/xv6-riscv/commit/fa2ddcb7ca87a77af579380a6eafd5aff163b44f). See the [xv6 license](xv6-riscv/LICENSE).

## Build and run

Recorded environment — Ubuntu 24.04.3, riscv64-unknown-elf-gcc 13.2.0 and QEMU 8.2.2. Install the dependencies and build from the project root on a Linux filesystem. The clean target removes the guest disk image.

```sh
sudo apt install build-essential gcc-riscv64-unknown-elf binutils-riscv64-unknown-elf qemu-system-misc bc perl python3
cd xv6-riscv
make clean
make -j4 kernel/kernel fs.img
make qemu CPUS=1
```

At the xv6 shell, run the tests at the boot default, then try the command and benchmark.

```text
qtest
schedtest
setquantum 5
setquantum 101
setquantum 1
qbench 5
```

The command takes one decimal integer. Expect `setquantum(5) returned 0` followed by `setquantum(101) returned -1`, leaving the quantum at 5 until reset. The command exits with status 0 on success and 1 on error.

Press **Ctrl-A**, then **X** to quit QEMU. For multicore testing, boot with `make qemu CPUS=3` and run `qtest`, `schedtest` and `usertests -q` in order. Run only one QEMU instance per disk image.

## Recorded test results

From the project root, run `python3 verify.py` to check the source test list, validation logs, benchmark transcript, CSV statistics and SVG graph. This requires no PDF or running QEMU instance. The optional `python3 verify.py --pdf CS333_Gp-A15_M11.pdf` also checks the original Cairo report layout. A separately edited report may use a different layout.

| Check | Coverage | Result |
| --- | --- | --- |
| `qtest` | Boot default, all 100 valid values, invalid inputs, preservation and command status | Passed on 1 and 3 CPUs |
| `schedtest` | Both timer paths, slice expiry and reset, live changes and concurrent updates | Passed on 1 and 3 CPUs |
| `usertests -q` | xv6 quick regression suite | 69/69 passed on 3 CPUs |
| `python3 migration.py` | Separate temporary build with CPU tracking | Passed on 3 CPUs |

See the [single-CPU validation](results/validation1.log), [multicore validation](results/validation3.log), [regression log](results/multi.log) and [migration log](results/migration.log).

## Experiment and findings

On one CPU, `qbench` runs three fixed CPU-bound jobs and one sleeper that pauses for one tick five times. Each of three rounds tests 1, 5, 10, 20, 50 and 100 ticks in that order, for 18 runs. Each row below gives the mean of three runs.

| Quantum (ticks) | Completion (uptime ticks) | Dispatches | Wake-to-dispatch delay (nominal ticks) |
| ---: | ---: | ---: | ---: |
| 1 | 22.00 | 34.00 | 2.01 |
| 5 | 23.33 | 14.00 | 3.84 |
| 10 | 26.00 | 11.67 | 4.28 |
| 20 | 29.67 | 11.00 | 5.10 |
| 50 | 26.33 | 11.00 | 4.36 |
| 100 | 27.00 | 11.00 | 4.50 |

Increasing the quantum from 1 to 5 reduced mean dispatches from 34 to 14 while nearly doubling the sleeper's mean delay. Dispatches levelled off at 11 from 20 ticks onward. Completion time and wake delay varied across the larger settings.

[Benchmark log](results/bench.log) · [Raw data](results/raw.csv) · [Means and sample standard deviations](results/summary.csv) · [Graphs](results/plots.svg)

## Reproduce the results

After building and exiting QEMU, run these commands from the project root. The driver boots xv6 for each invocation. A temporary directory keeps new measurements and plots separate from the recorded evidence.

```sh
out=$(mktemp -d) && mkdir "$out/results"
python3 run.py 1 ls qtest schedtest > "$out/results/validation1.log"
python3 run.py 3 qtest schedtest > "$out/results/validation3.log"
python3 run.py 3 qtest schedtest 'usertests -q' > "$out/results/multi.log"
python3 run.py bench > "$out/results/bench.log"
analysis="$PWD/analyse.py"
(cd "$out" && python3 "$analysis")
echo "$out/results"
```

Each `ROW` records quantum, elapsed ticks, dispatches, wakes, cumulative wake delay in timer units, user timer yields and kernel timer yields. Divide cumulative delay by the wake count and 1,000,000 to obtain mean delay in nominal ticks.

## Limitations

The timer period is fixed and slices use whole ticks. Dispatch counts measure scheduling activity but cannot quantify CPU time spent scheduling. Three repetitions of one workload under QEMU limit generalization. The slow regression suite was not run.

## Group members and work division

| Member | Registration No. | Assigned responsibilities |
| --- | --- | --- |
| Muhammad Salman Butt | 501307 | System call integration, quantum configuration, input validation, user-space command and interface testing |
| Hina Maryam | 502680 | Scheduler modifications, timer-based preemption, per-process tick accounting, multicore synchronization and project integration |
| Ayesha Saddiqua | 515152 | Experimental workload, benchmarking, performance analysis, graphs and documentation |

The table describes the assigned division of work. Confirmed individual contributions are documented in the final project report.

## AI assistance

OpenAI Codex was used to assist with system call and scheduler implementation, test development, debugging, benchmark automation, experimental analysis, documentation and packaging. The reported measurements are based on recorded QEMU executions of the project implementation.
