"""读 MP4 盒结构核对编码参数（本机没有 ffprobe）；python probe.py 文件..."""
import struct,sys,os
import cv2
def bx(b,a,e):
    while a+8<=e:
        n,t=struct.unpack('>I4s',b[a:a+8]);h=8
        if n==1:n=struct.unpack('>Q',b[a+8:a+16])[0];h=16
        if n==0:n=e-a
        yield t,a+h,a+n;a+=n
class R:
    def __init__(s,b):
        b=b.replace(b'\0\0\3',b'\0\0');s.v=''.join(f'{x:08b}' for x in b);s.p=0
    def u(s,n):
        r=int(s.v[s.p:s.p+n],2);s.p+=n;return r
    def ue(s):
        z=0
        while s.u(1)==0:z+=1
        return (1<<z)-1+(s.u(z) if z else 0)
for f in sys.argv[1:]:
    b=open(f,'rb').read();top=[t.decode() for t,_,_ in bx(b,0,len(b))];hd=[]
    def walk(a,e):
        for t,s,x in bx(b,a,e):
            if t in(b'moov',b'trak',b'mdia',b'minf',b'stbl'):walk(s,x)
            elif t==b'hdlr':hd.append(b[s+8:s+12].decode())
            elif t==b'mvhd':
                v=b[s];ts,d=struct.unpack('>II',b[s+12:s+20]) if v==0 else struct.unpack('>IQ',b[s+20:s+32]);hd.append(round(d/ts,3))
            elif t==b'stsd':
                hd.append(b[s+12:s+16].decode());i=b.find(b'avcC',s,x)+4;hd.append(('profile',b[i+1],'level',b[i+3]/10))
                q=R(b[i+8:i+8+struct.unpack('>H',b[i+6:i+8])[0]]);q.u(8);pr=q.u(8);q.u(16);q.ue();hd.append('chroma_format_idc %d bitdepth %d'%(q.ue() if pr==100 else 1,8+(q.ue() if pr==100 else 0)))
    walk(0,len(b));c=cv2.VideoCapture(f)
    print(os.path.basename(f),'%.1fMB'%(len(b)/1e6),int(c.get(3)),int(c.get(4)),c.get(5),'fps',int(c.get(7)),'fr',hd,top)
