import sys,json,urllib.request,os
N=20000
D=[(-1,-1),(-1,1),(1,-1),(1,1)]
S=[]
for r in range(8):
 for f in range(8):
  if (f+r)&1:
   S.append((f,r))
I={}
for i,(f,r) in enumerate(S):
 I[i]=[]
 for df,dr in D:
  nf,nr=f+df,r+dr
  if 0<=nf<8 and 0<=nr<8 and (nf+nr)&1:
   I[i].append(S.index((nf,nr)))
R='abcdefgh'
def n2s(i):return R[S[i][0]]+str(S[i][1]+1)
def s2n(s):return S.index((R.index(s[0]),int(s[1])-1))
def mv2s(m):return''.join(n2s(i) for i in m)
START=list("bbbbbbbbbbbb........wwwwwwwwwwww")
P=[0,0,2,4,7,11,16,0]
V={'b':100,'B':175,'w':-100,'W':-175}
def gen(b,s):
 c=[]
 for i,p in enumerate(b):
  if p=='.'or(p.islower()!=(s=='b')):continue
  k=p.isupper()
  for j in I[i]:
   if b[j]!='.':continue
   if k or (s=='b'and S[j][1]>S[i][1])or(s=='w'and S[j][1]<S[i][1]):c.append([i,j])
 if c:return c
 q=[]
 for i,p in enumerate(b):
  if p=='.'or(p.islower()!=(s=='b')):continue
  k=p.isupper()
  for j in I[i]:
   if b[j]!='.':continue
   if k or (s=='b'and S[j][1]>S[i][1])or(s=='w'and S[j][1]<S[i][1]):q.append([i,j])
 return q
def cap(b,s):
 r=[]
 def d(p,bb,pt):
  f=0
  for j in I[p]:
   if bb[j]=='.':continue
   if bb[j].islower()==(s=='b'):continue
   for k in I[j]:
    if k==p or bb[k]!='.':continue
    if not (pt.isupper()or(s=='b'and S[k][1]>S[j][1])or(s=='w'and S[k][1]<S[j][1])):continue
    nb=bb[:]
    v=nb[j];nb[j]='.';nb[k]=nb[p];nb[p]='.'
    if (s=='b'and S[k][1]==7)or(s=='w'and S[k][1]==0):nb[k]=nb[k].upper();r.append(pt+[k]);continue
    f=1;d(k,nb,pt+[k])
  if not f:r.append(pt)
 for i,p in enumerate(b):
  if p=='.'or(p.islower()!=(s=='b')):continue
  d(i,b[:],[i])
 return r
def allmv(b,s):
 c=cap(b,s)
 if c:return c
 return gen(b,s)
def ev(b):
 v=0
 for i,p in enumerate(b):
  if p=='.':continue
  r=S[i][1]
  if p=='b':v+=100+P[r]
  elif p=='B':v+=175+(3-abs(S[i][0]-3.5))
  elif p=='w':v-=100+P[7-r]
  else:v-=175+(3-abs(S[i][0]-3.5))
 return v
TT={}
nodes=0
def ab(b,s,d,a,b_,ct):
 global nodes
 nodes+=1
 if nodes>ct:return 0
 k=(''.join(b),s)
 if k in TT and TT[k][0]>=d:return TT[k][1]* (1 if s=='b'else -1)
 mv=allmv(b,s)
 if not mv:return -10000*(1 if s=='b'else -1)
 if d==0:
  if any(len(m)>2 for m in mv):
   vs=-10000
   for m in mv:
    if len(m)==2:continue
    nb=b[:]
    for x,y in zip(m,m[1:]):
     nb[y]=nb[x];nb[x]='.'
     if x!=m[0]:nb[(x+y)//2]='.'
    if (s=='b'and S[m[-1]][1]==7)or(s=='w'and S[m[-1]][1]==0):nb[m[-1]]=nb[m[-1]].upper()
    vs=max(vs,-ab(nb,'w'if s=='b'else'b',0,a,b_,ct))
   return vs
  return ev(b)*(1 if s=='b'else -1)
 vs=-10000
 bm=None
 for m in mv:
  nb=b[:]
  for x,y in zip(m,m[1:]):
   nb[y]=nb[x];nb[x]='.'
   if x!=m[0]:nb[(x+y)//2]='.'
  if (s=='b'and S[m[-1]][1]==7)or(s=='w'and S[m[-1]][1]==0):nb[m[-1]]=nb[m[-1]].upper()
  v=-ab(nb,'w'if s=='b'else'b',d-1,-b_,-a,ct)
  if v>vs:vs=v;bm=m
  if vs>a:a=vs
  if a>=b_:break
 TT[k]=(d,vs*(1 if s=='b'else -1),bm)
 return vs
def think(b,s):
 global nodes
 if len(allmv(b,s))==1:return allmv(b,s)[0]
 for d in range(1,64):
  nodes=0
  a=-10000;b_=10000
  mv=allmv(b,s)
  bm=mv[0]
  for m in mv:
   nb=b[:]
   for x,y in zip(m,m[1:]):
    nb[y]=nb[x];nb[x]='.'
    if x!=m[0]:nb[(x+y)//2]='.'
   if (s=='b'and S[m[-1]][1]==7)or(s=='w'and S[m[-1]][1]==0):nb[m[-1]]=nb[m[-1]].upper()
   v=-ab(nb,'w'if s=='b'else'b',d-1,-b_,-a,N)
   if v>a:a=v;bm=m
   if nodes>=N:break
  if nodes>=N:break
 return bm
url=os.getenv('MAKEFUN_ENV_URL')
def req(p,d={}):
 r=urllib.request.Request(url+p,json.dumps(d).encode(),{'Content-Type':'application/json'})
 return json.loads(urllib.request.urlopen(r).read())
while 1:
 g=req('/game')
 if g.get('status')=='done':break
 b=list(g['position'][:32]);s=g['position'][33]
 m=think(b,s)
 req('/move',{'game':g['game'],'move':mv2s(m)})