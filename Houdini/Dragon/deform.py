import hou
node=hou.pwd();g=node.geometry()
def attrib(k):return np.frombuffer(g.pointFloatAttribValuesAsString(k),'f').reshape(-1,3)
cached=node.cachedUserData("animation")
if cached is None:
 rest=attrib("P").astype(float)
 bone,key,part=attrib("bind").T
 dist=np.where(bone==-1,-rest[:,0],np.where(bone==-4,np.where(abs(key)==1,6.65,19.2),0.))
 rings=np.clip(dist*450/32,0,449.999999)
 lo=rings.astype(int);u=(rings-lo)[:,None]
 limbs=[(sgn,h,np.where((bone==-4)&(key==sgn*h))[0]) for h in [1,2] for sgn in [-1,1]]
 cached=motion(),rest,dist,lo,u,limbs,bone,part,attrib('paint')
 node.setCachedUserData("animation",cached)
data,rest,dist,lo,u,limbs,bone,part,paint=cached
f=int(np.clip(round(node.evalParm("seconds")*48),0,671));t=f/48
P,F,U,N,v=[x[f] for x in data]
q=rest.copy();q[:,0]+=dist

bulge=np.zeros(4)

for j,(side,h,ids) in enumerate(limbs):
 q[ids]=articulate(q[ids],paint[ids,1:],part[ids],side,h,t,bulge[j])
jaw=bone==-2
pivot=np.array([.22,-.39,0])
opening=.023+.14*G(t,8.44,.32)+.051*G(t,4.28,.34)+.033*G(t,1.33,.31)
q[jaw]=(q[jaw]-pivot)@spin(-opening)+pivot
eye=bone==-3
direction=data[1][min(671,f+13),0]-F[0]
q[eye,1]+=.045*np.tanh(5*direction[1]-.94*G(t,4.18,.42))
q[eye,0]+=.033*np.tanh(6*direction[2]+.72*G(t,4.25,.33))*np.sign(q[eye,2])
# gaze, brow compression, nostril dilation and jaw response
blink=.95*G(t,3.525,.045)+.9*G(t,7.33,.052)+.95*G(t,10.88,.046)
focus=.9*G(t,4.65,.52)+.87*G(t,7.86,.33)+.47*G(t,11.27,.48)
brow=bone==-7
q[brow,1]+=G(q[brow,0],.71,.45)*(.073*G(t,3.83,.26)-.033*focus+.058*G(t,8.62,.32)-.065*blink)
orb=(bone==-6)|eye
q[orb,1]=.212+(q[orb,1]-.212)*(1-.95*blink-.165*focus)
nostril=bone==-8
q[nostril,1]+=.046*(G(t,7.84,.24)+.52*G(t,4.6,.35))
# Advect curve tangents with delayed head rotation and wind. Integrate rest lengths exactly.
for side in (-1,1):
 ids=np.where((bone==-5)&(rest[:,2]*side>0))[0]
 shaft=q[ids].reshape(-1,12,3)
 guide=shaft.mean(1)
 dvec=np.diff(guide,axis=0)
 s0=np.linspace(0,1,len(dvec))
 ix=np.maximum(0,f-np.rint(22*s0**1.32).astype(int))
 wind=data[1][ix,0]-F[0]
 elev=wind@U[0];turn=wind@N[0]
 slope=s0*(.137*np.sin(4.1*t-7*s0+.84*side)+.011*(v-9)+.56*elev)
 dvec[:,1]+=slope*np.linalg.norm(dvec,axis=1)
 dvec[:,2]+=s0*(turn*.31+.1*side*np.cos(3*t-5*s0))*np.linalg.norm(dvec,axis=1)
 step=unit(dvec)*np.linalg.norm(np.diff(guide,axis=0),axis=1,keepdims=True)
 curve=np.vstack([guide[0],guide[0]+np.cumsum(step,axis=0)])
 tangent=unit(np.gradient(curve,axis=0))
 first=unit(np.cross(tangent,[0,1,0]));second=np.cross(tangent,first)
 a=np.arange(12)*np.pi/6
 radius=np.linalg.norm(shaft[:,0]-guide,axis=1)
 shaft[:]=curve[:,None,:]+radius[:,None,None]*(np.cos(a)[None,:,None]*first[:,None,:]+np.sin(a)[None,:,None]*second[:,None,:])
 q[ids]=shaft.reshape(-1,3)

def sample(x):return x[lo]+(x[lo+1]-x[lo])*u
xyz=sample(P)+q[:,0:1]*sample(F)+q[:,1:2]*sample(U)+q[:,2:3]*sample(N)
g.setPointFloatAttribValuesFromString("P",xyz.astype('f').tobytes())
