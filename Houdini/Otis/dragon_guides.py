# Python SOP appended to Dragon/drive.py and Dragon/limbs.py at build time.
import hou
def guides():
 P,F,U,N,B,M=motion(with_effort=True)
 t=np.arange(672)/48
 anchors=[];tension=[];length=[];translations=[];normals=[]
 def add(a,b,L,activity,i,normal):
  # Paired origins and insertions from the moving axial and appendicular skeleton
  anchors.append(np.stack([a,b],axis=1))
  length.append(L)
  normals.append(normal)
  tension.append(.12+activity)
  # subtract the slowly varying transport to retain local acceleration
  acc=np.gradient(np.gradient(P[:,i],axis=0),axis=0)*48**2
  accel=np.stack([np.sum(acc*F[:,i],-1),np.sum(acc*normal,-1)],-1)
  translations.append(-.014*np.tanh(accel/23))
 for k,(d,w) in enumerate([(3.3,1.96),(6.55,1.84),(9.65,2.36),(13.1,2.62),(16.55,2.34),(19.2,1.97)]):
  i=round(d*450/32);l=round(w*450/32)
  for sign in [-1,1]:
   h=1 if k==1 else 2
   base,elbow,wrist,palm,grip,reach,pull=limb(t,sign,h)
   for bank in (0,1):
    dy=.54 if not bank else -.38
    dz=sign*(.62 if k in [1,2,5] else .48)
    def radial(j):return dy*U[:,j]+dz*N[:,j]
    a=P[:,i+l]+radial(i+l);b=P[:,i-l]+radial(i-l)
    activation=.32*M[:,i]+.23*np.tanh(6*(B[:,i,0]*dy+B[:,i,1]*dz))
    if k in [1,5]:
     # Dorsal protractors and ventral retractors have opposing excursions
     shift=base[:,0,None]*F[:,i]+base[:,1,None]*U[:,i]*.42
     if bank:b=b+shift
     else:a=a+shift
     activation+=.44*(pull if bank else reach)
    else:activation+=.085*(1+np.sin(2.7*t+.8*sign-.23*d+3*bank))
    add(a,b,2*l*32/450,activation,i,unit(radial(i)))
 for h in [1,2]:
  i=round([0,6.65,19.2][h]*450/32)
  for sign in [-1,1]:
   base,elbow,wrist,palm,grip,reach,pull=limb(t,sign,h)
   def world(a):
    return P[:,i]+a[:,0:1]*F[:,i]+a[:,1:2]*U[:,i]+a[:,2:]*sign*N[:,i]
   a=base.copy();a[:,1]+=.28;a[:,0]+=.21 if h==1 else -.21
   b=elbow*.64+wrist*.36
   add(world(a),world(b),1.51 if h==1 else 1.62,.52*pull+.22*reach+.15*grip,i,N[:,i]*sign)
 return (np.stack(anchors,1),np.stack(tension,1),np.stack(translations,1),
         np.stack(normals,1),length)

node=hou.pwd()
g=node.geometry()
cache=node.cachedUserData('guides')
if cache is None:
 cache=guides()
 node.setCachedUserData('guides',cache)
ends,activity,acc,normal,rest=cache
frame=int(np.clip(round(node.evalParm('seconds')*48),0,671))
for key,default in [('tension',0.),('restlength',0.),('inertia',(0.,0.,0.)),('up',(0.,1.,0.))]:
 g.addAttrib(hou.attribType.Prim,key,default)
for j,pair in enumerate(ends[frame]):
 line=g.createPolygon(is_closed=False)
 for pt in g.createPoints(pair.tolist()):
  line.addVertex(pt)
 line.setAttribValue('restlength',float(rest[j]))
 line.setAttribValue('tension',float(activity[frame,j]))
 line.setAttribValue('inertia',tuple(acc[frame,j])+(0.,))
 line.setAttribValue('up',tuple(normal[frame,j]))
