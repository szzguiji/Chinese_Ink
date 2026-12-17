#define D __device__ __forceinline__
typedef unsigned char byte;
D float sat(float x){return fminf(1,fmaxf(x,0));}
D float mix(float x,float y,float a){return x+(y-x)*a;}
D float s(float a,float b,float x){float q=sat((x-a)/(b-a));return q*q*(3-2*q);}
D float sq(float x){return x*x;}
D float len(float x,float y){return sqrtf(x*x+y*y);}
D float hash(int x,int y){unsigned v=(unsigned)x*1597334677u^(unsigned)y*3812015801u;v=(v^(v>>16))*2246822519u;v=(v^(v>>13))*3266489917u;return (v^(v>>16))*(1.f/4294967296.f);}
D float n(float x,float y){
 int i=__float2int_rd(x),j=__float2int_rd(y);
 float u=x-i,v=y-j;u*=u*(3-2*u);v*=v*(3-2*v);
 return mix(mix(hash(i,j),hash(i+1,j),u),mix(hash(i,j+1),hash(i+1,j+1),u),v)-.5f;
}
D float fb(float x,float y){
 float a=0,b=1;
 #pragma unroll
 for(int j=0;j<7;j++){a+=b*n(x,y);float k=1.72f*x+1.19f*y;y=-1.19f*x+1.72f*y;x=k+57;b*=.56f;}return a;
}

// Time since contact in seconds, normalized center, radius in pixels.
extern "C" __global__ void bloom(float *out,int W,int H,float seconds,float cx,float cy,float radius){
  int ix=blockIdx.x*blockDim.x+threadIdx.x, iy=blockIdx.y*blockDim.y+threadIdx.y;
  if(ix>=W||iy>=H)return;
  int index=iy*W+ix;
  if(seconds<=0||radius<=0){out[index]=0;return;}
  float t=seconds+1.5f;
  float dx=(ix+.5f-cx*W)*544.f/radius,dy=(iy+.5f-cy*H)*544.f/radius;
  float x=348+dx,y=525+dy;
  float grit=n(x*1.43f,y*1.43f),fibre=n(x*.29f+y*.33f,y*2.18f-x*.31f);
  float rough=fb(x*.051f,y*.051f),wash=fb(x*.006f,y*.007f);
  float j=fb(x*.012f+rough*.19f,y*.014f);
  float press=s(0,.154f,seconds);
  float q=sat(seconds/5.65f);
  float rad=544*(1-(1-q)*(1-q))+92*press*s(6.55,1.7,t);
  float dist=len(dx,dy*1.18f);
  float theta=atan2f(dy*1.18f,dx);
  float plait=fb(.029f*x+.013f*y, .014f*y+.39f*j);
  float fracture=fb(x*.034f+rough*.27f,y*.099f+.65f*j);
  float hair=fb(.074f*x+.24f*rough,.47f*y+.071f*x+2*j);
  float slant=fb((x+.9f*y)*.004f,(y-.35f*x)*.009f+wash*.87f);
  float sweep=fb(cosf(theta)*3.2f+dist*.003f,sinf(theta)*3.2f);
  float disorder=33*j+23*rough+10*fracture+5*fibre+2*grit+46*sweep;
  float d=dist-rad+disorder*s(0,189,rad);
  d+=s(0,505,rad)*(59*sinf(theta*3+.41f)+59*slant-46*cosf(theta*2-.61f));
  // Wet front moves even after the first large bloom has filled the sheet.
  float age=fmaxf(0,t-3.71f);
  float wick=s(3.71f,8.21f,t);
  float lag=s(9.f,20.f,t);
  float push=age*8.6f;
  float sway=fb(.006f*(x-push*1.47f),.009f*y+wash*.42f+.18f*sinf(age*.81f));
  float current=fb(.011f*(x-11*age),.024f*(y+age*2.2f)+.63f*sway+rough*.15f);
  float flood=s(3.4f,9.4f,t)*s(26.5f,21.4f,t);
  float capillary=fb(.014f*x+.007f*y-.081f*age,.058f*y+.017f*x+.57f*current+.38f*j);
  float channel=y-489+41*sinf(.008f*x-.28f*t)+31*sway+11*current;
  float fork=s(96,7,fabsf(channel+9*rough))*s(4.57f,7.55f,t)*s(11.3f,7.2f,t);
  float waterway=s(-.22f,.38f,.52f*capillary+current+.26f*wash+.31f*hair);
  d+=s(15.55f,20.9f,t)*(84*sway+77*slant+42*rough+41*current+61*wash);
  d+=flood*(38*sway+21*current+6*capillary-17*lag);
  d+=s(6.56f,20.9f,t)*(35*sinf(3.24f*theta+t*.46f)-27+12*sinf(t*.74f+2*theta));

  float crack=s(-.48f,.51f,.58f*rough+.42f*hair+plait);
  float pool=s(47,-29,d)*(.37f+.13f*j+.073f*rough);
  pool+=s(105,-13,d+44*plait)*(.142f+.14f*fracture+.075f*hair);
  pool+=.23f*s(8,-4,d)*(.55f+.45f*crack);
  pool+=s(7,-72,d)*(.23f+.26f*slant+.045f*hair);
  pool+=s(-12,-111,d)*(.04f+.117f*wash+.07f*j);
  pool+=expf(-sq((d+9)/7))*.16f;
  float diffuse=.55f+.45f*waterway;
  float crest=expf(-sq((d+20+12*current)/18));
  pool+=flood*(.19f*sway+.16f*current+.066f*capillary)*s(51,-96,d);
  pool+=.126f*flood*crest*diffuse;
  float creep=s(2.36f,5.27f,t)*s(8.37f,5.42f,t);
  float grain19=fb(.017f*x-.81f*t,.057f*y+.009f*x+.52f*current+.19f*rough);
  float breathe=expf(-sq((y-524+.183f*(x-340)+44*sway+19*current)/92)-sq((x-130-72*age)/247));
  float open19=s(-.19f,.51f,.78f*current+grain19+.38f*capillary+.19f*hair);
  pool*=1-creep*breathe*(.15f+.46f*open19)*s(15,-61,d);
  pool+=creep*s(-28,-93,d)*(.119f*grain19+.055f*current);
  pool*=1-.41f*fork*(.34f+.66f*waterway);
  pool*=1-.20f*s(9.23f,18.3f,t)*s(24.7f,21.f,t)*s(.24f,.81f,waterway);

  out[index]=sat(pool)*press;
}
