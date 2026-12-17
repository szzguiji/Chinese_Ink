# Articulated left/right fore and hind chains, x forward and y up.
def limb(t,side,h):
 # timing offsets differ between reaching and recovering
 fore=h==1
 ph=t-side*(.082+.069*G(t,4.45,1)+.058*G(t,8.05,.6))
 def pulse(a,w):return G(ph,a,w)
 follow=.48*pulse(1.16,.4)-.43*pulse(2.32,.39)+.49*pulse(3.16,.39)-.36*pulse(5.58,.48)+.43*pulse(6.37,.38)+.37*pulse(11.95,.5)
 if fore:
  reach=.67*pulse(1.02,.38)+(.49+.35*side)*pulse(4.53,.55)+pulse(8.17,.295)+.56*pulse(11.48,.41)
  pull=.55*pulse(1.86,.42)+.43*pulse(3.41,.38)+.51*pulse(5.4,.31)+.82*pulse(8.96,.32)+.47*pulse(12.42,.47)
  floatup=.4*pulse(2,.65)+.84*pulse(9.87,.64)+.35*pulse(13.4,.52)
  x=.37*reach-.26*pull+.12*follow
  y=.09*reach+.13*floatup-.105*pull
  z=.17*reach+.045*pull+.08*side*pulse(4.32,.64)
  upper=-46+70*reach-26*pull+9*follow-10*floatup
  lower=48+16*reach-39*pull+24*floatup-12*follow
  palm=-31+55*reach-45*pull+4*floatup
  grip=.31-.34*reach+.6*pulse(8.64,.23)+.32*pulse(4.99,.27)+.3*pulse(1.55,.21)+.21*pull
 else:
  reach=.63*pulse(.06,.36)+.63*pulse(2.37,.45)+.39*pulse(4.62,.54)+pulse(7.47,.38)+.46*pulse(11.11,.42)
  pull=.59*pulse(.96,.35)+.6*pulse(3.22,.37)+.44*pulse(5.81,.38)+pulse(8.29,.335)+.55*pulse(11.96,.44)
  floatup=pulse(9.51,.8)+.35*pulse(1.75,.49)+.4*pulse(13.26,.5)
  x=.225*reach-.28*pull-.13*floatup
  y=.11*reach-.13*pull+.05*floatup
  z=.135*reach+.125*pull
  upper=17+25*reach-64*pull-23*floatup
  lower=-56-3*reach-4*pull-13*floatup
  palm=-28+14*reach-48*pull-26*floatup
  grip=.36+.32*reach-.24*pull-.12*floatup
 z0=1. if fore else .905
 base=np.stack([x,y-.21,z+z0],axis=-1)
 def seg(a,L,z):
  a=np.deg2rad(a)
  return np.stack([L*np.sin(a),-L*np.cos(a),z],axis=-1)
 elbow=base+seg(upper,1.03 if fore else 1.11,.265+.115*reach)
 wrist=elbow+seg(lower,1.035 if fore else 1.04,.29+.085*pull)
 return base,elbow,wrist,np.deg2rad(palm),np.clip(grip,0,1),reach,pull
def restj(h):
 if h==1:return np.array([[0,-.21,1.],[-.61,-1.04,1.265],[.17,-1.72,1.555]])
 return np.array([[0,-.21,.905],[.51,-1.19,1.17],[-.38,-1.82,1.46]])
def basis(a,b):
 e=unit(b-a)
 n=unit(np.cross(e,[0,0,1]))
 return np.stack([e,n,np.cross(e,n)])
def spin(angle):
 c,s=np.cos(angle),np.sin(angle)
 return np.array([[c,s,0],[-s,c,0],[0,0,1.]])
def articulate(a,uv,part,sign,h,t,bulge):
 a=a.copy();a[:,2]*=sign
 base,elbow,wrist,palm,grip,reach,pull=limb(t,sign,h)
 r,e,w=restj(h)
 # decompose into rest bone frames and recover a smooth swept joint
 def local(p,q,b,c):
  return (a-p)@basis(p,q).T@basis(b,c)+b
 upper=local(r,e,base,elbow);lower=local(e,w,elbow,wrist)
 geom=part==1
 v=uv[:,0]
 # Stations 0..12, shoulder at 2, elbow at 6 and carpus at 10
 wEl=S((v*12-4.6)/2.8)[:,None]
 out=upper*(1-wEl)+lower*wEl
 attach=S((v*12-.25)/2.75)[:,None]
 seated=a+(base-r)*np.array([.54,.56,.55])
 out=out*attach+seated*(1-attach)
 # palm and independently cupped phalanges
 fingers=part>=20
 hand=a-w
 if h==2:hand[:,1]+=.098*S((v*12-10)/1.3)*(~fingers)+.098*fingers
 for finger in range(4):
  mask=part==20+finger
  g=limb(t-.045-.029*finger,sign,h)[4]
  spread=(finger-1)*(.195-.137*g)
  if finger==3:spread=-.15+.22*g
  pts=hand[mask]
  if finger<3:
   pts[:,2]+=spread*S((pts[:,0]-.29)/.59)
   anchor=np.array([.565,-.052,(finger-1)*.174+spread*.32])
   flex=S((pts[:,0]-.45)/.22)[:,None]
   pts+=( (pts-anchor)@spin(-.84*g+.08)+anchor-pts)*flex
  else:pts=pts@spin(.52*g-.23)
  hand[mask]=pts
 twist=.48+.31*reach-.1*pull if h==1 else .32+.19*reach
 co,si=np.cos(twist),np.sin(twist)
 hand[:,1],hand[:,2]=co*hand[:,1]+si*hand[:,2],co*hand[:,2]-si*hand[:,1]
 hand=hand@spin(palm)+wrist
 wW=S((v*12-8.9)/2.)[:,None]
 out=out*(1-wW)+hand*wW
 out[fingers]=hand[fingers]
 spur=part==13
 out[spur]=upper[spur]
 axis=unit(elbow-base)
 offset=out-base
 radial=offset-(offset@axis)[:,None]*axis
 out+=radial*bulge*(geom*G(v*12,3.74,1.15))[:,None]
 out[:,2]*=sign
 return out
