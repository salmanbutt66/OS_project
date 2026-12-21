"""Optional three-hart diagnostic. Build a disposable copy with a hart field."""
from pathlib import Path
from tempfile import TemporaryDirectory
import shutil
import subprocess
import sys

probe = r'''
#include "kernel/types.h"
#include "kernel/schedstat.h"
#include "user/user.h"

int
main(void)
{
  struct schedstat a, b;
  int moved = 0;
  if (setquantum(100))
    exit(1);
  for (int i = 0; i < 24; i++) {
    do {
      if (schedstat(&a))
        goto fail;
    } while (a.used < 2);
    if (pause(1) || schedstat(&b))
      goto fail;
    if (b.wakes > a.wakes && a.hart != b.hart) {
      printf("pid %d hart %lu -> %lu used %d -> %d\n",
             getpid(), a.hart, b.hart, a.used, b.used);
      if (b.used >= 2 || b.wake_time <= a.wake_time)
        goto fail;
      if (++moved == 3) {
        setquantum(1);
        printf("migration PASS\n");
        exit(0);
      }
    }
  }
fail:
  setquantum(1);
  printf("migration FAIL or insufficient moves\n");
  exit(1);
}
'''

with TemporaryDirectory(dir='.') as tmp:
    path = Path(tmp)
    tree = path/'xv6-riscv'
    shutil.copytree('xv6-riscv',tree)
    shutil.copy('run.py',path)
    header = tree/'kernel/schedstat.h'
    header.write_text(header.read_text().replace('  int used;', '  int used;\n  uint64 hart;'))
    proc = tree/'kernel/proc.c'
    proc.write_text(proc.read_text().replace('.used = p->used,', '.used = p->used,\n    .hart = cpuid(),'))
    (tree/'user/migrate.c').write_text(probe)
    make = tree/'Makefile'
    make.write_text(make.read_text().replace('$U/_qtest', '$U/_migrate\\\n\t$U/_qtest'))
    for goals in (['clean'], ['-j4','kernel/kernel','fs.img']):
        subprocess.run(['make', *goals],cwd=tree,stdout=subprocess.DEVNULL,check=True)
    output = subprocess.check_output([sys.executable,'run.py','3','migrate'],cwd=path)
    sys.stdout.buffer.write(output)
    if b'migration PASS' not in output:
        raise SystemExit(1)
