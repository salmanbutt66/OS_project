# LMS recording script · Gp-A15 · Module 11 — Configurable Time Quantum

National University of Sciences & Technology (NUST) · SEECS
CS-333 Operating Systems (2+1) · Fall 2026 · BSCS-14A · Engr Taufique-ur-Rehman

Hina Maryam (502680) · Ayesha Saddiqua (515152) · Muhammad Salman Butt (501307)

Aim for about three minutes. Use a large terminal font. Keep report page 3 open in a second window. Start in the extracted archive root. Enter the guest commands one at a time.

## 0:00–0:30 · Introduce and boot

Say “We are Gp-A15. We changed xv6 so a process can run for a configurable number of timer interrupts before pre-emption. The hardware timer period stays fixed.”

In the Linux terminal run

```sh
cd xv6-riscv
make clean
make -j4 kernel/kernel fs.img
make qemu CPUS=1
```

Show `xv6 kernel is booting`, `init: starting sh` and the guest prompt `$`.

## 0:30–1:10 · Default, boundaries and rejection

```text
qtest
setquantum 5
setquantum 101
setquantum 1
```

Point to `PASS boot/default`, `PASS all 100 values`, `PASS preserve 7` and `qtest PASS`. The usage lines during qtest come from intentional invalid cases. The next commands should print

```text
setquantum(5) returned 0
setquantum(101) returned -1
usage: setquantum <ticks> (1-100)
setquantum(1) returned 0
```

Say “The default is one tick. Five succeeds. The kernel rejects 101 without changing the current setting. The preserve-7 test verifies that property by reading the setting back. We restore one before testing scheduling.”

## 1:10–1:45 · Timer behaviour

```text
schedtest
```

Expect positive counts on the `timer yields user=… kernel=…` line, then `slice and live change PASS` and `schedtest PASS`.

Say “User and kernel timer traps share one check. At three ticks the process retains its first two ticks and yields on the third. Lowering the limit takes effect at the next eligible interrupt. Each dispatch starts a fresh slice.”

## 1:45–2:25 · Compare identical jobs

```text
qbench 1
qbench 5
qbench 100
```

Show one ROW per command. These are recorded examples from results/single.log. Live values will vary.

```text
ROW 1 25 38 5 10043851 25 0
ROW 5 30 14 5 25459678 3 0
ROW 100 28 11 5 23172919 0 0
```

Read the fields as quantum, elapsed ticks, dispatches, wakes, total wake delay in timer units, user yields and kernel yields. Divide the fifth number by five million for mean delay in nominal tick periods.

Say “Each run has three CPU jobs and one sleeper waking five times. One dispatch means one scheduler selection. We measure wake delay from becoming runnable until selection.”

## 2:25–3:00 · Show the recorded results

Press Ctrl-A, release, then press X to exit QEMU. Back in Linux run

```sh
cd ..
python3 verify.py
```

Show the three PASS lines for tests, measurements and PDF. Switch to page 3 of CS333_Gp-A15_M11.pdf.

Say “Across 18 single-core runs, moving from one to five ticks reduced average dispatches from 34 to 14. Average wake delay rose from 2.01 to 3.84 tick periods. Completion averaged 22 and 23.33 ticks respectively. We measured scheduling activity and responsiveness. These counts alone cannot establish switch cost or throughput gains. Our report identifies the AI assistance used.”

Before uploading, play back the recording and check that the group ID, terminal output and charts are legible and narration is audible.
