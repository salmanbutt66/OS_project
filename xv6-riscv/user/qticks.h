// Accept decimal digits only. Leave range validation to the kernel.
static int
parse_ticks(char *s)
{
  int n = 0;
  if (!*s)
    return -1;
  for (; *s; s++) {
    int d = *s - '0';
    if (d < 0 || d > 9 || n > (2147483647 - d) / 10)
      return -1;
    n = n * 10 + d;
  }
  return n;
}
