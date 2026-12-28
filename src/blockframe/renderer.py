"""ModernGL renderer extracted from the animated shorts pipeline."""

import moderngl as gl,numpy as np
from math import pi,cos,sin,tan,sqrt,exp
from functools import lru_cache
def V(*x):return np.array(x,dtype=float)
def unit(x):return x/np.linalg.norm(x)
def view(eye,target):
 d=unit(eye-target);r=unit(np.cross([0,1,0],d));u=np.cross(d,r)
 A=np.eye(4);A[:3,:3]=[r,u,d];A[:3,3]=-A[:3,:3]@eye
 return A
def trs(x=0,y=0,z=0,rx=0,ry=0,rz=0,s=1):
 a,b,c,d,e,f=cos(rx),sin(rx),cos(ry),sin(ry),cos(rz),sin(rz)
 return np.array([[s*c*e,s*(-c*f),s*d,x],[s*(a*f+b*d*e),s*(a*e-b*d*f),-s*b*c,y],[s*(b*f-a*d*e),s*(b*e+a*d*f),s*a*c,z],[0,0,0,1.]])
I=trs()
@lru_cache(None)
def color(col):return tuple(int(col[j:j+2],16)/255 for j in (0,2,4))
objs=[[],[],[],[]]
def obj(m,pos,size,col,r=0,rot=None,mat=0,typ=0):
 x,y,z=pos
 a,b,c=size
 if rot is not None:m=m@trs(x,y,z,*rot);x=y=z=0
 col=color(col) if type(col)==str else col
 objs[typ].append((*m[0,:3],m[0,0]*x+m[0,1]*y+m[0,2]*z+m[0,3],*m[1,:3],m[1,0]*x+m[1,1]*y+m[1,2]*z+m[1,3],*m[2,:3],m[2,0]*x+m[2,1]*y+m[2,2]*z+m[2,3],a*.5,b*.5,c*.5,min(r,min(size)*.499),*col,mat))
def ball(m,p,d,col,rot=None,mat=0):obj(m,p,d,col,0,rot,mat,1)
def cube(m,p,d,col,rot=None,mat=0):obj(m,p,d,col,0,rot,mat,2)
def mesh(typ):
 verts=[];ind=[]
 def q(k,n):
  ind.extend([k,k+1,k+n,k+1,k+n+1,k+n])
 if typ==3:
  for i in range(15):
   t=i/14
   for j in range(13):
    a=j*pi/6
    r=(.012+.988*sin((t**.55)*pi)**.76)
    n=unit(V(cos(a),t*1.65-.65,sin(a)))
    if i<14 and j<12:q(len(verts),13)
    verts.append([cos(a)*r,2*t-1,sin(a)*r+1.29*t*t,*n])
 elif typ==1:
  for i in range(13):
   for j in range(21):
    a=pi*i/12;b=pi*j/10;n=(sin(a)*cos(b),cos(a),sin(a)*sin(b))
    if j<20 and i<12:q(len(verts),21)
    verts.append([*n,*n])
 else:
  grid=[-1,-.5,-.12,.12,.5,1] if typ==0 else [-1,1]
  n=len(grid)
  for ax in range(3):
   for sign in [-1,1]:
    for i,x in enumerate(grid):
     for j,y in enumerate(grid):
      if i<n-1 and j<n-1:q(len(verts),n)
      v=np.roll([sign,x,y],ax)
      no=np.roll([sign,np.sign(x)*(abs(x)-.12)/.88,np.sign(y)*(abs(y)-.12)/.88],ax) if typ==0 else np.roll([sign,0,0],ax)
      verts.append([*np.sign(v),*unit(no)])
 return np.float32(verts),np.int32(ind)
