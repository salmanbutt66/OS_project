#include "kernel/types.h"
#include "kernel/schedstat.h"
#include "user/user.h"

static void
require(int ok, char *test)
{
  if (!ok) {
    setquantum(1);
    printf("FAIL %s\n", test);
    exit(1);
  }
}

static struct schedstat
sample(void)
{
  struct schedstat s;
  require(schedstat(&s) == 0, "snapshot");
  return s;
}

static uint64
yields(struct schedstat s)
{
  return s.user_yields + s.kernel_yields;
}

static void
race(void)
{
  int n = 0, status, ok = 1;
  for (; n < 6; n++) {
    int pid = fork();
    if (pid < 0)
      break;
    if (!pid) {
      for (int i = 0; i < 3000; i++) {
        if (setquantum((i+n)%2 ? 1 : 100) || setquantum(101) != -1)
          exit(1);
        int q = sample().quantum;
        if (q != 1 && q != 100)
          exit(1);
      }
      exit(0);
    }
  }
  for (int i = 0; i < n; i++)
    if (wait(&status) < 0 || status)
      ok = 0;
  require(n == 6 && ok, "concurrent access");
}

int
main(void)
{
  require(sample().quantum == 1, "start at default");
  require(schedstat((void *)-1) == -1, "bad pointer");
  struct schedstat a = sample(), b;
  int start = uptime();
  do {
    for (volatile int i = 0; i < 1000000; i++)
      ;
    b = sample();
  } while (b.user_yields == a.user_yields && uptime() - start < 30);
  require(b.user_yields > a.user_yields && b.used == 0, "user timer");
  a = b;
  start = uptime();
  do {
    for (int i = 0; i < 1000; i++)
      getpid();
    b = sample();
  } while (b.kernel_yields == a.kernel_yields && uptime() - start < 50);
  require(b.kernel_yields > a.kernel_yields && b.used == 0, "kernel timer");
  printf("timer yields user=%lu kernel=%lu\n", b.user_yields, b.kernel_yields);

  require(setquantum(3) == 0, "raise");
  a = sample();
  start = uptime();
  do {
    b = sample();
  } while (b.used < 2 && uptime() - start < 20);
  require(b.used == 2 && yields(a) == yields(b), "retain first two ticks");
  while (yields(b) == yields(a) && uptime() - start < 20)
    b = sample();
  require(yields(b) == yields(a)+1 && b.used == 0 &&
          b.dispatches > a.dispatches, "third tick dispatch");
  require(setquantum(100) == 0, "long quantum");
  start = uptime();
  while (b.used < 2 && uptime() - start < 20)
    b = sample();
  require(b.used >= 2, "long slice");
  require(setquantum(1) == 0, "lower");
  a = sample();
  require(a.used >= 2, "change preserves ticks");
  while (yields(b) == yields(a) && uptime() - start < 20)
    b = sample();
  require(yields(b) > yields(a) && !b.used, "lowered slice");
  printf("slice and live change PASS\n");

  require(setquantum(100) == 0, "long quantum");
  for (int i = 0; i < 70; i++) {
    int pid = fork(), status;
    if (!pid) {
      struct schedstat s = sample();
      exit(s.wakes || s.wake_time || yields(s) || s.used > 1);
    }
    require(pid > 0 && wait(&status) == pid && !status, "fork/reuse");
  }
  a = sample();
  require(pause(2) == 0, "pause");
  b = sample();
  require(b.wakes > a.wakes && b.wake_time > a.wake_time && b.used < 2,
          "sleep/wakeup");
  race();
  require(setquantum(1) == 0, "restore");
  printf("schedtest PASS\n");
  exit(0);
}
