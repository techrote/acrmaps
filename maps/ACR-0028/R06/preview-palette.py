"""Unlit approximate palette diagnostic of exact authored rectangles; NOT engine render."""
from pathlib import Path
import json,zlib,struct,sys
D=Path(__file__).parent
P=Path(sys.argv[1]); W=2048
old=json.loads((P/'sheet-catenary-basilica-r05.json').read_bytes())
new=json.loads((D/'sheet-catenary-basilica-r06.json').read_bytes())
play=zlib.decompress((D/'sheet-catenary-basilica-r06.play').read_bytes())
x0,y0,x1,y1=455,774,690,891
cw,ch=x1-x0,y1-y0
# Approximate representative swatch only: native finish rendering/lighting omitted.
swatch={40+(17<<16):(38,44,48),58+(1<<16):(25,31,34),62+(5<<16):(85,94,97),62+(6<<16):(56,67,71),62+(7<<16):(156,164,150),62+(45<<16):(68,77,80),69+(48<<16):(135,84,43),119+(42<<16):(191,141,65),1:(108,119,122)}
def col(id):
 return swatch.get(id,(65,80,82) if id else (15,22,25))
def raster(row):
 a=[[col(0) for _ in range(cw)] for _ in range(ch)]
 for layer in ('background','scripted','effects'):
  for x,y,w,h,m in row['planes'][layer]:
   for yy in range(max(y,y0),min(y+h,y1)):
    for xx in range(max(x,x0),min(x+w,x1)):a[yy-y0][xx-x0]=col(m)
 for yy in range(y0,y1):
  for xx in range(x0,x1):
   i=(yy*W+xx)*3;m=play[i]+(play[i+1]<<8)+(play[i+2]<<16)
   if m:a[yy-y0][xx-x0]=col(m)
 return a
a,b=raster(old),raster(new)
scale=3
lines=[]
for y in range(ch):
 line=b''.join(bytes(v)*scale for v in (a[y]+[(7,10,12)]*4+b[y]))
 lines.extend([b'\0'+line]*scale)
def chunk(t,data):return struct.pack('>I',len(data))+t+data+struct.pack('>I',zlib.crc32(t+data))
w=(2*cw+4)*scale; h=ch*scale
png=b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(b''.join(lines),9))+chunk(b'IEND',b'')
(D/'palette-diagnostic.png').write_bytes(png)
