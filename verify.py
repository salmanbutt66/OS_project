"""Independent checks of the recorded evidence. Run with python3 verify.py."""
import argparse
import csv
import math
import re
import zlib
from pathlib import Path
from xml.etree import ElementTree

if not __debug__:
    raise SystemExit("Enable assertions for verification")

def check_tests():
    source = Path('xv6-riscv/user/usertests.c').read_text()
    table = source.split('} quicktests[] = {')[1].split('};')[0]
    tests = re.findall(r'\{\w+,\s*"([^"]+)"', table)
    log = Path('results/multi.log').read_text()
    assert len(tests) == 69
    assert re.findall(r'^test (\w+):', log, re.M) == tests
    parts = re.split(r'^test \w+:', log.split('ALL TESTS PASSED')[0], flags=re.M)
    assert len(parts) == 70 and all(p.rstrip().endswith('OK') for p in parts[1:])
    assert 'ALL TESTS PASSED' in log and 'usertests -q' in log
    for name in ('validation1','validation3','multi'):
        s = Path(f'results/{name}.log').read_text()
        assert 'FAIL' not in s and 'panic:' not in s
        assert 'qtest PASS' in s and 'schedtest PASS' in s
        assert re.search(r'timer yields user=[1-9]\d* kernel=[1-9]\d*', s)
        assert ('hart 2 starting' in s) == (name != 'validation1')
    print('PASS 69 ordered quick tests, one- and three-CPU validation')

def check_data():
    log = Path('results/bench.log').read_text()
    assert 'hart 1 starting' not in log and 'FAIL' not in log
    records = re.findall(r'^\$ qbench (\d+)\nROW ([0-9 ]+)$', log, re.M)
    raw = list(csv.reader(Path('results/raw.csv').read_text().splitlines()))[1:]
    summary = list(csv.DictReader(Path('results/summary.csv').read_text().splitlines()))
    assert len(records) == len(raw) == 18 and len(summary) == 6
    qs = [1,5,10,20,50,100]
    stats = {}
    for i, (r,(arg,line)) in enumerate(zip(raw, records)):
        assert r[1:8] == line.split() and r[1] == arg
        run,q,t,d,w,delay,u,k = map(int,r[:8])
        assert run == i//6+1 and q == qs[i%6] and w == 5 and delay > 0
        assert float(r[8]) == d/t and float(r[9]) == delay/(w*1000000)
        stats.setdefault(q, []).append([t,d,u,k,d/t,delay/(w*1000000)])
    values = []
    for q,row in zip(qs,summary):
        assert int(row['q']) == q
        v = []
        for col in zip(*stats[q]):
            avg = sum(col)/3
            v.extend([avg,math.sqrt(sum((x-avg)**2 for x in col)/2)])
        assert len(row) == 13
        assert all(abs(x-float(y)) < 0.00000051 for x,y in zip(v,list(row.values())[1:]))
        values.append(v)
    svg = ElementTree.parse('results/plots.svg')
    texts = [e.text for e in svg.iter('{http://www.w3.org/2000/svg}text')]
    bars = list(svg.iter('{http://www.w3.org/2000/svg}rect'))[1:]
    paths = list(svg.iter('{http://www.w3.org/2000/svg}path'))
    assert len(bars) == 24 and len(paths) == 28
    for panel,j in enumerate((2,8,0,10)):
        scale = 145/max(v[j]+v[j+1] for v in values)
        for i,(q,v) in enumerate(zip(qs,values)):
            pos = 2+panel*13+i*2
            assert texts[pos:pos+2] == [f'{v[j]:.2f}',str(q)]
            assert math.isclose(float(bars[panel*6+i].get('height')),scale*v[j])
            error = float(paths[panel*7+i+1].get('d').split('v')[1].split('m')[0])
            assert math.isclose(error,2*scale*v[j+1])
    print('PASS 18 transcript rows, raw ratios, 72 summary cells and 24 SVG bars')
    return values

def check_pdf(values, path):
    # Inspect text and rectangle operators in the Cairo-generated PDF.
    streams = []
    for chunk in re.findall(rb'stream\n(.*?)\nendstream',path.read_bytes(),re.S):
        try:
            streams.append(zlib.decompress(chunk).decode('latin1'))
        except zlib.error:
            continue
    pages = [s for s in streams if 'CS-333     /     Gp-A15' in s]
    assert len(pages) == 4
    for item in ('Hina Maryam', '502680', 'Ayesha Saddiqua', '515152',
                 'Muhammad Salman Butt', '501307', 'National University of Sciences & Technology',
                 'SEECS', 'Fall 2026', 'Engr Taufique-ur-Rehman', 'BSCS-14A',
                 'CS-333 Operating Systems', '2+1'):
        assert item in pages[0], item
    chart = pages[2]
    cells = re.findall(r'\((\d+\.\d\d) \\261 (\d+\.\d\d)\)',chart)
    assert cells == [(f'{v[j]:.2f}',f'{v[j+1]:.2f}') for v in values for j in (0,2,8,10)]
    widths = re.findall(r'([\d.]+) 10 re f',chart)
    assert len(widths) == 12, widths
    for panel,j in enumerate((2,10)):
        for i,v in enumerate(values):
            expected = 145*v[j]/max(a[j] for a in values)
            assert abs(float(widths[panel*6+i])-expected)<0.01
    print('PASS four PDF pages, 24 table pairs and 12 bar widths')

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pdf', nargs='?', type=Path, metavar='FILE',
                        const=Path('CS333_Gp-A15_M11.pdf'),
                        help='also check the original Cairo report layout')
    args = parser.parse_args()
    if args.pdf and not args.pdf.is_file():
        parser.error(f'PDF file not found: {args.pdf}')
    check_tests()
    values = check_data()
    if args.pdf:
        check_pdf(values, args.pdf)
