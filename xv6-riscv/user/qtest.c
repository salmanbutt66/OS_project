#include "kernel/types.h"
#include "kernel/stat.h"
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
main(void)
{
  // quantum starts at the default, 1
  check("set min (1)", setquantum(1), 1);
  check("set max (100)", setquantum(100), 1);

  // TODO: the remaining tests from the table below

  setquantum(1);   // put the system back to the default
  if (failures)
    printf("%d test(s) failed\n", failures);
  else
    printf("all tests passed\n");
  exit(failures ? 1 : 0);
}