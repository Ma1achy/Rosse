// The galaxy's sky from any place in it, on the CPU, with the renderer's own shader text (sky.wgsl, transpiled).
//   sky GALAXY SHOT...   each SHOT.txt (shots.ts) gives a camera; writes SHOT.sky.f32 (rgb, line light; linear)
// Light unit: 1e6 Lsun per scene unit squared and steradian on the sky, no 4 pi, so a star is lum / distance^2.
#include "rt.hpp"
#include <sys/mman.h>
#include <sys/wait.h>
#include <ucontext.h>
#include <unistd.h>
#include <chrono>
#include <fstream>
#include <functional>
#include <map>
#include <sstream>
namespace w{
static inline float3 normalize(float3 a){return a/::sqrtf(dot(a,a));}
static inline float4 pow(float4 a,float4 b){return float4{::powf(a.x,b.x),::powf(a.y,b.y),::powf(a.z,b.z),::powf(a.w,b.w)};}
static inline uint16_t f2h(float f){uint32_t b;memcpy(&b,&f,4);uint s=(b>>16)&0x8000;int e=(int)((b>>23)&255)-112;uint m=b&0x7fffff;if(e>=31)return s|0x7bff;if(e<=0){if(e<-10)return s;m|=0x800000;int k=14-e;return s|((m+(1u<<(k-1)))>>k);}uint r=(e<<10)|(m>>13);r+=(m>>12)&1;return s|(r>0x7bff?0x7bff:r);}
static inline uint pack2x16float(float2 a){return (uint)f2h(a.x)|((uint)f2h(a.y)<<16);}
static inline float inverseSqrt(float x){return 1/::sqrtf(x);}
}
static inline uint2 mk2u(int2 a){return __builtin_convertvector(a,uint2);}static inline uint2 mk2u(uint2 a){return a;}static inline uint2 mk2u(float2 a){return __builtin_convertvector(a,uint2);}
static inline int2 mk2i(float2 a){return __builtin_convertvector(a,int2);}
#include GEN
using namespace w;using std::string;using std::vector;
static double now(){return std::chrono::duration<double>(std::chrono::steady_clock::now().time_since_epoch()).count();}
template<class T>static T*shared(size_t n){void*p=mmap(0,n*sizeof(T)+64,PROT_READ|PROT_WRITE,MAP_SHARED|MAP_ANONYMOUS,-1,0);if(p==MAP_FAILED){perror("mmap");exit(1);}return(T*)p;}
static vector<char> rd(const string&n,bool must=true){std::ifstream f(n,std::ios::binary);if(!f){if(!must)return{};fprintf(stderr,"missing %s\n",n.c_str());exit(1);}return vector<char>((std::istreambuf_iterator<char>(f)),{});}
static vector<float> rf(const string&n){auto b=rd(n);vector<float>v(b.size()/4);memcpy(v.data(),b.data(),v.size()*4);return v;}
typedef std::map<string,vector<double>> Rec;
static Rec rec(const string&n,vector<vector<double>>*maps=nullptr){std::ifstream f(n);if(!f){fprintf(stderr,"missing %s\n",n.c_str());exit(1);}Rec q;string l;while(std::getline(f,l)){std::istringstream s(l);string k;s>>k;vector<double>a;string t;while(s>>t)a.push_back(strtod(t.c_str(),0));if(maps&&k=="map")maps->push_back(a);else q[k]=a;}return q;}
static int WORKERS=4;
template<class F>static void par(int n,F f){int*next=shared<int>(1);*next=0;vector<pid_t>k;fflush(stdout);
 for(int w=0;w<WORKERS;w++){pid_t p=fork();if(!p){for(;;){int i=__atomic_fetch_add(next,1,__ATOMIC_RELAXED);if(i>=n)break;f(i);}_exit(0);}k.push_back(p);}
 bool bad=false;for(auto p:k){int s;waitpid(p,&s,0);bad|=s!=0;}munmap(next,68);if(bad){fprintf(stderr,"worker failed\n");exit(1);}}
