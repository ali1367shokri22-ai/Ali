"""Direct content-stream editing for the AutoCAD-style line-based streams of this PDF."""
import re, pymupdf as fitz
K=0.06; H=1684.0
N=rb'-?(?:\d+\.?\d*|\.\d+)'
RE_ML=re.compile(rb'^\s*('+N+rb')\s+('+N+rb')\s+([ml])\s*$')
RE_C=re.compile(rb'^\s*((?:'+N+rb'\s+){6})c\s*$')
RE_CP=re.compile(rb'^\s*((?:'+N+rb'\s+){6})c\s+(S|s|f|F|B|b)\s*$')
RE_TM=re.compile(rb'^\s*'+rb'\s+'.join([rb'('+N+rb')']*6)+rb'\s+Tm\s*$')
PAINT={b'S',b's',b'f',b'F',b'f*',b'B',b'B*',b'b',b'b*'}
def edit_paths(doc,page,pred):
    """pred(dict(op,pts,RG,rg,w)) -> True drops the path.  pts in page pt (y down), w in pt."""
    n=0
    for xref in page.get_contents():
        lines=doc.xref_stream(xref).split(b'\n'); out=[]; path=[]; pts=[]
        st={'RG':(0,0,0),'rg':(0,0,0),'w':1.0}; stack=[]
        for ln in lines:
            s=ln.strip()
            m=RE_ML.match(ln)
            if m:
                path.append(ln); pts.append((float(m.group(1))*K,H-float(m.group(2))*K)); continue
            m=RE_C.match(ln)
            if m:
                v=[float(t) for t in m.group(1).split()]; path.append(ln)
                pts+=[(v[i]*K,H-v[i+1]*K) for i in (0,2,4)]; continue
            m=RE_CP.match(ln)
            if m and path:            # 'x1 y1 x2 y2 x3 y3 c S' on one line (curve + paint)
                v=[float(t) for t in m.group(1).split()]
                pts+=[(v[i]*K,H-v[i+1]*K) for i in (0,2,4)]
                if pred(dict(op=m.group(2).decode(),pts=list(pts),RG=st['RG'],rg=st['rg'],w=st['w']*K)):
                    path=[]; pts=[]; n+=1; continue
                out.extend(path); out.append(ln); path=[]; pts=[]; continue
            if path and s in (b'h',b''):
                path.append(ln); continue
            if path and s in PAINT:
                if pts and pred(dict(op=s.decode(),pts=list(pts),RG=st['RG'],rg=st['rg'],w=st['w']*K)):
                    path=[]; pts=[]; n+=1; continue
                out.extend(path); path=[]; pts=[]; out.append(ln); continue
            out.extend(path); path=[]; pts=[]
            if s==b'q': stack.append(dict(st))
            elif s==b'Q':
                if stack: st=stack.pop()
            else:
                t=s.split()
                try:
                    if len(t)==4 and t[3]==b'RG': st['RG']=tuple(float(v) for v in t[:3])
                    elif len(t)==4 and t[3]==b'rg': st['rg']=tuple(float(v) for v in t[:3])
                    elif len(t)==2 and t[1]==b'w': st['w']=float(t[0])
                    elif len(t)==2 and t[1]==b'G': st['RG']=(float(t[0]),)*3
                    elif len(t)==2 and t[1]==b'g': st['rg']=(float(t[0]),)*3
                except ValueError: pass
            out.append(ln)
        out.extend(path)
        doc.update_stream(xref,b'\n'.join(out))
    return n
def strip_text(doc,page,pred):
    """remove Tj of text objects whose origin (x,y in page pt, y down) satisfies pred"""
    n=0
    for xref in page.get_contents():
        lines=doc.xref_stream(xref).split(b'\n'); out=[]; inbt=False; kill=False
        for ln in lines:
            s=ln.strip()
            if s==b'BT': inbt=True; kill=False
            elif s==b'ET': inbt=False; kill=False
            elif inbt:
                m=RE_TM.match(ln)
                if m: kill=pred(float(m.group(5))*K,H-float(m.group(6))*K)
                elif kill and (s.endswith(b'Tj') or s.endswith(b'TJ')):
                    n+=1; continue
            out.append(ln)
        doc.update_stream(xref,b'\n'.join(out))
    return n
def inpoly(x,y,poly):
    c=False; n=len(poly)
    for i in range(n):
        x1,y1=poly[i]; x2,y2=poly[(i+1)%n]
        if (y1>y)!=(y2>y) and x<(x2-x1)*(y-y1)/(y2-y1)+x1: c=not c
    return c
