"""Nonmusical spectator applause. Independent random arrivals, short outdoor reflections."""
import math,random,sys
from pathlib import Path
from generate_race_audio import write_wave,RATE
r=random.Random(317)
n=RATE*6
samples=[0.0]*n
claps=[]
for person in range(23):
    period=r.uniform(.246,.48)
    start=r.uniform(0,period)
    strength=.024+r.random()**3*.16
    while start<6:
        if r.random()>.08:claps.append((round(start*RATE),strength*r.uniform(.66,1.23)))
        start+=period*r.uniform(.76,1.21)
for start,gain in claps:
    # A hand clap has two close pressure peaks followed by a noisy decay.
    decay=r.uniform(.004,.010)
    second=r.randrange(37,120)
    prev=low=0
    x1=x2=0
    damp=r.uniform(.87,.942)
    band=2*damp*math.cos(math.tau*r.uniform(810,1490)/RATE)
    for k in range(int(decay*RATE*5)):
        noise=r.uniform(-1,1)
        low+=.49*(noise-low)
        prev+=.12*(low-prev)
        res=band*x1-damp*damp*x2+.105*noise
        x2,x1=x1,res
        val=.88*(low-prev)+.41*res
        t=k/RATE
        env=math.exp(-t/decay)+(.68*math.exp(-(k-second)/(RATE*.004)) if k>=second else 0)
        samples[(start+k)%n]+=gain*val*env
for lag,gain in [(.033,.17),(.079,.11),(.123,.08),(.211,.04)]:
    delay=round(lag*RATE)
    samples=[v+gain*samples[i-delay] for i,v in enumerate(samples)]
peak=max(map(abs,samples))
samples=[.85*math.tanh(v*1.45/peak) for v in samples]
rms=math.sqrt(sum(v*v for v in samples)/n)
assert .04<rms<.38 and max(map(abs,samples))<.9
write_wave(Path(sys.argv[1]),1,samples)
print('PASS mono',RATE,'samples',len(samples),'peak',max(map(abs,samples)),'RMS',rms)