vs="""#version 330
in vec3 v,n;in vec4 a,b,c,d,e;
uniform mat4 vp,sh;uniform int mode;
out vec3 P,N,C,L;out float M;out vec3 sc;
void main(){
 mat3 R=transpose(mat3(a.xyz,b.xyz,c.xyz));
 vec3 p=v*(d.xyz-d.w)+n*d.w;
 L=p;P=R*p+vec3(a.w,b.w,c.w);
 N=normalize(R*(mode==1||mode==3?n/d.xyz:n));C=e.rgb;M=e.w;
 sc=(sh*vec4(P,1.)).xyz*.5+.5;
 gl_Position=vp*vec4(P,1.);
}
"""
fs="""#version 330
in vec3 P,N,C,sc,L;uniform vec4 lamp; uniform float space;in float M;
uniform vec3 eye;uniform float t;
uniform sampler2DShadow sm;
out vec4 O;
float hash(vec2 p){vec3 a=fract(p.xyx*.1031);a+=dot(a,a.yzx+33.33);return fract((a.x+a.y)*a.z);}
float noise(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+1.),f.x),f.y);}
void main(){
 vec3 n=normalize(N),v=normalize(eye-P),l=normalize(vec3(-8,11,4)),h=normalize(v+l);
 float dist=length(eye-P);vec3 col=C;
 float diffuse=max(0.,dot(n,l));
 float shadow=1.;
 if(all(lessThan(abs(sc.xy-.5),vec2(.498)))&&diffuse>0.){
 shadow=0.;for(int i=-1;i<=1;i++)for(int j=-1;j<=1;j++)shadow+=texture(sm,sc+vec3(float(i)/2048.,float(j)/2048.,-.00022-.00032*(1.-diffuse)))/9.;
 }
 float rim=pow(1.-max(0.,dot(n,v)),3.);

 vec3 u=reflect(-v,n);
 vec3 p=lamp.xyz-P;
 float att=lamp.w/(.8+dot(p,p));
 float glow=max(dot(normalize(p),n),0.);
 vec3 light=mix(vec3(.634,.61,.627),vec3(.371,.446,.565),space)+n.y*.136+mix(vec3(.52,.444,.334),vec3(.17,.206,.34),space)*diffuse*shadow;
 light+=vec3(.32,.17,.1)*max(.0,.25-n.y);
 light+=vec3(1.,.38,.11)*max(0.,dot(n,normalize(vec3(.62,.5,-.86))))*.33;
 light+=att*mix(vec3(1.,.47,.14),vec3(1.,.68,.32),space)*(.16+glow);
 col*=light;
 col+=vec3(1.,.82,.61)*.14*pow(max(0.,dot(n,h)),29.)*shadow;
 col+=rim*vec3(.57,.67,.98)*(.055+.45*max(0.,n.y));
 col+=vec3(1.,.49,.21)*pow(max(0.,dot(n,normalize(vec3(.72,.7,-.7)))),5.)*.26;
 if(M>.5&&M<1.5) col=C*(.96+.05*n.y);
 if(M>1.5&&M<2.5){
 vec2 q=L.yz+vec2(L.x*.45,0.);
 float f=noise(q*vec2(.72,6.))+noise(q*vec2(2.,44.))*.12;
 col*=.81+.23*f+.07*sin(92.*q.y+f*7.)+.045*noise(q*vec2(4.,173.));
 }
 if(M>2.5&&M<3.5){col=C*(.44+.65*smoothstep(-.6,.35,u.y)+.4*pow(sin(u.y*6.),2.))+1.37*pow(max(dot(u,l),0.),30.)+rim*.4;}
 if(M>3.5&&M<4.5)col=C*2.0;
 if(M>4.5&&M<5.5){vec2 q=(L.xy+L.zz)*94.;col*=.97+.032*cos(q.x*2.)+.025*cos(q.y*3.)+.05*hash(floor(q));}
 if(M>5.5&&M<6.5){float f=pow(.5+.5*cos(atan(n.x,n.z)*23.+n.y*5.),5.);col*=.95+.12*f;col+=vec3(.26,.135,.095)*pow(max(0.,1.-abs(n.y-.38)),10.)*(.5+f);}
 if(M>6.5&&M<7.5) col*=.91+.11*noise(P.xz*6.)+.07*noise(P.xz*90.);

 if(M>7.5&&M<8.5){
 vec2 p=P.xz*vec2(1.49,2.28);p.x+=mod(floor(p.y),2.)*.5;
 float k=hash(floor(p));vec2 e=abs(fract(p)-.5);
 float d=length(max(e-.34,0.));
 col*=.87+k*.23-.34*smoothstep(.115,.17,d)+.085*noise(p*7.);
 col+=.065*smoothstep(.079,.105,d)*(1.-smoothstep(.105,.14,d));
 }
 if(M>8.5&&M<9.5){
 vec2 u=vec2(P.x+P.z,P.y)*vec2(.73,1.55);u.x+=mod(floor(u.y),2.)*.5;
 vec2 b=abs(fract(u)-.5);
 col*=.92+.104*hash(floor(u))-.16*smoothstep(.47,.5,max(b.x,b.y))+.066*noise(u*22.);
 }
 if(M>9.5&&M<10.5)col*=.94+.06*cos(L.x*74.);
 if(M>10.5){float q=sin(L.y*38.)*.024;col+=q*C+.074*pow(max(dot(h,n),0.),33.);}
 col=mix(col,mix(vec3(.91,.764,.641),vec3(.19,.299,.416),space),smoothstep(7.,53.,dist)*.87);

 O=vec4(col,1.);
}
"""
full="""#version 330
out vec2 uv;
void main(){vec2 v=vec2((gl_VertexID<<1)&2,gl_VertexID&2);uv=v;gl_Position=vec4(v*2.-1.,0.,1.);}
"""
post="""#version 330
in vec2 uv;out vec4 result;uniform sampler2D screen,depth;uniform mat4 ivp;uniform vec3 eye;uniform float focus;
vec3 samplec(vec2 p){return texture(screen,p).rgb;}
float depthAt(vec2 p){float d=texture(depth,p).r;return .08/(1.-d*(1.-.08/140.));}
float hash(vec2 p){vec3 a=fract(p.xyx*.1031);a+=dot(a,a.yzx+33.33);return fract((a.x+a.y)*a.z);}
float noise(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+1.),f.x),f.y);}

uniform float time,space;
uniform vec4 bh;
float fbm(vec2 p){return noise(p)*.51+noise(p*2.14)*.26+noise(p*4.17)*.13+noise(p*8.3)*.07+noise(p*17.)*.03;}
vec3 skies(vec3 d){
 vec2 a=d.xy/(.82+abs(d.z)*.5)+d.zz*.13;
 float f=fbm(a*5.+time*.013);
 vec3 sky=mix(vec3(1.35,.82,.56),vec3(.19,.59,1.),smoothstep(-.12,.44,d.y));
 sky=mix(sky,vec3(.13,.26,.78),smoothstep(.3,.94,d.y));
 sky=mix(sky,vec3(1.,.9,.88),smoothstep(.53,.72,f));
 float c=length(d-normalize(vec3(-.22,.32,-1.)));
 sky+=vec3(1.,.62,.24)*(.077/(.047+c)+.72*smoothstep(.059,.056,c));
 float w=fbm(a*4.+f*1.6);
 vec3 night=vec3(.025,.067,.153)+vec3(.22,.36,.49)*smoothstep(.29,.79,w)*f+vec3(.06,.21,.32)*smoothstep(.55,.77,f);
 vec2 q=a*118.;
 float k=hash(floor(q));
 night+=smoothstep(.88,1.,k)*smoothstep(.22,.01,length(fract(q)-.5))*(1.+.48*sin(6.*time+k*143.));
 return mix(sky,night,space);
}
void main(){
 vec2 px=1./vec2(textureSize(screen,0));vec2 aspect=vec2(1.,px.x/px.y);
 vec2 b=(uv-bh.xy)*aspect/max(.0001,bh.z);
 float rad=length(b);
 bool on=bh.z>0.&&depthAt(uv)>bh.w;
 vec2 st=uv;
 if(on)st+=b*bh.z/aspect*min(1.,.51/max(.1,rad*rad*rad))*smoothstep(3.,1.,rad);
 float z=depthAt(st);
 vec4 far=ivp*vec4(st*2.-1.,1.,1.);
 vec3 dir=normalize(far.xyz/far.w-eye);
 vec3 col=samplec(st);
 if(z>135.)col=skies(dir);
 else {
 float fac=float(textureSize(screen,0).x)/720.;
 float blur=clamp((abs(z-focus)-1.39)*1.61,0.,7.)*fac;
 float ao=0.;float count=1.;
 for(int j=0;j<16;j++){
 float a=float(j)*2.4;vec2 d=vec2(cos(a),sin(a))*px;
 float del=(z-depthAt(st+d*(2.+float(j)*1.8)*fac));
 ao+=smoothstep(.017,.11,del)*(1.-smoothstep(.16,.57,del));
 vec2 o=st+d*blur*sqrt(.18+float(j)/16.);
 if(depthAt(o)>z-.45){col+=samplec(o);count++;}
 }
 col=col/count*(1.-.043*ao);
 }
 vec3 glow=vec3(0.);
 for(int i=0;i<18;i++){
 float a=float(i)*2.4;
 vec3 g=samplec(st+vec2(cos(a),sin(a))/aspect*(.003+.0026*float(i)));
 glow+=max(vec3(0.),g-.99)*.043;
 }
 col+=glow;
 if(on&&rad<3.6){
 float an=atan(b.y,b.x);
 float cloud=fbm(vec2(rad*8.+time*3.,sin(an*4.+rad*8.-3.*time)*.68));
 float e=abs(rad-1.);
 vec3 gas=mix(vec3(.24,.035,1.),vec3(1.,.12,.58),.5+.5*sin(an+time));
 col+=gas*(.19/(.08+e))*cloud*1.85*smoothstep(3.1,1.,rad);
 col=mix(vec3(.012,.005,.039),col,smoothstep(.95,1.,rad));
 col+=vec3(1.,.68,1.)*exp(-e*33.)*1.9;
 float angle=.23+.15*sin(time*2.);
 vec2 w=mat2(cos(angle),-sin(angle),sin(angle),cos(angle))*b;
 float x=w.x;float y=w.y+.13*sqrt(max(0.,1.-x*x*.25));
 float j=length(vec2(x,y*8.));
 float a=atan(y*8.,x);
 float disk=pow(max(0.,1.-j*.38),.6)*smoothstep(.68,1.14,j)*(.44+fbm(vec2(j*19.-time*3.,sin(a*2.-time*4.)+j*4.)))*smoothstep(2.7,1.68,j);
 if(y<0.||abs(x)>.96)col+=vec3(1.6,.73,1.92)*disk*2.;
 col+=vec3(.9,.44,1.)*exp(-abs(y)*17.)*smoothstep(3.,.56,abs(x))*.69;
 }
 col=col*.97;
 col=mix(col,vec3(dot(col,vec3(.28,.56,.16))),.087);
 col=(col-.43)*1.07+.454;
 col=mix(col,1.-.165*exp(-max(col-.835,0.)*5.),smoothstep(.831,.951,col));

 col*=1.-.53*dot(uv-.5,uv-.5);
 col+=.014*(hash(gl_FragCoord.xy)-.5);
 result=vec4(col,1.);
}
"""
class Renderer:
 def __init__(self,w,h,backend=None):
  self.w=w;self.h=h
  self.ctx=c=gl.create_standalone_context(require=330, **({"backend": backend} if backend else {}))
  self.p=p=c.program(vertex_shader=vs,fragment_shader=fs)
  self.ps=ps=c.program(vertex_shader=vs,fragment_shader='#version 330\nvoid main(){}')
  self.pp=pp=c.program(vertex_shader=full,fragment_shader=post)
  self.va=c.vertex_array(pp,[])
  self.draw=[]
  for typ in range(4):
   vert,ind=mesh(typ);vb=c.buffer(vert);ib=c.buffer(ind);inst=c.buffer(reserve=20000*80)
   def make(prog):return c.vertex_array(prog,[(vb,'3f 3f','v','n'),(inst,'4f 4f 4f 4f 4f /i','a','b','c','d','e')],ib,skip_errors=True)
   self.draw.append((inst,make(p),make(ps)))
  self.shadow=c.depth_texture((2048,2048));self.shadow.repeat_x=False;self.shadow.repeat_y=False
  self.sf=c.framebuffer(depth_attachment=self.shadow)
  self.tex=c.texture((w,h),4,dtype='f2')
  self.dep=c.depth_texture((w,h));self.dep.compare_func=''
  self.ff=c.framebuffer(self.tex,self.dep)
  self.out=c.simple_framebuffer((w,h),components=4)
  self.sh=np.diag([1/15,1/15,-1/65,1])@view(V(-8,11,4)*2+V(0,6,0),V(0,6,0))
  p['sh'].write(np.float32(self.sh.T.copy()));p['sm']=0
  pp['screen']=0;pp['depth']=1
 def close(self):
  self.ctx.release()

 def render(self,t,eye,tar,fov,roll=0,space=0,lamp=(0,0,0,0),hole=None):
  c=self.ctx
  f=1/tan(fov*pi/360)
  vp=np.array([[f*self.h/self.w,0,0,0],[0,f,0,0],[0,0,-140.08/139.92,-22.4/139.92],[0,0,-1.,0]])@trs(rz=roll)@view(eye,tar)
  self.vp=vp
  self.p['space']=float(space);self.p['lamp']=lamp;self.pp['time']=t;self.pp['space']=float(space)
  kino=(0,0,0,0)
  if hole:
   x,y,z,r=hole
   q=vp@V(x,y,z,1)
   if q[3]>.03:kino=(*(.5+.5*q[:2]/q[3]),r*f*self.h/self.w*.5/q[3],q[3]-.75*r)
  self.pp['bh']=kino
  for group,(buf,va,vs) in zip(objs,self.draw):
   if len(group)>20000:raise ValueError('A frame exceeds the 20,000-instance limit for a single shape type.')
   if group:buf.write(np.float32(group))
  c.enable(gl.DEPTH_TEST)
  self.sf.use();self.sf.clear(depth=1);self.ps['vp'].write(np.float32(self.sh.T.copy()))
  for group,(buf,va,vs) in zip(objs,self.draw):
   if group:vs.render(instances=len(group))
  self.ff.use();self.ff.clear(.43,.36,.78,1,depth=1)
  self.shadow.use(0);self.p['eye']=tuple(eye);self.p['vp'].write(np.float32(vp.T.copy()))
  for i,(group,(buf,va,vs)) in enumerate(zip(objs,self.draw)):
   self.p['mode']=i
   if group:va.render(instances=len(group))
  c.disable(gl.DEPTH_TEST)
  self.out.use();self.tex.use(0);self.dep.use(1);self.pp['ivp'].write(np.float32(np.linalg.inv(vp).T.copy()));self.pp['eye']=tuple(eye);self.pp['focus']=float(np.linalg.norm(tar-eye))
  self.va.render(vertices=3)
  raw=self.out.read(components=3,alignment=1)
  return np.frombuffer(raw,np.uint8).reshape(self.h,self.w,3)[::-1].copy()
