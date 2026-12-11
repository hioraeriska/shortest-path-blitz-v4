import os,gc
gc.disable()
INF=1<<62
def solve(data):
    if len(data)>32768:
        import _json
        class C:
            object_hook=object_pairs_hook=parse_constant=None
            parse_int=int;parse_float=float;strict=1;memo={}
        a=_json.make_scanner(C())("["+data[:-1].decode().translate({32:44,10:44})+"]",0)[0]
    else:
        a=list(map(int,data.split()))
    n,m,q=a[0],a[1],a[2];E=3+3*m
    qs=a[E::2];qt=a[E+1::2]
    if not m:
        return "\n".join(["0" if s==t else "-1" for s,t in zip(qs,qt)])+"\n"
    adj=[[] for _ in range(n)]
    for u,v,w in zip(a[3:E:3],a[4:E:3],a[5:E:3]):
        l=adj[u];l.append(w);l.append(v)
    groups={}
    for i,(s,t) in enumerate(zip(qs,qt)):
        g=groups.get(s)
        if g is None:groups[s]=([i],[t])
        else:g[0].append(i);g[1].append(t)
    many=len(groups)>8
    # sampled median weight decides the search: coarse distance buckets
    # (delta-stepping) beat the heap unless weights are astronomical,
    # where a plain heap plus chain-following wins.
    sample=sorted(a[5:E:max(3,3*(m//64 or 1))])
    bits=sample[len(sample)//2].bit_length()
    delta=None
    if not many and bits<=30:
        delta=bits-8 if bits>16 else max(0,bits-1)
    chain=False
    if delta is None and not many:
        chain=True
    from _heapq import heappush,heappop
    ans=["-1"]*q;D=[INF]*n;mark=bytearray(n)
    for s,(idx,ts) in groups.items():
        want=set(ts);left=len(want)
        early=many or left*8<n
        if early:
            for t in want:mark[t]=1
        touched=[s] if many else None
        if not many:D=[INF]*n
        D[s]=0
        if delta is not None:
            S=delta;buckets={0:[s]};bh=[0]
            while bh and (not early or left):
                b=heappop(bh);bucket=buckets.pop(b,None)
                if bucket is None:continue
                i=0;done=[]
                while i<len(bucket):
                    u=bucket[i];i+=1;d=D[u]
                    if d>>S!=b:continue
                    if early and mark[u]==1:mark[u]=2;done.append(u)
                    lst=adj[u];it=iter(lst)
                    for w in it:
                        v=next(it);nd=d+w
                        if nd<D[v]:
                            D[v]=nd;nb=nd>>S
                            if nb==b:bucket.append(v)
                            else:
                                bk=buckets.get(nb)
                                if bk is None:buckets[nb]=[v];heappush(bh,nb)
                                else:bk.append(v)
                # wanted nodes in a finished bucket are final: any
                # improving path would start in this or an earlier bucket
                left-=len(done)
        else:
            h=[s]
            while h and (not early or left):
                x=heappop(h);d=x>>15;u=x&32767
                if d!=D[u]:continue
                while True:
                    if early and mark[u]:
                        left-=1;mark[u]=0
                        if not left:break
                    lst=adj[u]
                    if chain and len(lst)==2:
                        v=lst[1];nd=d+lst[0]
                        if nd<D[v]:
                            D[v]=nd;cand=(nd<<15)|v
                            if not h or cand<=h[0]:d=nd;u=v;continue
                            heappush(h,cand)
                        break
                    it=iter(lst)
                    for w in it:
                        v=next(it);nd=d+w
                        if nd<D[v]:
                            if many and D[v]==INF:touched.append(v)
                            D[v]=nd;heappush(h,(nd<<15)|v)
                    break
        if early:
            for t in want:mark[t]=0
        for i,t in zip(idx,ts):
            dv=D[t]
            if dv<INF:ans[i]=str(dv)
        if many:
            for v in touched:D[v]=INF
    return "\n".join(ans)+"\n"
def main():
    ind=os.environ.get("MAKEFUN_INPUT_DIR","/input")
    outd=os.environ.get("MAKEFUN_OUTPUT_DIR","/output")
    name=[f for f in os.listdir(ind) if f.endswith(".in")][0]
    with open(os.path.join(ind,name),"rb") as f:data=f.read()
    out=solve(data)
    try:
        with open(os.path.join(outd,name[:-3]+".out"),"w") as f:f.write(out)
    except FileNotFoundError:
        os.makedirs(outd,exist_ok=True)
        with open(os.path.join(outd,name[:-3]+".out"),"w") as f:f.write(out)
    os._exit(0)
if __name__=="__main__":
    main()
