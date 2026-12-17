import numpy as np,cv2 as cv,random
from math import sin,cos,pi

def pine(data,seed=7103):
 """Paint the 35 Houdini Pine strokes. Return density and timing (18 levels/sec)."""
 a=np.asarray(data)
 if a.ndim!=2 or a.shape[1]!=7 or min(np.sum(a[:,5]==i) for i in range(35))<10:
  raise ValueError("Expected 35 Pine strokes with x,y,width,ink,touch,stroke,u")
 R=random.Random(seed);U=R.uniform
 I=np.zeros((4440,5400),'uint8');T=I.copy()+255
 def put(p,c,t=None):
  pts=np.int32(np.array(p)*6+.5)
  cv.fillPoly(I,[pts],min(255,int(c)),cv.LINE_AA)
  if t is not None:
   x,y,w,h=cv.boundingRect(pts);z=T[y:y+h,x:x+w]
   if z.size==0:return
   b=z.copy();cv.fillPoly(b,[pts-np.int32([x,y])],round(t*18))
   np.minimum(z,b,out=z)
 def slash(x,y,dx,dy,r,c,t=None):
  k=r/max(.001,np.hypot(dx,dy));nx=dy*k;ny=-dx*k
  put([(x,y),(x+.19*dx+nx,y+.19*dy+ny),(x+.65*dx+.55*nx,y+.65*dy+.55*ny),(x+dx,y+dy),(x+.36*dx-.75*nx,y+.36*dy-.75*ny),(x-.31*nx,y-.31*ny)],c,t)
 def fan(x,y,w,t,k,ink):
  for j in range(k):
   q=U(-1,1);u=x+q*w;v=y+U(-.25,.23)*w+q*q*w*.12-.16*q*w
   l=U(.31,.85)*w*(1-.49*abs(q))
   t0=t+.12*q+U(0,.39)
   tilt=q*.87+U(-.59,.46)
   slash(u-l*.49,v+.3*l,l*U(.8,1.6),-.61*l,l*.245,ink*U(.34,.76),t0)
   for m in range(R.randint(5,14)):
    h=U(-1.52,1.47)+tilt
    size=l*U(.56,1.53)
    slash(u+U(-1.1,1.1),v+U(-1,1),size*sin(h),-size*cos(h)*.68,U(.21,.78),ink*U(.51,1.04),t0+U(.0,.11))
   for m in range(4):
    slash(u+U(-4,4),v+U(-5,3),U(-3,5),U(-4,2),U(.54,2.5),ink*U(.45,1.1),t0)
 for i in range(35):
  p=a[a[:,5]==i].copy();p[:,1]*=-1
  d=np.gradient(p[:,:2],axis=0);N=d[:,::-1]*[1,-1]/np.linalg.norm(d,axis=1)[:,None]
  P=p[:,:2];W=p[:,2,None];D=N*W
  def ribbon(start,end,shift,thick,c,t=None):
   c0=P[start:end];v=D[start:end];j=shift
   put(np.vstack([c0+v*(j+thick),(c0+v*(j-thick))[::-1]]),c,t)
  # broken load, progressively dry as the hand leaves the page
  for j in range(0,len(p)-1,3):
   ribbon(j,j+6,0,1,p[j,3]*212,p[j,4])
  for j in range(17 if i<3 else 5):
   s=R.randint(0,len(p)-8);e=min(len(p),s+R.randint(8,88))
   q=np.linspace(0,1,e-s)[:,None];r=np.sin(pi*q)**.7
   ribbon(s,e,U(-1.02,1.)+U(-.38,.38)*q+.045*np.sin(11*q),U(.04,.34)*r,U(126,255) if j%4 else U(18,74))
  if i<3:
   for j in range(110):
    s=R.randint(0,len(p)-10);e=min(len(p),s+R.randint(4,42))
    q=np.linspace(0,1,e-s)[:,None]
    w=U(-1.1,1.08)
    ribbon(s,e,w+q*U(-.56,.42)+.06*np.sin(q*7),U(.012,.109)*np.sin(pi*q),U(45,137) if j%3 else U(186,255))
   for j in range(58):
    b=R.randrange(len(p));u,v=P[b]+U(-1.25,1.25)*D[b]
    slash(u,v,U(-10,6),U(-9,6),U(.67,3.6),U(47,252),p[b,4]+U(.03,.34))
 for i,w,k,ink in [(6,23,15,203),(7,13,6,160),(8,24,17,234),(9,31,17,215),(10,11,5,194),(11,19,11,249),(12,10,5,156),(13,24,16,244),(14,32,22,238),(15,14,10,206),(16,17,12,201),(18,11,6,205),(19,27,16,235),(20,13,9,201),(21,22,16,151),(22,33,21,232),(23,17,11,214),(25,14,8,157),(26,24,13,231),(27,33,24,239),(28,24,18,207),(29,29,14,212),(30,24,11,227),(31,16,8,247)]:
  x,y,r,c,t,_,_=a[a[:,5]==i][-1]
  fan(x,-y,w,t,k,ink)
  if w>22:fan(x-w*.87,-y-U(-3,13),w*.73,t+.24,int(k*.6),ink*.86)
 T=cv.erode(T,np.ones((7,7),'uint8'))
 m=T==255
 T[m]=cv.erode(T,np.ones((171,171),'uint8'))[m]
 I=np.maximum(I,cv.GaussianBlur(cv.dilate(I,np.ones((5,5),'uint8')),(0,0),4.1)*.56).astype('uint8')

 return I,T
