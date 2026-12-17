"""Generate three editable ink-density layers on a 1600 x 900 design grid."""
import random
import numpy as np
import cv2 as cv
from scipy.interpolate import CubicSpline, PchipInterpolator
from math import sin,cos,pi

def landscape(seed=289, scale=2):
 if not isinstance(scale,int) or not 1<=scale<=4: raise ValueError("scale must be 1..4")
 S=scale
 W,H=1600*S,900*S
 R=random.Random(seed);U=R.uniform
 rng=np.random.default_rng(seed+358)
 layers={}
 def pt(x,y):return round(x*S),round(y*S)
 def poly(points,c):
  cv.fillPoly(I,[np.int32(np.array(points)*S+.5)],int(c),cv.LINE_AA)
 def brush(a,c=220,smooth=True):
  if len(a)<2:return
  b=np.array(a,float)
  if len(a)>2 and smooth:b=CubicSpline(np.arange(len(b)),b)(np.linspace(0,len(a)-1,6*len(a)))
  d=np.gradient(b[:,:2],axis=0)
  n=d[:,::-1]*[-1,1]*np.maximum(.09,b[:,2,None])/(np.linalg.norm(d,axis=1)[:,None]+.0001)*.5
  poly(np.vstack((b[:,:2]+n,(b[:,:2]-n)[::-1])),c)
 def dot(x,y,w,h,c,angle=0):
  cv.ellipse(I,pt(x,y),(max(1,round(w*S)),max(1,round(h*S))),angle,0,360,int(c),-1,cv.LINE_AA)
 def bush(x,y,w,c,num=22):
  for _ in range(num):
   u=U(-1,1);v=U(-1,1)
   dot(x+w*u,y+w*(v*.36+u*u*.1),w*U(.025,.21),w*U(.018,.097),c*U(.54,1),U(-36,25))
 def fir(x,y,h,c):
  brush([(x,y,h*.041),(x+h*.03,y-h*.7,h*.026),(x,y-h,.05)],c)
  for j in range(8):
   a=(j+U(.1,.85))/10
   w=(.038+.18*a)*h
   bush(x+U(-.31,.31)*w,y-h*(1-a*.84),w,c,8)
 def hill(coords,strength,base,freq,rock=1):
  l,r=coords[0][0],coords[-1][0]
  i=max(0,int(l*S));j=min(W,int(r*S));x=np.arange(i,j)/S
  h=PchipInterpolator(*np.array(coords).T)(x)
  for k in (74,33,17,8,4,2,1,.5):
   n=int((r-l)/k)+2
   h+=np.interp(x,np.linspace(l,r,n),rng.normal(size=n))*freq*k**.67*.32
  a=max(0,int(h.min()*S)-5);b=min(H,int(base*S))
  if b<=a:return
  y=np.arange(a,b,dtype='f')[:,None]/S
  dy=(y-h[None,:]).astype('f')
  shape=dy.shape
  def noise(w,z):
   return cv.resize(rng.normal(size=(max(2,int(shape[0]/S/z)),max(2,int(shape[1]/S/w)))).astype('f'),shape[::-1],interpolation=cv.INTER_CUBIC)
  mass=.65+.19*noise(48,79)+.085*noise(12,25)+.035*noise(3,5)+.04*noise(.67,.71)
  streak=noise(5,52)*.099+noise(1,13)*.041+noise(18,125)*.105
  mass+=rock*streak+.21*np.exp(-abs(dy)*.15)
  fade=np.clip((base-y)/(base-h[None,:]+.0001).clip(18)*1.45,0,1)
  mask=(dy>=0)*np.sqrt(fade)
  old=I[a:b,i:j]
  old[:]=np.clip(old*(1-mask)+mask*mass*strength,0,255).astype('uint8')
  def at(xx):return h[min(len(x)-1,max(0,int(xx*S)-i))]
  for k in range(int((r-l)*.47*rock)):
   xx=U(l,r);yy=at(xx);d=(base-yy)*U(.11,.83)
   if d<6:continue
   slope=U(-.46,.26);w=U(.45,5)*freq
   off=U(0,1)
   for m in range(R.randint(1,6)):
    px=xx+U(-4,4);py=max(at(px),yy+d*U(0,.58))
    length=d*U(.21,.61)
    if py+length>=base:continue
    brush([(px,py,.1),(px+slope*length*.21+U(-3,3),py+length*.19,w*U(.21,1)),(px+slope*length*.65+U(-4,4),py+length*.61,w*.34),(px+slope*length,py+length,.01)],strength*U(.33,1.02)*(1-(py-yy)/(base-yy))**.5)
  for k in range(int((r-l)*.16)):
   xx=U(l,r);yy=at(xx)
   if yy>=base-23:continue
   if R.random()<.19:fir(xx,yy+2,U(5,20)*freq,strength*.88)
   else:bush(xx,yy+U(-1,6),U(1.1,6)*freq,strength*.91,10)
 I=np.zeros((H,W),'uint8')
 hill([(0,282),(218,210),(456,308),(622,244),(703,174),(755,234),(810,127),(846,112),(900,223),(963,181),(997,248),(1060,202),(1213,353),(1600,268)],75,470,1.23,.47)
 hill([(0,380),(591,350),(678,270),(730,313),(753,280),(839,370),(940,324),(1031,258),(1075,209),(1101,186),(1150,249),(1195,238),(1230,350),(1600,310)],97,468,1,.65)
 hill([(0,330),(210,251),(427,290),(547,179),(581,237),(631,251),(683,345),(728,363),(801,435),(864,470)],132,496,1.51)
 hill([(865,474),(957,402),(992,388),(1040,371),(1134,268),(1167,308),(1210,298),(1314,430),(1600,364)],116,510,1.24)
 layers["far"]=I
 I=np.zeros((H,W),'uint8')
 hill([(0,239),(102,175),(142,209),(206,91),(246,62),(298,236),(347,217),(392,334),(501,385),(624,480),(820,505)],169,552,1.55,1.43)
 hill([(0,389),(174,318),(210,347),(295,298),(353,391),(412,368),(465,408),(520,460),(649,482),(712,499),(852,487),(916,514)],162,538,1.22)
 hill([(1040,539),(1112,488),(1149,445),(1236,389),(1280,333),(1310,362),(1372,303),(1472,336),(1551,218),(1600,199)],165,604,1.35)
 hill([(1172,580),(1272,548),(1326,464),(1382,480),(1431,437),(1477,466),(1528,391),(1600,375)],188,655,1.32)
 for k in range(480):
  x=U(1140,1610);y=560-.194*(x-1140)+34*sin(x*.016)+U(-18,20)
  fir(x,y,U(8,57),U(69,155))
 for x,y,w in [(1153,567,89),(1273,595,88),(707,514,92),(595,536,100),(842,489,42),(1492,638,133)]:
  brush([(x-w,y,0),(x-w*.52,y-3,5),(x+w*.02,y-7,12),(x+w,y,.1)],105)
  for _ in range(65):
   u=U(-w,w);bush(x+u,y-5-U(0,16)*(1-abs(u)/w),U(2,10),U(74,151),9)
 layers["mid"]=I
 I=np.zeros((H,W),'uint8')
 hill([(0,497),(115,535),(210,510),(296,550),(387,563),(452,590),(490,644),(581,702),(628,779),(710,960)],240,1170,1.46,1.71)
 hill([(0,724),(181,680),(263,726),(338,695),(423,745),(490,842),(555,940)],254,1160,1.5,1.3)
 hill([(986,925),(1049,853),(1207,795),(1265,773),(1367,725),(1431,674),(1481,685),(1560,582),(1600,548)],200,1080,1.45,1.15)
 for j in range(140):
  x=U(1230,1610);y=810-(x-1220)*.39+U(-42,32)
  fir(x,y,U(21,123),U(109,205))
 for j in range(160):
  x=U(0,566);y=521+x*.105+max(x-410,0)*.8+U(0,41)
  bush(x,y,U(4,27),U(163,248))
 layers["near"]=I

 return layers
