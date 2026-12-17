# Dragon skin in axial coordinates. Runs before the rig maps vertices to world space.
D=np.linspace(0,32,451)
ang=np.arange(88)*np.pi/44
ct,st=np.cos(ang),np.sin(ang)
rings=q[:451*88].reshape(451,88,3)
profiles=np.zeros((451,88));sliding=profiles.copy()
solved=node.inputs()[1].geometry()
if not solved.findPointAttrib('ot_disp') or len(solved.points())!=4536:
 raise hou.NodeError("Dragon skin expects 28 bundles and Both layers on the Otis node.")
channels=np.frombuffer(solved.pointFloatAttribValuesAsString('ot_disp'),'f')
raw=channels.reshape(2,28,9,3,3,3)[node.evalParm('skinlayer')]
gain=node.evalParm('skingain')
field=raw[:,:,2].mean(2)
bulge=gain*.34*np.tanh(89*field[24:,3:6,1].mean(1))
for k,(d,width) in enumerate([(3.3,1.96),(6.55,1.84),(9.65,2.36),(13.1,2.62),(16.55,2.34),(19.2,1.97)]):
 for side in [-1,1]:
  gate=S(side*st*2.4)
  shift=0.
  if k in [1,5]:shift=limb(t,side,1 if k==1 else 2)[0][0]
  for bank in (0,1):
   j=k*4+int(side>0)*2+bank
   x=(d-.7*shift-D)/width
   # Smooth interpolation avoids creases at element boundaries
   W=G(x[:,None],np.linspace(-1,1,9),.185)
   W/=np.maximum(1.e-8,W.sum(1,keepdims=True))
   disp=W@field[j,:,:2]
   center=[.53,-.34][bank]+x[:,None]*(.28 if k in [1,5] else .12)*(-1 if k==5 else 1)
   mask=gate*G(ct,center,.302 if bank==0 else .36)*G(x,0,.68)[:,None]
   profiles+=gain*mask*.18*np.tanh(disp[:,1,None]*73)
   sliding+=gain*mask*disp[:,0,None]*1.85
rings[:,:,0]+=sliding
rings[:,:,1:]*=(1+profiles[:,:,None])
