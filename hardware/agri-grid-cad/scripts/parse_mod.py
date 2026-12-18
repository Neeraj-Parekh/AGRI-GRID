import re,sys
for f in sys.argv[1:]:
    s=open(f,errors='ignore').read()
    print("=====",f)
    pts={}
    for m in re.finditer(r'\(fp_(line|rect)\s+\(start ([-\d.]+) ([-\d.]+)\)\s+\(end ([-\d.]+) ([-\d.]+)\).*?\(layer "?([\w.]+)"?\)',s,re.S):
        L=m.group(6); x=[float(m.group(2)),float(m.group(4))]; y=[float(m.group(3)),float(m.group(5))]
        a=pts.setdefault(L,[1e9,-1e9,1e9,-1e9]); a[0]=min(a[0],*x);a[1]=max(a[1],*x);a[2]=min(a[2],*y);a[3]=max(a[3],*y)
    for L,a in pts.items(): print(f"  {L}: x {a[0]}..{a[1]} ({a[1]-a[0]:.2f})  y {a[2]}..{a[3]} ({a[3]-a[2]:.2f})")
    pads=re.findall(r'\(pad\s+"?(\S*?)"?\s+(\w+)\s+(\w+)\s+\(at ([-\d.]+) ([-\d.]+).*?\(size ([-\d.]+) ([-\d.]+)\)(?:.*?\(drill ([-\d.]+))?',s,re.S)
    xs=[float(p[3]) for p in pads]; ys=[float(p[4]) for p in pads]
    print("  pads",len(pads),"x",min(xs),max(xs),"y",min(ys),max(ys))
    for p in pads:
        if p[1] in('np_thru_hole',) or (p[0]=='' ): print("  hole",p)
    print("  first pads",pads[:3])
    print("  model",re.findall(r'\(model\s+(\S+)',s))
