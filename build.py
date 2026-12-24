import argparse, base64, io, json, re, struct, zipfile
from pathlib import Path
from PIL import Image

def unpack(fmt,b,p): return struct.unpack_from('<'+fmt,b,p)
def archives(z,tag):
    out={}
    for n in z.namelist():
        if tag not in n or not n.endswith(('bio1.dat','bio2.dat')): continue
        b=z.read(n); p=8
        for _ in range(unpack('I',b,4)[0]):
            _,_,size,l=unpack('HIII',b,p); p+=14
            name=b[p:p+l].decode('ascii'); p+=l
            off,=unpack('I',b,p); p+=4
            if off+8+size>len(b): raise ValueError('Archive entry out of bounds: '+name)
            out[name]=b[off:off+size+8]
    if not out: raise ValueError('No archives for '+tag)
    return out

def model(a):
    o=52+a[19]; nv,=unpack('I',a,o); st=14+3*a[o-4]
    if st not in (14,17) or not 0<nv<65536: raise ValueError('vertex layout')
    f=o+4+nv*st; nf,=unpack('H',a,f)
    if not nf or f+2+nf*6>len(a): raise ValueError('faces')
    faces=unpack('H'*(nf*3),a,f+2)
    if max(faces)>=nv: raise ValueError('indices')
    v=[[*unpack('iii',a,o+4+i*st),*a[o+4+(i+1)*st-2:o+4+(i+1)*st]] for i in range(nv)]
    m=dict(v=v,f=faces,tex=a[20:20+a[19]].decode('ascii','replace'),stride=st)
    tail=f+2+nf*6
    for hit in re.finditer(rb'Bip_',a[tail:]):
        p=tail+hit.start()-5; bones=[]
        while p+9<=len(a):
            idx,parent,l=unpack('HHB',a,p); p+=5
            if idx!=len(bones) or not 1<=l<=80 or p+l+4>len(a): break
            name=a[p:p+l].decode('ascii','replace'); p+=l; lo,hi=unpack('HH',a,p); p+=4
            if not (lo==hi==65535 or lo<=hi<nv): break
            bones.append([idx,parent,name,lo,hi])
        if bones: m['bones']=bones; break
    return m

def animation(a):
    if a[9:12]!=b'a3d': raise ValueError('type')
    p=16+a[15]; fps,frames,nb=unpack('BHH',a,p); p+=5; tracks={}
    if not frames or nb>1000: raise ValueError('header')
    for _ in range(nb):
        idx,=unpack('H',a,p); p+=2; ts=[]
        for fmt in ('hhh','iii','hhh'):
            k,=unpack('I',a,p); p+=4; keys=[]; st=struct.calcsize('<'+fmt)
            if k>frames+1: raise ValueError('key count')
            if k:
                keys.append((0,*unpack(fmt,a,p))); p+=st
                for _ in range(k-1): keys.append(unpack('H'+fmt,a,p)); p+=st+2
            if any(x[0]>frames for x in keys): raise ValueError('key time')
            ts.append(keys)
        tracks[idx]=ts
    if len(a)-p not in (0,4,8): raise ValueError('trailing data')
    return dict(fps=fps,frames=frames,tracks=tracks)

def build(source,output):
    data={}
    with zipfile.ZipFile(source) as z:
        for tier,tag in [('BMP','u350'),('OpenGL ES','vx10000')]:
            assets=archives(z,tag); models={}; textures={}; animations={}; catalog={}; skipped=[]
            for n,a in assets.items():
                try:
                    if n.endswith(('.bmp','.png')):
                        im=Image.open(io.BytesIO(a[8:])); buf=io.BytesIO(); im.save(buf,format='PNG'); textures[n.rsplit('.',1)[0]]='data:image/png;base64,'+base64.b64encode(buf.getvalue()).decode()
                    elif n.endswith('.m3d'): models[n]=model(a)
                    elif n.endswith(('.a3d','.ani')):
                        catalog[n]=base64.b64encode(a[8:]).decode()
                        if n.endswith('.a3d'): animations[n]=animation(a)
                except (ValueError,IndexError,struct.error,OSError): skipped.append(n)
            for n,m in models.items():
                raw=assets[n]; matches=[t for t in textures if any((t+ext).encode() in raw for ext in ('.bmp','.png','\x00'))]
                candidates=[m['tex'],n[:-4],n[:-4].replace('_alert',''),m['tex'].rstrip('0123456789')]
                m['tex']=matches[0] if matches else next((t for t in candidates if t in textures),'')
                if matches: m['materials']=matches
            data[tier]=dict(models=models,textures=textures,animations=animations,catalog=catalog)
            print(tier,{k:len(v) for k,v in data[tier].items()},'skipped',len(skipped))
    template=Path(__file__).with_name('viewer.html').read_text()
    payload=json.dumps(data,separators=(',',':')).replace('<','\\u003c')
    Path(output).write_text(template.replace('/* ASSET_DATA */ {}',payload,1))

if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('archive'); p.add_argument('-o','--output',default='viewer.local.html'); a=p.parse_args(); build(a.archive,a.output)