// hb_mean has barriers: one fibre per invocation
static ucontext_t MAIN,FIB[256];static int CUR;static bool DONE[256];
static void yield_(){swapcontext(&FIB[CUR],&MAIN);}
static void body_(){hb_mean((uint)CUR);DONE[CUR]=true;}
static void mean_(){static vector<char> st(256*131072);wg_barrier=yield_;for(int i=0;i<256;i++){DONE[i]=false;getcontext(&FIB[i]);FIB[i].uc_stack.ss_sp=st.data()+i*131072;FIB[i].uc_stack.ss_size=131072;FIB[i].uc_link=&MAIN;makecontext(&FIB[i],body_,0);}
 for(bool any=true;any;){any=false;for(CUR=0;CUR<256;CUR++)if(!DONE[CUR]){any=true;swapcontext(&MAIN,&FIB[CUR]);}}wg_barrier=nullptr;}
static uint hsh(uint x){x^=x>>16;x*=0x7feb352d;x^=x>>15;x*=0x846ca68b;return x^x>>16;}
static float fr(float x){return x-floorf(x);}

static float PC;static float4*T;static int HROW,NREG,NPRIM,GR,GP,GZ,NL;static float RMAX,ZTOP,L0,L1;static const float*DS,*WP,*LEFT;static vector<float>PR;
static VtPrim*allPrims;static float4*OPT;
static int ONLY=-1; // LINES=region: that region alone
constexpr int AW=2048,AH=1960,KN=20;
// smooth star light at a galaxy point: light per scene unit cubed, star-forming share
static float2 starsAt(float3 p){float r=sqrtf(p.x*p.x+p.y*p.y);if(r>=RMAX)return float2{0,0};float x=sqrtf(r/RMAX)*(GR-1),y=atan2f(p.y,p.x)/6.2831853f;y=(y<0?y+1:y)*GP;int i=std::min((int)x,GR-2),j=(int)y;float a=x-i,b=y-j;j%=GP;int j1=(j+1)%GP;
 float zw=(WP[i*GP+j]*(1-b)+WP[i*GP+j1]*b)*(1-a)+(WP[(i+1)*GP+j]*(1-b)+WP[(i+1)*GP+j1]*b)*a;float dz=(p.z-zw)/ZTOP;if(fabsf(dz)>=1)return float2{0,0};float z=(copysignf(sqrtf(fabsf(dz)),dz)+1)*.5f*(GZ-1);int k=std::min((int)z,GZ-2);float c=z-k;
 auto v=[&](int I,int J){const float*q=DS+2*((I*GP+J)*(size_t)GZ+k);return float2{q[0]*(1-c)+q[2]*c,q[1]*(1-c)+q[3]*c};};
 return (v(i,j)*(1-b)+v(i,j1)*b)*(1-a)+(v(i+1,j)*(1-b)+v(i+1,j1)*b)*a;}
// their colour, less what the shot draws as single stars at this distance
static float4 leftOf(float young,float x){float u=x<=0?0:std::min(std::max((logf(x)-L0)/(L1-L0),0.f),1.f)*(NL-1);int i=std::min((int)u,NL-2);float f=u-i;const float*a=LEFT+6*i,*b=a+6;float4 o{0,0,0,0};for(int c=0;c<3;c++)o[c]=(a[c]*(1-f)+b[c]*f)*(1-young)+(a[c+3]*(1-f)+b[c+3]*f)*young;return o;}
// mean star light around a point of the disc, by radius and height, through the smooth dust
constexpr int JR=20,JZ=7;static float4*JT;
static float4 meanLight(float3 p){float r=std::min(sqrtf(p.x*p.x+p.y*p.y)/RMAX,.999f),z=std::min(sqrtf(fabsf(p.z)/ZTOP),.999f);float x=sqrtf(r)*(JR-1),y=z*(JZ-1);int i=(int)x,j=(int)y;float a=x-i,b=y-j;return (JT[i*JZ+j]*(1-b)+JT[i*JZ+j+1]*b)*(1-a)+(JT[(i+1)*JZ+j]*(1-b)+JT[(i+1)*JZ+j+1]*b)*a;}
static void light(){JT=shared<float4>(JR*JZ);par(JR*JZ,[&](int id){int i=id/JZ,j=id%JZ;float r=RMAX*(i/(JR-1.f))*(i/(JR-1.f)),z=ZTOP*(j/(JZ-1.f))*(j/(JZ-1.f));float4 s{0,0,0,0};const int ND=128;vt_load(0);
  for(int d=0;d<ND;d++){float c=1-(2*d+1.f)/ND,a=d*2.399963f+id,q=sqrtf(1-c*c);float3 dir{q*cosf(a),q*sinf(a),c};float t=0;float4 tr{1,1,1,1};float A=id*1.7f;float3 o{r*cosf(A),r*sinf(A),z};
   while(t<6){float dt=.004f+.09f*t;float3 p=o+dir*(t+.5f*dt);if(fabsf(p.z)>ZTOP||p.x*p.x+p.y*p.y>RMAX*RMAX)break;float2 st=starsAt(p);float4 k=OPT[0]*(1.f-OPT[1])*(cpu_smooth(0,p,.02f+.3f*dt)*dt);s+=tr*leftOf(st.y,1e9f)*(st.x*dt/ND);tr*=w::exp(-w::min(k,mk4f(40.f)));t+=dt;}}
  JT[id]=s;});}

