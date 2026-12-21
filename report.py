"""Render the four-page course report using the system Cairo PDF library."""
from ctypes import CDLL, c_char_p, c_double, c_int, c_void_p
from analyse import analyse, labels, plot
from verify import check_tests, check_data

check_tests()
data = analyse()
plot(data)
check_data()
lib = CDLL('libcairo.so.2')
P, D, S, I = c_void_p, c_double, c_char_p, c_int

def bind(name, result, *types):
    f = getattr(lib, 'cairo_' + name)
    f.argtypes, f.restype = types, result
    return f

surface = bind('pdf_surface_create', P, S,D,D)(b'CS333_Gp-A15_M11.pdf',595,842)
# Cairo PDF metadata keys for title, author and subject.
metadata = bind('pdf_surface_set_metadata', None, P, I, S)
metadata(surface, 0, 'Gp-A15 · Module 11 — Configurable Time Quantum'.encode())
metadata(surface, 1, b'Hina Maryam, Ayesha Saddiqua, Muhammad Salman Butt')
metadata(surface, 2, b'NUST SEECS / CS-333 Operating Systems (2+1) / Fall 2026 / BSCS-14A')
ctx = bind('create', P, P)(surface)
color = bind('set_source_rgb', None,P,D,D,D)
font = bind('select_font_face', None,P,S,I,I)
size = bind('set_font_size', None,P,D)
move = bind('move_to', None,P,D,D)
show = bind('show_text', None,P,S)
measure = bind('text_extents', None,P,S,P)
rect = bind('rectangle', None,P,D,D,D,D)
fill = bind('fill', None,P)
page = bind('show_page', None,P)
ink, teal = (.08,.18,.27), (.02,.42,.4)

def width(s):
    box = (D*6)()
    measure(ctx,s.encode(),box)
    return box[4]

def text(x,y,s,pt=11,bold=0,c=ink):
    color(ctx,*c)
    font(ctx,b'DejaVu Sans',0,bold)
    size(ctx,pt)
    assert x + width(s) < 565, s
    move(ctx,x,y)
    show(ctx,s.encode())

def start(n,title):
    global y
    text(43,43,'CS-333     /     Gp-A15     /     BSCS-14A     /     MODULE 11',10,1,teal)
    text(43,92,title,24,1)
    text(43,810,'OPERATING SYSTEMS     •     xv6 RISC-V     /     Configurable time quantum',9,1,teal)
    text(510,810,f'{n} / 4',10,1)
    y = 120

def heading(s):
    global y
    y += 15
    text(43,y,s,14,1,teal)
    y += 24

def paragraph(s):
    global y
    text(43,y,'')
    line = ''
    for w in s.split():
        if width(line+' '+w)>505:
            text(43,y,line)
            y += 16
            line = ''
        line = (line+' '+w).strip()
    text(43,y,line)
    y += 25
    assert y < 797, s

def table(rows,columns):
    global y
    for i,row in enumerate(rows):
        for j,v in enumerate(row):
            text(columns[j],y,str(v),10,int(i==0),teal if i==0 else ink)
            if j+1<len(columns):
                assert width(str(v)) < columns[j+1]-columns[j]-2, v
        y += 19
    y += 6

start(1,'Configurable time quantum')
text(43,121,'National University of Sciences & Technology (NUST)   /   SEECS',12,1,teal)
text(43,142,'CS-333 Operating Systems (2+1)   /   Fall 2026   /   Engr Taufique-ur-Rehman',11)
text(43,167,'Hina Maryam (502680)    •    Ayesha Saddiqua (515152)',11,1)
text(43,185,'Muhammad Salman Butt (501307)',11,1)
y = 203
heading('Problem and operating system concept')
paragraph('The original xv6 scheduler gives a running process up to one timer interrupt before it yields. A short slice lets newly runnable tasks compete sooner. Each handoff also spends CPU time in the scheduler. We made this trade-off measurable by changing the slice at runtime while keeping the hardware timer interval fixed.')
paragraph('A quantum is an allowance of timer events, not guaranteed CPU time. A process may block or exit early. A dispatch just before a timer can consume its first tick almost immediately. The global uptime clock advances on hart zero, while each hart receives its own timer interrupts.')
heading('System call contract')
paragraph('setquantum(int n) accepts 1 through 100 whole ticks. It returns 0 after an atomic store and -1 without a store on failure. The system starts at 1. The bounds prevent a zero slice and cap the wait a continuously running task can impose before timer pre-emption. This cap does not guarantee a maximum response time.')
paragraph('The work division left the success value open. Tests verify both the return value and the observed system setting.')
heading('From shell to kernel')
paragraph('user/setquantum.c and user/qticks.h accept unsigned decimal digits, checking overflow before multiplication. Syntax errors and rejected calls exit 1. Success exits 0. user/user.h and user/usys.pl expose the call. The stub puts number 23 in a7 and executes ecall. kernel/syscall.h and syscall.c identify the handler.')
paragraph('In kernel/sysproc.c, sys_setquantum reads a0 with argint. kernel/proc.c validates against MINQUANTUM and MAXQUANTUM from param.h. Call 24, schedstat, copies the global settings and caller statistics to user space using the layout in kernel/schedstat.h. Invalid output addresses return -1.')
page(ctx)

