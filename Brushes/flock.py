import numpy as np,cv2 as cv
def ease(z):
 z=np.clip(z,0,1)
 return z*z*(3-2*z)
def flight(data,seconds,width=3840):
 data=np.asarray(data).reshape(15,2,23,5)
 a=np.zeros((width*9//16,width),'uint8')
 t=seconds
 def mark(pts,d,c):
  if c<=0:return
  direction=np.gradient(pts,axis=0)
  norm=direction[:,::-1]*[-1.,1.]/np.maximum(.00001,np.linalg.norm(direction,axis=1)[:,None])
  b=norm*np.maximum(.08,d[:,None])
  poly=np.vstack([pts+b,(pts-b)[::-1]])
  cv.fillPoly(a,[np.round(poly*(width/100.)).astype('i')],min(int(c),255),cv.LINE_AA,4)
 for i,bird in reversed(list(enumerate(data))):
  for side,wing in enumerate(bird):
   pts=wing[:,:2]*[1,-1]
   load=wing[:,4].mean()
   if load<.001:continue
   c=load*251*(.89+.11*np.sin(1.73*t+3*i+side*2.41))
   r=wing[:,3]
   l=bird[:,0,3].mean()/.052
   shape=bird[:,:,0:2]
   span=np.linalg.norm(shape[:,-1]-shape[:,0],axis=1)
   # Vary silhouette and width with the actual foreshortened wing.
   if i:l=.26*l+.74*span.max()
   facing=(span[side]-span[1-side])/max(.01,span.sum())
   touch=(.72+.23*np.sin(1.86*t+2.1*i)) if i else .89
   if i:c*=1.1+.22*facing
   x,y=pts[0]
   if x< -l*2 or x>1600+l*2:continue
   axis=pts[-1]-pts[0];axis=axis/max(.01,np.linalg.norm(axis))
   hand=1 if side else -1
   down=np.array([-axis[1],axis[0]])*hand
   for j in range((1 if i%4==1 else 0) if i else 1+side):
    stroke=pts[7+j*2:].copy()
    q=np.linspace(0,1,len(stroke))
    stroke+=np.outer((.034+.025*q)*l*(j+1)*.81,down)
    stroke-=np.outer(q*q*l*(.066+.012*i/10)*(j+1),axis)
    mark(stroke,.031*l*np.sin(q*np.pi)**.75,c*((.48+.11*j) if i else (.27+.075*j)))
   along=np.linspace(0,1,len(r))
   r=r*(.81+.27*np.sin(3.14*along+i+side*1.42+1.7*t))
   if i:
    # Let the tip of the inward wing disappear into the paper in a bank.
    rest=ease((158-24*t)/38.)
    depth=ease((np.sin(.94*t+1.68*i+3.14159*side)+.51)/1.43)*rest
    mid=.49+.18*np.sin(.91*t+1.75*i)
    if depth<.01:mark(pts,r*1.16,c)
    else:
     for start,end,alpha in [(0,8,1),(7,13,1-depth*.53),(12,17,1-depth*.79),(16,23,1-depth*.24)]:
      mark(pts[start:end],r[start:end]*1.16*(.3+.7*alpha),c*alpha)
   else:
    # The breaks travel only a little with the wing. Leave a whisper of a filament.
    gap=.55+.128*(side*2-1)+.063*np.sin(2.26*t+side*1.58)
    dry=ease((t-.2)/.8)*ease((9.1-t)/1.75)
    for piece in range(len(r)-1):
     m=(piece+.5)/(len(r)-1.)
     fade=np.exp(-((m-gap)/(.11+.017*np.sin(1.6*t)))**2)
     k=1-dry*fade
     mark(pts[piece:piece+2],r[piece:piece+2]*(.08+.91*k),c*(.025+.975*k))
    mark(pts[4:]+np.outer(.18*r[4:],down),r[4:]*.069,c*.15)
   if i==0 or i%3!=0:
    q=np.linspace(0,1,len(r)-8)
    mark(pts[8:]+np.outer(r[8:]*(.63-.75*q),down),(.14 if not i else .23)*r[8:]*np.sin(q*np.pi),c*(.21 if not i else .37))
   for j in ([] if i else [0,1]):
    stroke=pts[3:21].copy()
    q=np.linspace(0,1,len(stroke))
    stroke+=np.outer(r[3:21]*(.34+.48*j)*(.92+.12*np.cos(q*6)),down)
    mark(stroke,r[3:21]*np.sin(q*np.pi)*(.074+.072*j),c*(.23+.17*j))
  if load<.001:continue
  if i:c=bird[:,:,4].mean()*265
  rr=l*(.122 if i else .091)+4.3*ease(1-t/.54)
  dr=(bird[1,-1,:2]-bird[0,-1,:2])*[1,-1]
  right=dr/max(.01,np.linalg.norm(dr))
  body=np.array([-right[1],right[0]])*.98+right*(.19+.23*np.sin(t*1.62+i))
  if i:
   lean=.63*np.sin(.93*t+4.32*i)+.25*np.sin(1.67*t+2.72*i)
   body=np.array([-right[1],right[0]])*(.86+.31*np.sin(t*.97+i*2.15))+right*lean
  center=np.array([x,y])
  def pen(z,k,w,ink):
   mark(center+(np.outer(z,body)+np.outer(k,right))*rr,rr*np.array(w),ink*c)
  pen([-1.59,-.93,-.26,.33,1.06,1.8],[-.23,-.19,-.12,0,.19,.21],[.04,.53,.83,.74,.38,.055],1)
  pen([-2.12,-1.41,-1.1],[-.92,-.28,-.16],[.007,.135,.21],.98)
  for k in ([-1,1] if i%3!=1 else [0]):
   pen([.48,1.28,1.83,(2.33+.81*np.sin(i*3.67+.93*t) if i else 2.73)+.25*k+.24*np.cos(i+.63*t)],[.05,.23+.17*k,.29+.49*k,.27+(.84 if i else 1.18)*k],[.09,.32,.25,.007],.94 if k==1 else .79)
  cv.circle(a,tuple(np.round((center-(body*1.09+.22*right)*rr)*(width/100.)).astype(int)),int((width/100.)*max(.45,rr*.55)),int(c),-1,cv.LINE_AA,4)
 return a
