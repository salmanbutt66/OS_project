#include "kernel/types.h"
#include "kernel/param.h"
#include "user/user.h"
#include "qticks.h"

int
main(int argc, char **argv)
{
  int n = argc == 2 ? parse_ticks(argv[1]) : -1;
  if (n < 0)
    goto usage;
  int r = setquantum(n);
  printf("setquantum(%d) returned %d\n", n, r);
  if (r == 0)
    exit(0);
usage:
  fprintf(2, "usage: setquantum <ticks> (%d-%d)\n", MINQUANTUM, MAXQUANTUM);
  exit(1);
}
