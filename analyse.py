"""Validate the benchmark transcript and derive CSV data and SVG small multiples."""
import csv
import re
from pathlib import Path
from statistics import mean, stdev

root = Path("results")
quanta = [1, 5, 10, 20, 50, 100]
fields = ['q','elapsed_ticks','dispatches','wakes','delay_time_units','user_yields',
          'kernel_yields','dispatches_per_tick','mean_delay_ticks']
metrics = fields[1:3] + fields[5:]
labels = ['Completion (ticks)', 'Dispatches', 'User timer yields',
          'Kernel timer yields', 'Dispatches / tick', 'Wake delay (tick periods)']

def analyse():
    log = (root/'bench.log').read_text()
    rows = []
    for line in re.findall(r'^ROW (.*)$', log, re.M):
        data = list(map(int, line.split()))
        q, ticks, count, wakes, delay, user, kernel = data
        if wakes != 5 or ticks <= 0 or count <= 0:
            raise ValueError(line)
        rows.append(data + [count/ticks, delay/(wakes*1000000)])
    if [r[0] for r in rows] != quanta*3 or log.count('qtest PASS') != 2:
        raise ValueError('incomplete experiment')
    with (root/'raw.csv').open('w') as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(['run']+fields)
        for i, row in enumerate(rows):
            w.writerow([1+i//len(quanta)]+row)
    summary = {}
    with (root/'summary.csv').open('w') as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(['q']+[m+k for m in metrics for k in ('_mean','_sd')])
        for q in quanta:
            values = []
            for m in metrics:
                v = [r[fields.index(m)] for r in rows if r[0] == q]
                values.extend([mean(v),stdev(v)])
            summary[q] = values
            w.writerow([q]+[round(x,6) for x in values])
    return summary

def plot(summary):
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="960" height="560" font-family="sans-serif" fill="#152f46">',
           '<rect width="100%" height="100%" fill="white"/>',
           '<text x="30" y="30" font-size="19">Single CPU   /   Mean of three runs ± sample SD   /   Quantum in ticks</text>']
    for panel, m in enumerate([1,4,0,5]):
        x, y = 30+470*(panel%2), 255+255*(panel//2)
        svg.append(f'<text x="{x}" y="{y-180}" font-weight="bold">{labels[m]}</text>')
        svg.append(f'<path d="M{x} {y}h420" stroke="#91a4b5"/>')
        scale = 145/max(v[m*2]+v[m*2+1] for v in summary.values())
        for i, (q,v) in enumerate(summary.items()):
            a, sd = v[m*2:m*2+2]
            h, e, cx = scale*a, scale*sd, x+35+70*i
            svg.extend([f'<rect x="{cx-20}" y="{y-h}" width="40" height="{h}" fill="#16827d"/>',
                        f'<path d="M{cx-7} {y-h-e}h14m-7 0v{2*e}m-7 0h14" stroke="#132839"/>',
                        f'<text x="{cx}" y="{y-h-e-6}" text-anchor="middle">{a:.2f}</text>',
                        f'<text x="{cx}" y="{y+21}" text-anchor="middle">{q}</text>'])
    (root/'plots.svg').write_text('\n'.join(svg+['</svg>']))

if __name__ == '__main__':
    plot(analyse())
