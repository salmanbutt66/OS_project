#include "kernel/types.h"
#include "kernel/schedstat.h"
#include "user/user.h"

static int failures = 0;

void
check(char *name, int got, int expected)
{
  if (got == expected)
    printf("PASS %s\n", name);
  else {
    printf("FAIL %s: got %d, expected %d\n", name, got, expected);
    failures++;
  }
}

int
current(void)
{
  struct schedstat s;
  return schedstat(&s) == 0 ? s.quantum : -1;
}

static void
command(char *arg, char *extra, int expected_status, int expected_q)
{
  char *args[] = {"setquantum", arg, extra, 0};
  int pid = fork(), status = -1;
  if (pid == 0) {
    exec(args[0], args);
    exit(2);
  }
  if (pid > 0 && wait(&status) != pid)
    status = -1;
  check("command status", status, expected_status);
  check("command state", current(), expected_q);
}

int
main(void)
{
  int bad[] = {0, -1, 101, 2147483647, -2147483647 - 1};
  check("boot/default", current(), 1);
  int valid = 0;
  for (int i = 1; i <= 100; i++) {
    if (setquantum(i) == 0 && current() == i)
      valid++;
  }
  check("all 100 values", valid, 100);
  check("set min", setquantum(1), 0);
  check("read min", current(), 1);
  check("set max", setquantum(100), 0);
  check("read max", current(), 100);
  check("normal", setquantum(7), 0);
  for (int i = 0; i < sizeof bad / sizeof bad[0]; i++) {
    check("reject invalid", setquantum(bad[i]), -1);
    check("preserve 7", current(), 7);
  }
  command(0, 0, 1, 7);
  command("1", "2", 1, 7);
  command("", 0, 1, 7);
  command("1x", 0, 1, 7);
  command("-1", 0, 1, 7);
  command("0", 0, 1, 7);
  command("101", 0, 1, 7);
  command("2147483648", 0, 1, 7);
  command("4294967297", 0, 1, 7);
  command("005", 0, 0, 5);
  check("restore", setquantum(1), 0);
  check("read default", current(), 1);
  printf("qtest %s\n", failures ? "FAIL" : "PASS");
  exit(failures != 0);
}
