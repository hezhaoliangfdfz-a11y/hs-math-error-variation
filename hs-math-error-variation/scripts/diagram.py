"""Small dependency-free geometry renderer. Mathematical coordinates, y up."""
import math,struct,zlib,html
from pathlib import Path
# Stroke font on a 4 by 6 grid for point labels, digits and angles.
glyph=dict(zip("ABCDEFGHIJKLMNOPQRSTUVWXYZ",[
"064026 0535","06003041423003 033345363606","403001053646","06002041452606","40000646 0333","400006 0333","4030010516464323","0006 4046 0343","0040 2026 0646","004045361605","0006 400346","000646","0600234046","06004640","103041453616050110","06003041423303","103041453616050110 2346","06003041423303 2346","4000010243453606","0040 2026","000516364540","002640","0005234540","0046 4006","002340 2326","00400646"]))
glyph.update(dict(zip("0123456789°-+",["103041453616050110","012026 0646","01103041420646","0030414233233344453606","4046 300444","4000033344453606","30100105163645433303","004016","103041423313020110 1304051636454433","064641301001122343","0010110100","0343","0343 2125"])))
glyph.update({'A':'062046 1434','B':'06003041423303 033344453606','D':'06002041452606','M':'0600234046','W':'0006234640','x':'0246 4206','y':'022442 2426','z':'02420646','r':'0602 043242','h':'0006 03334446','l':'10202636','a':'0343460643','b':'0006433303','t':'202636 0242','′':'3022'})
def render(spec,folder,key):
 w=int(spec.get("w",360));h=int(spec.get("h",180));s=5
 if not(50<=w<=800 and 40<=h<=600):raise ValueError('图幅超出范围')
 W=w*s;H=h*s;buf=bytearray(b'\xff')*(W*H);labels=[]
 svg=['<svg xmlns="http://www.w3.org/2000/svg" width="%s" height="%s" viewBox="0 0 %s %s">'%(w,h,w,h)]
 def dot(x,y,r):
  X=round(x*s);Y=round((h-y)*s);R=max(1,round(r*s))
  if X-R<0 or Y-R<0 or X+R>=W or Y+R>=H:raise ValueError('图形越界 '+key)
  for j in range(-R,R+1):
   a=int(math.sqrt(R*R-j*j));i=(Y+j)*W+X-a;buf[i:i+2*a+1]=bytes(2*a+1)
 def path(pts,dash=False,t=1.15):
  svg.append('<polyline fill="none" stroke="black" stroke-width="%s" %s points="%s"/>'%(t,'stroke-dasharray="5 3"' if dash else ''," ".join("%.3f,%.3f"%(x,h-y) for x,y in pts)))
  offset=0
  for (x,y),(u,v) in zip(pts,pts[1:]):
   l=math.hypot(u-x,v-y);n=max(1,math.ceil(l*s))
   if l>2000:raise ValueError('线段过长')
   for j in range(n+1):
    a=j/n
    if not dash or (offset+l*a)%8<5:dot(x+a*(u-x),y+a*(v-y),t/2)
   offset+=l
 for command in spec['draw']:
  k,*args=command
  if k=='text':labels.append(args);continue
  if k=='dot':
   x,y=args;dot(x,y,2);svg.append('<circle cx="%s" cy="%s" r="2"/>'%(x,h-y));continue
  if k in ['arc','hidden']:
   x,y,a,b,start,end=args
   if min(a,b)<=0 or abs(end-start)>360:raise ValueError('弧参数错误')
   n=max(2,math.ceil(abs(end-start)))
   pts=[(x+a*math.cos(t),y+b*math.sin(t)) for t in [math.radians(start+(end-start)*i/n) for i in range(n+1)]]
  elif k in ['line','dash','arrow']:
   if len(args)<4 or len(args)%2:raise ValueError('缺坐标')
   pts=list(zip(args[::2],args[1::2]))
   if k=='arrow':
    (x,y),(u,v)=pts[-2:];ang=math.atan2(v-y,u-x)
    def tip(a):return (u-7*math.cos(a),v-7*math.sin(a))
    path([tip(ang-.42),(u,v),tip(ang+.42)])
  else:raise ValueError('不支持图元 '+k)
  path(pts,k in ['hidden','dash'])
 for x,y,name in labels:
  name=str(name);left=x-(len(name)*12-4)/2
  x0,x1=round((left-1)*s),round((2*x-left+1)*s)
  y0,y1=round((h-y-7)*s),round((h-y+7)*s)
  if min(x0,y0,W-x1,H-y1)<=0 or any(0 in buf[i*W+x0:i*W+x1] for i in range(y0,y1)):
   raise ValueError('标签越界或相碰 '+key+' '+name)
  for j,c in enumerate(name):
   if c not in glyph:raise ValueError('请换用支持的点名 '+c)
   for part in glyph[c].split():
    path([(left+12*j+2*int(a),y+6-2*int(b)) for a,b in zip(part[::2],part[1::2])],t=1.25)
 def chunk(k,d):return struct.pack('>I',len(d))+k+d+struct.pack('>I',zlib.crc32(k+d))
 data=b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',W,H,8,0,0,0,0))+chunk(b'IDAT',zlib.compress(b''.join(b'\0'+buf[i:i+W] for i in range(0,len(buf),W))))+chunk(b'IEND',b'')
 (folder/(key+'.svg')).write_text('\n'.join(svg+['</svg>']),encoding='utf8')
 (folder/(key+'.png')).write_bytes(data)
 return data,w*spec.get("scale",1),h*spec.get("scale",1)


def oblique(x,y,z,ox=0,oy=0,scale=1):
 """斜二测投影. 深度方向与横轴成45度，长度减半."""
 u=y/(2*math.sqrt(2))
 return [ox+scale*(x+u),oy+scale*(z+u)]

def meet(A,B,C,D):
 a,b=B[0]-A[0],B[1]-A[1]
 c,d=D[0]-C[0],D[1]-C[1]
 if abs(a*d-b*c)<1e-10:raise ValueError('直线无唯一交点')
 t=((C[0]-A[0])*d-(C[1]-A[1])*c)/(a*d-b*c)
 return [A[0]+a*t,A[1]+b*t]

def foot(P,A,B):
 a,b=B[0]-A[0],B[1]-A[1]
 if a*a+b*b<1e-16:raise ValueError('直线退化')
 t=((P[0]-A[0])*a+(P[1]-A[1])*b)/(a*a+b*b)
 return [A[0]+a*t,A[1]+b*t]