start(2,'Scheduling and verification')
heading('One decision per timer event')
paragraph('In kernel/trap.c, usertrap and kerneltrap pass timer events to timertick in proc.c. An idle hart has no process to charge. With interrupts off, the running hart increments used once, reads the quantum once and yields at used >= quantum. No timer interval, uptime update, killed check or trap restoration code changed.')
paragraph('yield marks the process RUNNABLE with its lock held. sched switches to the scheduler. On every dispatch scheduler clears used under that lock, including after sleep or migration. allocproc clears all counters on slot reuse. Fork starts fresh. kernel/proc.h stores these fields and defs.h declares the helpers.')
paragraph('Quantum updates leave used intact. Lowering the limit below an existing count triggers a yield on the next timer that sees it. Relaxed atomics suffice for independent global scalars. Local interrupts stay disabled while sampling caller fields. Global readings may reflect different moments across CPUs.')
heading('Tests and observations')
paragraph('Makefile registers setquantum, qtest, schedtest and qbench. Both one- and three-CPU boots completed qtest and schedtest. See results/validation1.log and validation3.log. Tests expect a fresh default and exit with quantum 1.')
table([['Check','Expected','Observed'],
       ['Boot and all integers 1–100','Read back each value','PASS'],
       ['0, -1, 101, signed extremes','Return -1 and retain 7','PASS'],
       ['Malformed, extra, overflow','Exit 1 and retain 7','PASS'],
       ['005','Exit 0 and set 5','PASS'],
       ['Spin and getpid loop at 1','Both trap paths yield','PASS'],
       ['Slice 3, then 100 to 1','Reset on expiry, retain on set','PASS'],
       ['70 forks, sleep and 6 writers','Fresh counters and valid reads','PASS']],
      [43,240,462])
paragraph('schedtest checks actual per-path yield counters and dispatch progress. It samples running code, so an interrupt between assertions can affect a timing check. All 69 quick regression tests passed on three CPUs (usertests -q). The slow suite was not run.')
page(ctx)

start(3,'Scheduling activity and delay')
paragraph('One virtual CPU, three runs per setting. Each entry gives the mean ± sample standard deviation. Delay is the mean per wake, measured in nominal tick periods. Rate is dispatches per elapsed uptime tick.')
heading('Same work at six quantum settings')
table([['Ticks','Completion','Dispatches','Rate','Wake delay']]+
      [[q]+[f'{v[j]:.2f} ± {v[j+1]:.2f}' for j in [0,2,8,10]] for q,v in data.items()],
      [43,105,222,334,441])
heading('Mean dispatch count and mean wake delay')
for x,k in [(43,2),(305,10)]:
    text(x,y,labels[k//2],10,1)
    for i,(q,v) in enumerate(data.items()):
        yy = y+22+i*20
        text(x,yy,str(q),9)
        w = v[k]*145/max(a[k] for a in data.values())
        color(ctx,*teal)
        rect(ctx,x+28,yy-9,w,10)
        fill(ctx)
        text(x+181,yy,f'{v[k]:.2f}',9)
y += 150
heading('What changed')
paragraph(f"Mean worker timer yields per run at 1, 5 and 10 ticks were {data[1][4]+data[1][6]:.2f}, {data[5][4]+data[5][6]:.2f} and {data[10][4]+data[10][6]:.2f}. For slices of 20 ticks or more, the total over nine runs was {sum(round(3*(data[q][4]+data[q][6])) for q in (20,50,100))}. Dispatches include launches, sleep returns and parent scheduling. A longer slice offers little extra saving once workers fit in a slice.")
paragraph('Fewer dispatches did not produce faster overall completion here. When CPU work finishes before the sleeper resumes, later pauses can leave the CPU idle. Total time includes that tail. Dispatch counts indicate scheduling activity, not cycles spent switching. Variation across the longer slices cautions against ranking them by speed.')
page(ctx)

start(4,'Method, limits and credit')
heading('Reproduction and measurement boundaries')
paragraph('From a clean tree build kernel/kernel and fs.img inside xv6-riscv. At the repository root run python3 run.py bench > results/bench.log then python3 analyse.py. The driver boots make qemu CPUS=1 and repeats the six settings in ascending order three times. See README.md for the complete sequence.')
paragraph('user/qbench.c forks one sleeper first and three CPU workers. Each worker runs 200 million volatile unsigned updates. The sleeper calls pause(1) five times. The parent samples uptime then dispatches before fork and again after final wait. A timer can fall between the separate reads. One dispatch means one scheduler selection, even for the same PID. The two low-level context transfers are never counted separately.')
paragraph('wakeup and kkill timestamp SLEEPING to RUNNABLE under the process lock. The scheduler accumulates elapsed time at selection before swtch. The four children report deltas through a pipe. Only the sleeper blocks during the measured child bodies. Each worker verifies its own count, five for the sleeper and zero for each CPU job. Divide the total time CSR difference by five and by 1,000,000 units per timer period.')
heading('Limitations')
paragraph('This delay stops at dispatch, before return to user code. Whole uptime ticks coarsen elapsed time. Fixed run order, QEMU host load, process table order, startup and global activity affect the results. Three repetitions describe this workload only. Multicore runs test correctness separately.')
heading('Contribution record and AI declaration')
table([['Member','Assigned area','Evidence or attribution'],
       ['Muhammad Salman Butt','System call','7a84f8e, aabb83b · initial syscall code'],
       ['Hina Maryam','Scheduler','Personal work needs confirmation'],
       ['Ayesha Saddiqua','Evaluation','Personal work needs confirmation']],
      [43,190,281])
paragraph('OpenAI Codex completed the handler and tests, implemented scheduling and workloads, ran QEMU and prepared analysis, documentation and packaging. Individual reviews and personal contributions require team confirmation.')
heading('References')
paragraph('Gp-A15 work division, MIT xv6-riscv fa2ddcb (kernel/start.c, trap.c, proc.c and sysproc.c), project aabb83b and results/raw.csv. Instructor approval of the base is unverified.')
page(ctx)
bind('destroy',None,P)(ctx)
bind('surface_finish',None,P)(surface)
assert bind('surface_status',I,P)(surface)==0
bind('surface_destroy',None,P)(surface)