static void buildMap(const string&dir,const vector<double>&m){ // region n x y, then the job's 24 floats (hii-gpu.ts build)
 int reg=(int)m[0],n=(int)m[1],ax=(int)m[2],ay=(int)m[3];const double*j=&m[4];int W=n+n/2+4,H=n+6;string file=dir+"/map_"+std::to_string(reg)+"_"+std::to_string(n)+".bin";auto old=rd(file,false);vector<float>px((size_t)W*H*8);float4 st;
 if(old.size()==px.size()*4+16){memcpy(&st,old.data(),16);memcpy(px.data(),old.data()+16,px.size()*4);}else{
  int levels=0;for(int k=n;k>=8;k/=2)levels++;uint words=(uint)ceil(W/32.)*32;static float*wk=shared<float>(32*32*48+10ull*512*512+8ull*512*512*4/3+64);static uint2*cl=shared<uint2>(800*520*2);static float4*se=shared<float4>(2);work=wk;cells=cl;state=se;
  HiiJob J{};J.centre=float3{(float)j[0],(float)j[1],(float)j[2]};J.pc=j[3];J.cloud=float3{(float)j[4],(float)j[5],(float)j[6]};J.sigma=j[7];J.q49=j[8];J.age=j[9];J.r_max=j[10];J.d2g=j[11];J.peak=j[12];J.tau_h=j[13];J.open_x=j[14];J.n=n;J.sys=0;J.row_words=words;J.giant_peak=j[15];J.giant=float4{(float)j[16],(float)j[17],(float)j[18],(float)j[19]};J.wide=j[20];job=J;
  par(32,[&](int y){for(uint x=0;x<32;x++)hb_sample(uint3{x,(uint)y,0});});mean_();
  auto all=[&](int k,auto f){par(k,[&](int y){for(int x=0;x<k;x++)f(uint3{(uint)x,(uint)y,0});});};
  all(n,hb_march);all(n,hb_fill);all(n,hb_shape);for(int i=1;i<levels;i++){job.level=i;all(n>>i,hb_mip);}for(int i=0;i<levels;i++){job.level=i;all((n>>i)+2,hb_store);}
  st=state[0];for(int z=0;z<2;z++)for(int y=0;y<H;y++)for(int x=0;x<W;x++){uint2 u=cells[(size_t)words*(n+8)*z+words*y+x];float*p=&px[4*((size_t)(z*H+y)*W+x)];float2 a=unpack2x16float(u.x),b=unpack2x16float(u.y);p[0]=a.x;p[1]=a.y;p[2]=b.x;p[3]=b.y;}
  std::ofstream o(file,std::ios::binary);o.write((char*)&st,16);o.write((char*)px.data(),px.size()*4);}
 for(int z=0;z<2;z++)for(int y=0;y<H;y++)memcpy(&t_hii.data[4*((size_t)(z*AH+ay+y)*AW+ax)],&px[4*((size_t)(z*H+y)*W)],W*16);
 int row=HROW+6*reg;T[row]=st;T[row+1]=float4{(float)ax,(float)ay,(float)n,T[row+1].w};}

