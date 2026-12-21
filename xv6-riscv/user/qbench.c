#include "kernel/types.h"
#include "kernel/schedstat.h"
#include "user/user.h"
#include "qticks.h"

static void
worker(int id, int fd)
{
  struct schedstat a, b;
  if (schedstat(&a))
    exit(1);
  if (id == 0) {
    for (int i = 0; i < 5; i++)
      if (pause(1))
        exit(1);
  } else {
    volatile uint x = id;
    for (int i = 0; i < 200000000; i++)
      x = x * 1664525 + 1013904223;
  }
  if (schedstat(&b))
    exit(1);
  // Reject missed sleeps and unrelated wakes before combining records.
  if (b.wakes - a.wakes != (id == 0 ? 5 : 0) ||
      (id == 0 ? b.wake_time <= a.wake_time : b.wake_time != a.wake_time))
    exit(1);
  uint64 result[] = {b.wakes - a.wakes, b.wake_time - a.wake_time,
                     b.user_yields - a.user_yields,
                     b.kernel_yields - a.kernel_yields};
  exit(write(fd, result, sizeof result) != sizeof result);
}

int
main(int argc, char **argv)
{
  int fd[2], status, n = 0, failed = 1;
  struct schedstat a, b;
  uint64 totals[4] = {0}, row[4];
  int q = argc == 2 ? parse_ticks(argv[1]) : 0;
  if (setquantum(q) || pipe(fd))
    goto done;
  int start = uptime();
  if (schedstat(&a) || a.quantum != q)
    goto done;
  for (; n < 4; n++) {
    int pid = fork();
    if (pid < 0)
      break;
    if (pid == 0)
      worker(n, fd[1]);
  }
  close(fd[1]);
  failed = n != 4;
  // Four small records fit in the pipe even before the first read.
  for (int i = 0; i < n; i++)
    if (wait(&status) < 0 || status)
      failed = 1;
  int elapsed = uptime() - start;
  if (schedstat(&b) || b.quantum != q)
    failed = 1;
  for (int i = 0; i < n; i++) {
    if (read(fd[0], row, sizeof row) != sizeof row) {
      failed = 1;
      break;
    }
    for (int j = 0; j < 4; j++)
      totals[j] += row[j];
  }
  if (!failed && totals[0] == 5)
    printf("ROW %d %d %lu %lu %lu %lu %lu\n", q, elapsed,
           b.dispatches - a.dispatches, totals[0], totals[1], totals[2], totals[3]);
  else
    failed = 1;
done:
  if (setquantum(1) || failed) {
    fprintf(2, "qbench failed (usage: qbench <ticks>)\n");
    exit(1);
  }
  exit(0);
}
