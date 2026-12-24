"""When things happen in the emotes' clips: where a sole comes down, where a hand stops dead, where the hands meet.
Reads the clips in src/shared/Anim/Clips as the game plays them (R6, no Studio needed), under a second for all of them.

    python scripts/emote_moments.py                  every emote
    python scripts/emote_moments.py wave cheer       these clips

Use it when an emote is made again: Shared/EmoteCues (its sounds) and Controllers/EmoteFx (its effects) have times of
their own. Numbers after a hand's time are how fast it was going. See docs/agent-memory/emote-sounds.md."""

import re,io,glob,math,sys
def clips():
    out={}
    for f in glob.glob('src/shared/Anim/Clips/Part*.luau'):
        cur=None
        for line in io.open(f,encoding='utf8'):
            m=re.match(r'^\t(\w+) = \{',line)
            if m: cur=out.setdefault(m[1],{'j':{}});continue
            if cur is None: continue
            m=re.match(r'^\t\tlength = ([\d.]+)',line)
            if m: cur['len']=float(m[1])
            if 'loop = true' in line: cur['loop']=True
            m=re.match(r'^\t+(\w+) = \{ t = \{([^}]*)\}(?:, q = \{([^}]*)\})?(?:, p = \{([^}]*)\})?',line)
            if m:
                n=lambda s:[float(x) for x in s.split(',')] if s else None
                (cur.__setitem__('off',(n(m[2]),n(m[4]))) if m[1]=='offset' else cur['j'].__setitem__(m[1],(n(m[2]),n(m[3]),n(m[4]))))
    return out
def lerp(t,ts,v,k):
    if not v: return [0]*k
    if t<=ts[0]: return v[:k]
    for i in range(1,len(ts)):
        if t<=ts[i]:
            u=(t-ts[i-1])/max(1e-6,ts[i]-ts[i-1]);a=v[(i-1)*k:i*k];b=v[i*k:(i+1)*k]
            if k==4 and sum(x*y for x,y in zip(a,b))<0:b=[-x for x in b]
            r=[x+(y-x)*u for x,y in zip(a,b)]
            if k==4:
                n=math.sqrt(sum(x*x for x in r))or 1;r=[x/n for x in r]
            return r
    return v[-k:]
def rot(q,v):
    x,y,z,w=q;a,b,c=v
    tx=2*(y*c-z*b);ty=2*(z*a-x*c);tz=2*(x*b-y*a)
    return [a+w*tx+y*tz-z*ty,b+w*ty+z*tx-x*tz,c+w*tz+x*ty-y*tx]
PIV={'lHip':((-1,-1,0),(.5,-2,0)),'rHip':((1,-1,0),(-.5,-2,0)),'lShoulder':((-1,.5,0),(-.5,-1.5,0)),'rShoulder':((1,.5,0),(.5,-1.5,0))}
def pos(c,t):
    r=c['j'].get('root');q=lerp(t,r[0],r[1],4) if r else [0,0,0,1]
    o=lerp(t,c['off'][0],c['off'][1],3) if 'off' in c else [0,0,0]
    if r and r[2]: o=[a+b for a,b in zip(o,lerp(t,r[0],r[2],3))]
    out={}
    for j,(p,e) in PIV.items():
        d=c['j'].get(j);jq=lerp(t,d[0],d[1],4) if d else [0,0,0,1];s=lerp(t,d[0],d[2],3) if d and d[2] else [0,0,0]
        v=rot(jq,e);out[j]=[a+b for a,b in zip(rot(q,[p[i]+s[i]+v[i] for i in range(3)]),o)]
    return out
C=clips()
def report(name):
    c=C[name];n=int(c['len']*60);F=[pos(c,i/60) for i in range(n+1)];loop=c.get('loop')
    s=f"{name} {c['len']}{' loop' if loop else ''}"
    for k,j in(('L','lHip'),('R','rHip')):
        up=False;ev=[];base=min(f[j][1] for f in F);rng=list(range(n+1))
        up=loop and F[0][j][1]-base>.16
        for i in rng:
            h=F[i][j][1]-base
            if h>.16: up=True
            elif up and h<.07: ev.append(round(i/60,2));up=False
        if ev: s+=f" | foot{k} {ev}"
    for k,j in(('L','lShoulder'),('R','rShoulder')):
        sp=[60*math.dist(F[i][j],F[i-1][j]) for i in range(1,n+1)];ev=[]
        for i in range(3,n-8):
            if sp[i]>9 and sp[i]==max(sp[max(0,i-9):i+10]):
                e=next((m for m in range(i,min(n,i+16)) if sp[m]<sp[i]*.35),i+8);ev.append((round((e+1)/60,2),round(sp[i])))
        if ev: s+=f" | hand{k} {ev[:9]}"
    d=[math.dist(f['lShoulder'],f['rShoulder']) for f in F]
    ev=[(round(i/60,2),round(d[i],1)) for i in range(2,n-1) if d[i]<1.25 and d[i]==min(d[max(0,i-9):i+10])]
    if ev: s+=f" | hands meet {ev[:8]}"
    print(s)
names=sys.argv[1:] or re.findall(r'^\t(\w+) = ""',io.open('src/shared/EmoteMedia.luau',encoding='utf8').read().split('FACES')[0],re.M)
for x in names:
    if x in C: report(x)
    else: print(x,'(no clip)')
