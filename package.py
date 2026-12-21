"""Package a clean source tree and its submission materials."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

tree = Path('xv6-riscv')
files = [p for p in tree.rglob('*') if p.is_file()]
files += [Path('results')/f for f in (
    'bench.log','migration.log','multi.log','single.log','validation1.log',
    'validation3.log','raw.csv','summary.csv','plots.svg')]
if any(p.suffix in {'.o','.d','.asm','.sym','.img'} or
       p.name in {'kernel','usys.S','mkfs'} or p.name.startswith('_') for p in files):
    raise SystemExit('Run make -C xv6-riscv clean first')
files += [Path(s) for s in ('README.md','AUDIT.md','VIDEO_DEMO.md','LICENSE','run.py','analyse.py',
                            'report.py','verify.py','migration.py','package.py','CS333_Gp-A15_M11.pdf')]
if any(p.is_symlink() or not p.is_file() for p in files):
    raise SystemExit('Missing submission file or unexpected symbolic link')
import subprocess
import sys
subprocess.run([sys.executable, 'verify.py'], check=True)
with ZipFile('CS333_Gp-A15_M11.zip','w',ZIP_DEFLATED) as archive:
    for path in sorted(files):
        archive.write(path)