int main(int c,char**v){
 if(c<3){fprintf(stderr,"sky GALAXY SHOT...\n");return 1;}if(getenv("WORKERS"))WORKERS=atoi(getenv("WORKERS"));
 string D=string(v[1])+"/";Rec S=rec(D+"scene.txt");auto I=[&](const char*k){return (int)S.at(k)[0];};
 PC=S["pc"][0];HROW=I("hiiRow");NREG=I("regions");NPRIM=I("prims");GR=I("gridR");GP=I("gridPhi");GZ=I("gridZ");NL=I("nLeft");RMAX=S["rMax"][0];ZTOP=S["zTop"][0];L0=S["left0"][0];L1=S["left1"][0];
 auto tb=rf(D+"tables.f32"),ds=rf(D+"stars.f32"),wp=rf(D+"warp.f32"),lf=rf(D+"left.f32");DS=ds.data();WP=wp.data();LEFT=lf.data();
 T=shared<float4>(tb.size()/4);memcpy((void*)T,tb.data(),tb.size()*4);vt_tables=T;
 auto gb=rf(D+"gas.f32");int n=(int)lrint(sqrt(gb.size()/8.));t_gas.ch=4;t_gas.layered=true;{size_t tot=0;for(int m=n;m;m/=2)tot+=(size_t)m*m*8;t_gas.data.resize(tot);memcpy(t_gas.data.data(),gb.data(),gb.size()*4);size_t o=0;
  for(int m=n;m;m/=2){const float*p=t_gas.data.data()+o;t_gas.m.push_back({m,m,2,p});size_t nx=o+(size_t)m*m*8;if(m>1){int h=m/2;for(int z=0;z<2;z++)for(int y=0;y<h;y++)for(int x=0;x<h;x++)for(int k=0;k<4;k++){auto at=[&](int a,int b){return p[4*((size_t)(z*m+2*y+b)*m+2*x+a)+k];};t_gas.data[nx+4*((size_t)(z*h+y)*h+x)+k]=.25f*(at(0,0)+at(1,0)+at(0,1)+at(1,1));}}o=nx;}}
 auto lb=rd(D+"gamer-lut.r16f");t_gamer_lut.ch=1;t_gamer_lut.data.resize(lb.size()/2);for(size_t i=0;i<lb.size()/2;i++)t_gamer_lut.data[i]=h2f(((uint16_t*)lb.data())[i]);t_gamer_lut.m={{64,64,(int)(lb.size()/2/4096),t_gamer_lut.data.data()}};
 t_stir.ch=4;t_stir.data=rf(D+"stir.f32");{int q=(int)lrint(cbrt(t_stir.data.size()/4.));t_stir.m={{q,q,q,t_stir.data.data()}};}
 t_hii.ch=4;t_hii.layered=true;t_hii.data.assign((size_t)AW*AH*8,0);t_hii.m={{AW,AH,2,t_hii.data.data()}};
 s_gas={0,1,0};s_vt={1,1,1};
 VtSystem*sy=shared<VtSystem>(1);sy->local_from_view=mkm43(float3{1,0,0},float3{0,1,0},float3{0,0,1},float3{0,0,0});sy->view_from_local=sy->local_from_view;sy->tables=uint4{12,0,0,42};sy->root_lo=int4{0,0,0,I("rootLevel")};vt_systems=sy;
 PR=rf(D+"prims.f32");allPrims=shared<VtPrim>(NPRIM);for(int i=0;i<NPRIM;i++){const float*p=&PR[20*i];VtPrim&q=allPrims[i];q.centre=packed3{p[0],p[1],p[2]};q.kind_flags=(uint)p[3];q.rows=mkm33(p[4],p[5],p[6],p[7],p[8],p[9],p[10],p[11],p[12]);q.params=float4{p[13],p[14],p[15],p[16]};}
 OPT=shared<float4>(8);for(int k=0;k<3;k++){auto&g=S[("grain"+std::to_string(k)).c_str()];for(int r=0;r<3;r++)OPT[r][k]=g[r];}for(int r=0;r<3;r++)OPT[r].w=OPT[r].x;for(int r=0;r<4;r++){OPT[3+r]=T[8+r];OPT[3+r].w=r<3?T[8+r].x:0;}cpu_optics=OPT;
 if(getenv("LINES")){OPT[0]=OPT[1]=OPT[6]=float4{0,0,0,0};ONLY=atoi(getenv("LINES"));}  // line light alone and no dust: to add up what a nebula sends (measure.py)
 double digLight;{auto j=rd(D+"ionised.json");string s(j.begin(),j.end());size_t p=s.find("\"diffuse\":");digLight=strtod(s.c_str()+p+10,0)/1e49*T[HROW+3].z;if(getenv("LINES"))digLight=0;}
 float4 digC=(OPT[4]+OPT[5])*(float)digLight;
 // the anchor of a camera at the first shot's place serves the light grid, which reads no noise
 double tl=now();light();fprintf(stderr,"light grid %.1f s; solar circle %.3g\n",now()-tl,(double)JT[11*JZ].y);
 for(int a=2;a<c;a++){double t0=now();string N=v[a];vector<vector<double>>maps;Rec q=rec(N+".txt",&maps);auto g=[&](const char*k,int i=0){return (float)q.at(k)[i];};
  auto an=rf(N+".anchor.f32");memcpy((void*)(T+12+(int)g("anchorRow")),an.data(),an.size()*4);
  float3 eye{g("eye"),g("eye",1),g("eye",2)},rt{g("right"),g("right",1),g("right",2)},up{g("up"),g("up",1),g("up",2)},fw{g("fwd"),g("fwd",1),g("fwd",2)};
  sy->local_from_view[3]=eye;
  // FIELD=points.f32 (offsets from the eye, x y z width): the dust field there, for the check against the TypeScript twin
  if(getenv("FIELD")){auto P=rf(getenv("FIELD"));vt_loaded=0xffffffffu;vt_load(0);vector<float>o;for(size_t i=0;i+3<P.size();i+=4)o.push_back(dust_pair(float3{P[i],P[i+1],P[i+2]},float2{P[i+3],P[i+3]}).x);std::ofstream(N+".field.f32",std::ios::binary).write((char*)o.data(),o.size()*4);continue;}
  for(int i=0;i<NREG;i++){int row=HROW+6*i;T[row+1].z=0;memcpy((void*)&T[row],&tb[4*row],16);}
  for(auto&m:maps)buildMap(v[1],m);double t1=now();
  int W=g("size"),H=g("size",1),sub=std::max(1,(int)g("sub")),spp=std::max(1,(int)g("spp"));float k=2*tanf(g("fov")/2)/H,limit=g("limit"),fine=q.count("fine")?g("fine"):1;int w=(W+sub-1)/sub,h=(H+sub-1)/sub;float kl=k*sub;
  float4*img=shared<float4>((size_t)w*h);float*tau=shared<float>((size_t)w*h*KN);float*ns=shared<float>(w*h);
  // knots of the dust in front, log spaced from 1 pc to 30 kpc
  float kn0=logf(1/PC),kn1=logf(30000/PC);
  auto march=[&](float3 dir,float jit,float*tk,float&steps){
   float fpr=kl;VtRay ray{};ray.o=float3{0,0,0};ray.d=dir;ray.t0=0;ray.t1=1e20;ray.fp0=0;ray.fp_rate=fpr;ray.jitter=jit;float4 em{0,0,0,0},tr{1,1,1,1};float tv=0;int kn=0;auto knots=[&](float t,float tv){float x=t<=0?-1:(logf(t)-kn0)/(kn1-kn0)*(KN-1);while(kn<KN&&kn<=x)tk[kn++]=tv;};
   // in and out of the drawn slab and cylinder
   float ta=0,tb_=1e9;{float zi=1/(fabsf(dir.z)<1e-9f?1e-9f:dir.z),a=(-ZTOP-.05f-eye.z)*zi,b=(ZTOP+.05f-eye.z)*zi;ta=std::max(ta,std::min(a,b));tb_=std::min(tb_,std::max(a,b));float A=dir.x*dir.x+dir.y*dir.y,B=eye.x*dir.x+eye.y*dir.y,C=eye.x*eye.x+eye.y*eye.y-RMAX*RMAX,d=B*B-A*C;if(A>1e-12f){if(d<=0)tb_=-1;else{d=sqrtf(d);ta=std::max(ta,(-B-d)/A);tb_=std::min(tb_,(-B+d)/A);}}}
   if(tb_<=ta){while(kn<KN)tk[kn++]=0;return em;}
   // prims this ray can meet, near to far
   static vector<std::pair<float,int>>list;list.clear();for(int i=0;i<NPRIM;i++){if(ONLY>=0&&i!=ONLY)continue;const float*p=&PR[20*i];float3 o{p[0]-eye.x,p[1]-eye.y,p[2]-eye.z};float b=dot(o,dir),d2=dot(o,o)-b*b,R=p[17]+4*fpr*std::max(b,0.f);if(d2<R*R&&b+R>0)list.push_back({b-R,i});}std::sort(list.begin(),list.end());
   static VtPrim buf[64];static VtNode nd[1];vt_prims_buf=buf;vt_nodes=nd;
   float t=ta;size_t first=0;
   while(t<tb_&&steps<6000){
    // one span: up to where the next group of prims would overflow the shader's lists
    float s1=tb_;int cnt=0;for(size_t i=first;i<list.size();i++){if(list[i].first>std::max(t*1.35f,t+20/PC)){s1=std::min(s1,list[i].first);break;}const float*p=&PR[20*list[i].second];float R=p[17]+4*fpr*t;float3 o{p[0]-eye.x,p[1]-eye.y,p[2]-eye.z};if(dot(o,dir)+R<t){if(i==first)first++;continue;}if(cnt<64)buf[cnt++]=allPrims[list[i].second];}
    s1=std::min(s1,std::max(t*1.35f,t+20/PC));if(cnt==0&&first>=list.size())s1=tb_;
    nd[0].prims=(uint)cnt<<20;VtSpan sp{};sp.t0=t;sp.t1=s1;sp.n=1;VtMarchHits hits;hits.n=0;hits.glows=0;uint nh=0;hii_n=0;
    if(cnt){vt_prims_march(sp,ray,&hits);nh=hii_begin(sp,ray);}hii_clump=0;uint hi=0;
    while(t<s1&&steps<6000){steps+=1;float fp=fpr*t,st=std::max(std::min(std::max(.07f*t,.5f/PC),45/PC)*fine,1.4f*fp);hii_fp=0;hii_fine=0;if(nh)st=std::min(st,std::max(hii_limit(ray,t),std::max(fp,.05f/PC)));
     float dt=std::min(st,s1-t);if(dt<=0)break;float tm=t+jit*dt;float3 at=dir*tm,p=eye+at;
     CpuDisc cd=cpu_disc(0,p,at,std::max(fp,.3f*dt));float kd=cd.kd;float2 sl=starsAt(p);float4 add=leftOf(sl.y,limit*tm*tm)*(sl.x*dt)+digC*(cd.dig*dt);
     if(nh){HiiLight q=hii_step(ray,t,t+dt,kd);kd=kd*q.keep+q.dust/dt;add+=q.add+q.sca;}
     while(hi<hits.n&&hits.hit[hi].t<t+dt){kd+=hits.hit[hi].val/dt;hi++;}
     for(uint i=0;i<hits.glows;i++){auto&e=hits.glow[i];float a=vt_gauss_cdf(t+dt-e.t,1/e.rate);if(a>e.at)add+=(e.tag==VT_GLOW_YOUNG?OPT[6]:e.tag==VT_GLOW_HII?OPT[3]+OPT[4]+OPT[5]:float4{0,0,0,0})*(e.val*(a-e.at));e.at=a;}
     float dtau=kd*dt;if(dtau>0)add+=OPT[1]*OPT[0]*meanLight(p)*dtau;float4 x=OPT[0]*dtau,s=w::exp(-w::min(x,mk4f(60.f))),self=select((1.f-s)/w::max(x,mk4f(1e-4f)),1.f-.5f*x+x*x*.16666667f,x<mk4f(1e-3f));
     em+=tr*self*add;tr*=s;tv+=dtau;t+=dt;knots(t,tv);if(tv>16){t=tb_;break;}}
   }
   while(kn<KN)tk[kn++]=tv;return em;};
  par(h,[&](int y){vt_loaded=0xffffffffu;vt_load(0);for(int x=0;x<w;x++){size_t o=(size_t)y*w+x;float4 e{0,0,0,0};float s=0;float tk[KN],ts[KN]={0};uint r=hsh(x+w*y+7919*a);float r0=r*2.3283064e-10f;
    for(int i=0;i<spp;i++){float ja=fr(r0+i*.61803399f),jx=spp>1?fr(r0*7+i*.7548777f):.5f,jy=spp>1?fr(r0*13+i*.5698403f):.5f;float3 d=normalize(fw+rt*((x+jx-.5f*W/sub)*kl)-up*((y+jy-.5f*H/sub)*kl));e+=march(d,ja,tk,s);for(int j=0;j<KN;j++)ts[j]+=tk[j]/spp;}
    img[o]=e/(float)spp;ns[o]=s/spp;for(int j=0;j<KN;j++)tau[o*KN+j]=ts[j];}});
  double t2=now();
  // to full size, then the stars behind the dust in front of each
  vector<float>out((size_t)W*H*4);for(int y=0;y<H;y++)for(int x=0;x<W;x++){float u=(x+.5f)/sub-.5f,z=(y+.5f)/sub-.5f;int i=(int)floorf(u),j=(int)floorf(z);float a1=u-i,b1=z-j;auto P=[&](int X,int Y){return img[(size_t)std::min(std::max(Y,0),h-1)*w+std::min(std::max(X,0),w-1)];};float4 e=(P(i,j)*(1-a1)+P(i+1,j)*a1)*(1-b1)+(P(i,j+1)*(1-a1)+P(i+1,j+1)*a1)*b1;memcpy(&out[4*((size_t)y*W+x)],&e,16);}
  auto sl=rd(N+".stars.f32",false);size_t nst=sl.size()/28,drawn=0;const float*sp=(const float*)sl.data();float psf=q.count("psf")?g("psf"):.6f;double sum=0;std::ofstream seen;if(q.count("list"))seen.open(N+".seen.txt");
  for(size_t i=0;i<nst;i++){const float*s=sp+7*i;float3 d{s[0],s[1],s[2]};float z=dot(d,fw);if(z<=0)continue;float X=dot(d,rt)/z/k+.5f*W,Y=.5f*H-dot(d,up)/z/k;if(X<-3||Y<-3||X>W+3||Y>H+3)continue;float r=sqrtf(dot(d,d)),ct=z/r;
   float u=X/sub-.5f,zz=Y/sub-.5f;int xi=std::min(std::max((int)floorf(u),0),w-2),yi=std::min(std::max((int)floorf(zz),0),h-2);float a1=std::min(std::max(u-xi,0.f),1.f),b1=std::min(std::max(zz-yi,0.f),1.f);float kk=std::min(std::max((logf(r)-kn0)/(kn1-kn0)*(KN-1),0.f),KN-1.001f);int kj=(int)kk;float kf=kk-kj,tt=0;
   // transmittances are blended, not depths: a pixel half behind a dark cloud lets half the light by
   float4 trn{0,0,0,0};for(int m=0;m<4;m++){float wt=(m&1?a1:1-a1)*(m&2?b1:1-b1);const float*tp=tau+((size_t)(yi+(m>>1))*w+xi+(m&1))*KN;float tv=tp[kj]*(1-kf)+tp[kj+1]*kf;trn+=w::exp(-w::min(OPT[0]*tv,mk4f(60.f)))*wt;}
   float4 f=trn*float4{s[3],s[4],s[5],0}/(k*k*ct*ct*ct);if(seen.is_open())seen<<(int)s[6]<<' '<<X<<' '<<Y<<' '<<trn.y*s[4]<<' '<<trn.y<<'\n';
   int R=(int)ceilf(3.5f*psf);float nn=0;for(int b=-R;b<=R;b++)for(int e=-R;e<=R;e++){float dx=floorf(X)+e+.5f-X,dy=floorf(Y)+b+.5f-Y;nn+=expf(-.5f*(dx*dx+dy*dy)/(psf*psf));}
   for(int b=-R;b<=R;b++)for(int e=-R;e<=R;e++){int px=(int)floorf(X)+e,py=(int)floorf(Y)+b;if(px<0||py<0||px>=W||py>=H)continue;float dx=px+.5f-X,dy=py+.5f-Y,g2=expf(-.5f*(dx*dx+dy*dy)/(psf*psf))/nn;for(int m=0;m<3;m++)out[4*((size_t)py*W+px)+m]+=f[m]*g2;}drawn++;}
  std::ofstream(N+".sky.f32",std::ios::binary).write((char*)out.data(),out.size()*4);
  if(q.count("tau")){std::ofstream(N+".tau.f32",std::ios::binary).write((char*)tau,(size_t)w*h*KN*4);}
  double ms=0;for(int i=0;i<w*h;i++)ms+=ns[i];fprintf(stderr,"%s: maps %.1f s, march %.1f s (%dx%d, %.0f steps), stars %zu drawn of %zu, %.1f s\n",N.c_str(),t1-t0,t2-t1,w,h,ms/w/h,drawn,nst,now()-t2);
  munmap(img,(size_t)w*h*16+64);munmap(tau,(size_t)w*h*KN*4+64);munmap(ns,w*h*4+64);}
}
