#include "kernel/types.h"
#include "kernel/stat.h"
#include "user/user.h"

int
main(int argc, char *argv[])
{
  int n, r;

  if (argc != 2) {
    // TODO: print a usage message like "usage: setquantum <ticks>"
    exit(1);
  }

  n = atoi(argv[1]);
  r = setquantum(n);
  printf("setquantum(%d) returned %d\n", n, r);
  // TODO: print the value you passed in and the value you got back
  exit(0);
}