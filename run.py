"""Run from the repository root after building kernel/kernel and fs.img."""
import os, select, signal, subprocess, sys, time

def run(cpus, commands):
    p = subprocess.Popen(['make', '-s', 'qemu', f'CPUS={cpus}'], cwd='xv6-riscv',
                         stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                         stderr=subprocess.STDOUT, start_new_session=True)
    try:
        for command in ['', *commands]:
            if command:
                p.stdin.write((command+'\n').encode())
                p.stdin.flush()
            end = time.monotonic() + (900 if command.startswith('usertests') else 90)
            buf = b''
            while not buf.endswith(b'$ '):
                if not select.select([p.stdout], [], [], max(0,end-time.monotonic()))[0]:
                    raise TimeoutError(command)
                data = os.read(p.stdout.fileno(),4096)
                if not data:
                    raise RuntimeError(command)
                sys.stdout.buffer.write(data)
                sys.stdout.flush()
                buf += data
            expected = {'qtest': b'qtest PASS', 'schedtest': b'schedtest PASS',
                        'usertests': b'ALL TESTS PASSED', 'qbench': b'ROW '}
            marker = expected.get(command.split(' ')[0], b'')
            if marker not in buf or b'FAIL' in buf or b'panic:' in buf:
                raise RuntimeError(command)
    finally:
        if p.poll() is None:
            os.killpg(p.pid,signal.SIGTERM)
            p.wait(timeout=10)

if __name__ == '__main__':
    if sys.argv[1] == 'bench':
        run(1, ['qtest'] + [f'qbench {q}' for _ in range(3)
                           for q in (1,5,10,20,50,100)] + ['qtest'])
    else:
        run(int(sys.argv[1]), sys.argv[2:])
