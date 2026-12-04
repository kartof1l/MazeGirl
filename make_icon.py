import os, struct, zlib
BASE=os.path.dirname(os.path.abspath(__file__))
def render(n):
    px=bytearray(n*n*4); R=n*.2
    for y in range(n):
        for x in range(n):
            u=(x+.5)/n; v=(y+.5)/n
            cx=min(max(u*n,R),n-R); cy=min(max(v*n,R),n-R)
            if (u*n-cx)**2+(v*n-cy)**2>R*R: continue
            r,g,b=11,38,42
            if .16<u<.84 and .16<v<.84:
                edge=(u<.24 or u>.76 or v<.24 or v>.76)
                if edge: r,g,b=47,125,79
                else: r,g,b=244,220,174
                if .40<u<.60 and .58<v<.80: r,g,b=255,79,163
                if .42<u<.58 and .30<v<.44: r,g,b=255,217,74
            i=(y*n+x)*4; px[i]=r; px[i+1]=g; px[i+2]=b; px[i+3]=255
    return px
def png(n,px):
    raw=bytearray()
    for y in range(n): raw.append(0); raw+=px[y*n*4:(y+1)*n*4]
    def ch(t,d): return struct.pack(">I",len(d))+t+d+struct.pack(">I",zlib.crc32(t+d)&0xffffffff)
    return (b"\x89PNG\r\n\x1a\n"+ch(b"IHDR",struct.pack(">IIBBBBB",n,n,8,6,0,0,0))
            +ch(b"IDAT",zlib.compress(bytes(raw),9))+ch(b"IEND",b""))
sizes=[16,24,32,48,64,128,256]; imgs=[(s,png(s,render(s))) for s in sizes]
out=struct.pack("<HHH",0,1,len(imgs)); off=6+16*len(imgs); body=b""
for s,d in imgs:
    out+=struct.pack("<BBBBHHII",0 if s>=256 else s,0 if s>=256 else s,0,0,1,32,len(d),off); body+=d; off+=len(d)
open(os.path.join(BASE,"icon.ico"),"wb").write(out+body)
print("[OK] icon.ico")