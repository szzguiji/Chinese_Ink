import numpy as np
def S(x):
 x=np.clip(x,0.,1.)
 return x*x*(3-2*x)
def unit(v):
 return v/np.maximum(1.e-9,np.linalg.norm(v,axis=-1,keepdims=True))
def G(x,c,w):return np.exp(-.5*((x-c)/w)**2)
def cue(t,keys):
 x,y=np.array(keys).T
 i=np.clip(np.searchsorted(x,t)-1,0,len(x)-2)
 return y[i]+(y[i+1]-y[i])*S((t-x[i])/(x[i+1]-x[i]))
def motion(with_effort=False):
 hz=96
 t=np.arange(-576,1537)/hz
 d=np.linspace(0,32,451)
 def smooth(x,s):
  n=int(s*hz*3)
  w=G(np.arange(-n,n+1),0,s*hz)
  return np.convolve(np.pad(x,n,mode='edge'),w/w.sum(),'valid')
 def curve(keys,s):return smooth(np.interp(t,*np.array(keys).T),s)
 # Spine translation and thrust. The power stroke begins at the hips.
 strokes=[(-4.1,.33,11),(-1.8,.27,11),(.72,.25,10),(2.84,.27,11),(5.57,.33,6),(7.96,.23,9),(8.43,.22,30),(11.65,.34,6)]
 thrust=sum(a*G(t,k,w) for k,w,a in strokes)
 brake=G(t,4.7,.43)*2.1+G(t,7.18,.44)*4.4
 v=np.full_like(t,8.)
 for j in range(1,len(t)):
  v[j]=v[j-1]+(1.48+thrust[j]-.047*v[j-1]**2-brake[j])/hz
 pitch=curve([(-6,4),(-4,28),(-2,-27),(-.52,7),(.4,-17),(1.53,25),(2,20),(3.02,-22),(3.9,-6),(4.84,0),(5.32,0),(6.15,13),(6.57,8),(7.46,-33),(7.8,-26),(8.12,1),(8.69,43),(9.12,37),(9.64,16),(10.34,4),(11.68,-18),(12.8,7),(13.98,4),(16,-5)],.186)
 yaw=curve([(-6,-5),(-4,18),(-2,-21),(.1,7),(1.7,25),(3.3,-17),(4.45,-8),(5.3,9),(6.2,18),(7.76,26),(8.72,-8),(9.94,-25),(11.14,-14),(12.58,18),(14,14),(16,-5)],.24)
 advance=np.cumsum(2.82+.88*smooth(v,.22))/hz
 u=advance[:,None]-d*(.84+.11*S((d-9)/16))
 p,y=[np.interp(u,advance,a) for a in [pitch,yaw]]
 p*=1.+.11*S(d/7)-.34*S((d-17)/15)
 y*=.95+.17*S(d/10)-.21*S((d-18)/14)
 T=t[:,None];neck=G(d,0,3.05)
 # Anticipation, independent search and fixation in the glide
 aim=curve([(-6,0),(.18,0),(.62,10),(1.55,1),(2.19,-10),(2.88,-2),(3.68,8),(4.03,10),(4.24,10),(4.63,-11),(5.34,-7),(5.79,4),(6.21,4),(6.85,-10),(7.38,-4),(7.98,13),(8.6,6),(8.98,-6),(9.78,-6),(10.66,-4),(11.92,6),(12.6,4),(14,1)],.095)
 look=curve([(-6,0),(1.42,3),(2.26,-8),(3.48,0),(3.94,14),(4.71,31),(5.25,11),(5.88,-5),(6.54,3),(7.53,4),(8.24,-12),(9.46,0),(11,8),(12.5,-3),(14,2)],.13)
 p+=aim[:,None]*neck
 y+=look[:,None]*G(d,0,3.8)
 # Rib cage lifts while head is poised, opposite diagonal compression in the pelvis
 p+=G(T,4.55,.67)*(24*G(d,5,2.8)-13*G(d,12,4))
 p+=G(T,7.61,.405)*(-6*G(d,4,2.1)+21*G(d,11,3.6)-18*G(d,18,3.1))
 p+=G(T,8.24,.39)*(10*G(d,6.4,3.3)-14*G(d,12,3.2)+13*G(d,18.5,3.6))
 p+=G(T,8.9,.48)*(8*G(d,9,4)-7*G(d,18,3))
 y+=G(T,7.73,.53)*(-18*G(d,10,4)+20*G(d,18,4)-12*G(d,26,5))
 p+=G(T,10.38,.63)*(8*G(d,5,3.4)-5*G(d,17,3.8))
 p+=G(d,30,4)*(8*G(T,1.58,.57)-6*G(T,4.82,.68)+8*G(T,7.86,.51)-8*G(T,11.18,.65))
 # Independent damped response along the chain
 target=np.deg2rad(np.stack([p,y],-1))
 tail=S((d-18)/14)
 w0=(27-9*S(d/18)-11*tail)[:,None]
 damp=(.94+.22*tail)[:,None]
 out=target.copy();w=np.zeros_like(target[0])
 for j in range(1,len(t)):
  a=w0*w0*(target[j]-out[j-1])-2*damp*w0*w
  a[1:-1]+=1250*np.diff(out[j-1],2,axis=0)+12*np.diff(w,2,axis=0)
  w+=a/hz;out[j]=out[j-1]+w/hz
 def axes(p,y):
  return np.stack([np.cos(p)*np.cos(y),np.sin(p),np.cos(p)*np.sin(y)],-1)
 p,y=out.transpose(2,0,1)
 F=axes(p,y)
 N=np.stack([-np.sin(y),0*y,np.cos(y)],-1);U=np.cross(N,F)
 roll=.19*np.tanh(np.gradient(y,axis=0)*hz*1.4)
 roll+=G(T,4.47,.62)*G(d,1,6)*.125+(.18*G(T,7.89,.38)-.19*G(T,8.57,.46))*G(d,9,7)
 roll[:,1:]-=.37*np.cumsum(np.diff(y,axis=1)*np.sin(.5*(p[:,1:]+p[:,:-1])),axis=1)
 c=np.cos(roll)[...,None];s=np.sin(roll)[...,None]
 U,N=c*U+s*N,c*N-s*U
 path=np.cumsum(axes(*np.deg2rad([pitch,yaw]))*v[:,None]/hz,0)
 path-=path[576]
 pos=np.zeros_like(F)
 pos[:,1:]=-np.cumsum(unit(F[:,1:]+F[:,:-1]),axis=1)*(32/450)
 pos+=path[:,None]
 channels=(pos,F,U,N,v)
 if with_effort:
  k=-np.gradient(F,32/450,axis=1)
  bend=np.stack([(k*U).sum(-1),(k*N).sum(-1)],-1)
  M=np.tanh(sum((a/17)*G(T,k-.28+(18-d)*.025,r+.08) for k,r,a in strokes))
  M+=.63*G(T,7.63,.31)*G(d,16,6)
  channels=(pos,F,U,N,bend,M)
 return [a[576:1920:2].copy() for a in channels]
