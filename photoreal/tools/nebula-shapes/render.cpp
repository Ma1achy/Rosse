// CPU renderer for one H II region at a time: runs hii-build.wgsl and hii-march.wgsl (transpiled by wgsl2cpp.py)
// inside a copy of ks_prim's march loop. render SCENES REGION OUT [size samples workers law seed-view]
//   MAP_SIZE is the ninth argument; law 0: the march's own step (1.4 x stellar voxel, sheet limit); law N>0: that, and at most mean front / N.
#include "rt.hpp"
#include <sys/mman.h>
#include <sys/wait.h>
#include <ucontext.h>
#include <unistd.h>
#include <chrono>
#include <fstream>
#include <map>
#include <sstream>
namespace w{
static inline float3 normalize(float3 a){return a/::sqrtf(dot(a,a));}
static inline float4 pow(float4 a,float4 b){return float4{::powf(a.x,b.x),::powf(a.y,b.y),::powf(a.z,b.z),::powf(a.w,b.w)};}
static inline uint16_t f2h(float f){uint32_t b;memcpy(&b,&f,4);uint s=(b>>16)&0x8000;int e=(int)((b>>23)&255)-112;uint m=b&0x7fffff;if(e>=31)return s|0x7bff;if(e<=0){if(e<-10)return s;m|=0x800000;int k=14-e;return s|((m+(1u<<(k-1)))>>k);}uint r=(e<<10)|(m>>13);if(m&0x1000)r++;return s|r;}
static inline uint pack2x16float(float2 a){return (uint)f2h(a.x)|((uint)f2h(a.y)<<16);}
static inline float inverseSqrt(float x){return 1/::sqrtf(x);}
}
static inline uint2 mk2u(int2 a){return __builtin_convertvector(a,uint2);}static inline uint2 mk2u(uint2 a){return a;}static inline uint2 mk2u(float2 a){return __builtin_convertvector(a,uint2);}
static inline int2 mk2i(float2 a){return __builtin_convertvector(a,int2);}
#include GEN
using namespace w;
using std::string;using std::vector;
static double now(){return std::chrono::duration<double>(std::chrono::steady_clock::now().time_since_epoch()).count();}
template<class T>static T*shared(size_t n){void*p=mmap(0,n*sizeof(T)+64,PROT_READ|PROT_WRITE,MAP_SHARED|MAP_ANONYMOUS,-1,0);if(p==MAP_FAILED){perror("mmap");exit(1);}return(T*)p;}
static vector<char> rd(const string&n){std::ifstream f(n,std::ios::binary);if(!f){fprintf(stderr,"missing %s\n",n.c_str());exit(1);}return vector<char>((std::istreambuf_iterator<char>(f)),{});}
static int WORKERS=4;
template<class F>static void par(int n,F f){int*next=shared<int>(1);*next=0;vector<pid_t>k;fflush(stdout);
 for(int w=0;w<WORKERS;w++){pid_t p=fork();if(!p){for(;;){int i=__atomic_fetch_add(next,1,__ATOMIC_RELAXED);if(i>=n)break;f(i);}_exit(0);}k.push_back(p);}
 bool bad=false;for(auto p:k){int s;waitpid(p,&s,0);bad|=s!=0;}munmap(next,68);if(bad){fprintf(stderr,"worker failed\n");exit(1);}}
// kernels with barriers: one fibre per invocation
static ucontext_t MAIN,FIB[256];static int CUR;static bool DONE[256];
static void yield_(){swapcontext(&FIB[CUR],&MAIN);}
static void body_(){hb_mean((uint)CUR);DONE[CUR]=true;}
static void mean_(){static vector<char> st(256*131072);wg_barrier=yield_;for(int i=0;i<256;i++){DONE[i]=false;getcontext(&FIB[i]);FIB[i].uc_stack.ss_sp=st.data()+i*131072;FIB[i].uc_stack.ss_size=131072;FIB[i].uc_link=&MAIN;makecontext(&FIB[i],body_,0);}
 for(bool any=true;any;){any=false;for(CUR=0;CUR<256;CUR++)if(!DONE[CUR]){any=true;swapcontext(&MAIN,&FIB[CUR]);}}wg_barrier=nullptr;}
static float frac_(float x){return x-floorf(x);}
static uint hsh(uint x){x^=x>>16;x*=0x7feb352d;x^=x>>15;x*=0x846ca68b;return x^x>>16;}
int main(int c,char**v){
 if(c<4){fprintf(stderr,"render SCENES REGION OUT [size samples workers law fov]\n");return 1;}
 string D=string(v[1])+"/";int id=atoi(v[2]);string OUT=v[3];int N=c>4?atoi(v[4]):1000,S=c>5?atoi(v[5]):4;WORKERS=c>6?atoi(v[6]):4;float law=c>7?atof(v[7]):0,FOV=c>8?atof(v[8]):3.4f;
 // one region per line: name=value lists written by pack.py
 std::ifstream f(D+"regions.txt");string l;std::map<string,vector<float>>*R=nullptr;std::map<string,vector<float>> q;
 while(std::getline(f,l)){std::istringstream s(l);string k;q.clear();while(s>>k){int n;s>>n;vector<float>a(n);for(auto&x:a){string t;s>>t;x=strtof(t.c_str(),0);}q[k]=a;}if((int)q["n"][0]==id){R=&q;break;}}
 if(!R){fprintf(stderr,"no region\n");return 1;}
 auto G=[&](const char*k,int i=0){return q.at(k)[i];};
 string g=D+"g"+std::to_string((int)G("g"));
 // tables: the galaxy's rows, then this region's
 auto tb=rd(g+".tables");size_t row=tb.size()/16;float4*T=shared<float4>(row+6);memcpy((void*)T,tb.data(),tb.size());vt_tables=T;
 auto gb=rd(g+".gas");int n=(int)lrint(sqrt(gb.size()/32.));t_gas.ch=4;t_gas.layered=true;{size_t tot=0;for(int m=n;m;m/=2)tot+=(size_t)m*m*8;t_gas.data.resize(tot);memcpy(t_gas.data.data(),gb.data(),gb.size());size_t o=0;
  for(int m=n;m;m/=2){const float*p=t_gas.data.data()+o;t_gas.m.push_back({m,m,2,p});size_t nx=o+(size_t)m*m*8;if(m>1){int h=m/2;for(int z=0;z<2;z++)for(int y=0;y<h;y++)for(int x=0;x<h;x++)for(int k=0;k<4;k++){auto at=[&](int a,int b){return p[4*((size_t)(z*m+b)*m+a)+k];};t_gas.data[nx+4*((size_t)(z*h+y)*h+x)+k]=.25f*(at(2*x,2*y)+at(2*x+1,2*y)+at(2*x,2*y+1)+at(2*x+1,2*y+1));}}o=nx;}}
 auto lb=rd(D+"gamer-lut.r16f");t_gamer_lut.ch=1;t_gamer_lut.data.resize(lb.size()/2);for(size_t i=0;i<lb.size()/2;i++)t_gamer_lut.data[i]=h2f(((uint16_t*)lb.data())[i]);t_gamer_lut.m={{64,64,(int)(lb.size()/2/4096),t_gamer_lut.data.data()}};
 s_gas={0,1,0};s_vt={1,1,1};
 VtSystem*sy=shared<VtSystem>(1);sy->local_from_view=mkm43(float3{1,0,0},float3{0,1,0},float3{0,0,1},float3{0,0,0});sy->view_from_local=sy->local_from_view;sy->tables=uint4{12,0,0,42};sy->root_lo=int4{0,0,0,-3};vt_systems=sy;
 float pc=G("pc");float3 C{G("centre"),G("centre",1),G("centre",2)};
 // ---- build
 int mapN=c>9?atoi(v[9]):512,levels=0;for(int m=mapN;m>=8;m/=2)levels++;uint words=(uint)ceil((mapN+mapN/2+4)/32.)*32;
 size_t WF=32*32*48+8ull*mapN*mapN+8ull*mapN*mapN*4/3+64;work=shared<float>(WF);cells=shared<uint2>((size_t)words*(mapN+8)*2);state=shared<float4>(2);
 HiiJob J{};J.centre=C;J.pc=pc;J.cloud=float3{G("at"),G("at",1),G("at",2)};J.sigma=G("sigma");J.q49=G("q49");J.age=G("age");J.r_max=G("rMax");J.d2g=G("d2g");J.peak=G("peak");J.tau_h=G("tau");
 {double K=HB_OPEN_K,V=(1/K-2/K/K+2/K/K/K)-exp(-K)*(2/K/K/K);J.open_x=(1-3*V)/K/V;}J.n=mapN;J.sys=0;J.row_words=words;J.giant_peak=G("giantPeak");J.giant=float4{G("giantAt"),G("giantAt",1),G("giantAt",2),G("cloudPc")};J.wide=G("wide");J.drawn=G("drawn");job=J;
 double t0=now();
 par(32,[&](int y){for(uint x=0;x<32;x++)hb_sample(uint3{x,(uint)y,0});});
 mean_();
 auto all=[&](int m,auto k){par(m,[&](int y){for(int x=0;x<m;x++)k(uint3{(uint)x,(uint)y,0});});};
 all(mapN,hb_march);all(mapN,hb_fill);all(mapN,hb_shape);
 for(int i=1;i<levels;i++){job.level=i;all((mapN>>i),hb_mip);}
 for(int i=0;i<levels;i++){job.level=i;all((mapN>>i)+2,hb_store);}
 int W=mapN+mapN/2+4,H=mapN+6;t_hii.ch=4;t_hii.layered=true;t_hii.data.resize((size_t)W*H*8);for(int z=0;z<2;z++)for(int y=0;y<H;y++)for(int x=0;x<W;x++){uint2 u=cells[(size_t)words*(mapN+8)*z+words*y+x];float*p=&t_hii.data[4*((size_t)(z*H+y)*W+x)];float2 a=unpack2x16float(u.x),b=unpack2x16float(u.y);p[0]=a.x;p[1]=a.y;p[2]=b.x;p[3]=b.y;}t_hii.m={{W,H,2,t_hii.data.data()}};
 double tBuild=now()-t0;float meanR=state[0].x;
 // ---- region rows, as hii-gpu.ts writes them
 bool host=G("host")>0;T[row]=state[0];T[row+1]=float4{0,0,(float)mapN,1};T[row+2]=float4{J.cloud.x,J.cloud.y,J.cloud.z,J.sigma};T[row+3]=float4{J.peak,J.tau_h,G("line"),G("stars")};T[row+4]=J.giant;
 T[row+5]=float4{host?J.giant_peak:0,host?J.wide:0,host?J.drawn:0,(q.count("reach")?G("reach"):1.2f*J.r_max)};
 VtPrim*pr=shared<VtPrim>(1);pr->centre=packed3{C.x,C.y,C.z};pr->kind_flags=VT_PRIM_HII;pr->params=float4{(float)row,pc,1e3f/pc,0};vt_prims_buf=pr;VtNode*nd=shared<VtNode>(1);nd->prims=1u<<20;vt_nodes=nd;
 float4*O=shared<float4>(9);for(int i=0;i<7;i++)O[i]=float4{G("optics",4*i),G("optics",4*i+1),G("optics",4*i+2),G("optics",4*i+3)};cpu_optics=O;float4 old{G("optics",28),G("optics",29),G("optics",30),G("optics",31)};
 // LIGHT=1: lines alone, no dust, to add up the light
 bool only=getenv("LIGHT");if(only){O[0]=O[1]=O[6]=old=float4{0,0,0,0};}
 // ---- camera: a fixed direction per region, 8 mean fronts away
 uint hs=hsh(id*7919u+13u);float cz=2*frac_(hs*2.3283e-10f)-1,ph=6.2831853f*frac_(hsh(hs)*2.3283e-10f);cz*=.9f;float3 view{sqrtf(1-cz*cz)*cosf(ph),sqrtf(1-cz*cz)*sinf(ph),cz};
 float dist=8*meanR/pc,wide=FOV*meanR/pc,pix=wide/dist/N;float3 eye=C-view*dist;float3 up=fabsf(view.z)<.95?float3{0,0,1}:float3{1,0,0};auto cr=[](float3 a,float3 b){return float3{a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};};float3 rt=normalize(cr(view,up)),dn=cr(view,rt);
 vt_load(0);
 // dv_level_w's voxel at the region, scene units (levels of a galaxy half-size in (3.8, 7.6])
 float w0=.5f/128,ib=1/(61.44f*w0),uz=4*fabsf(C.z)*ib,voxel=w0*std::min(std::max(std::max(std::max(fabsf(C.x),fabsf(C.y))*ib,std::min(uz,sqrtf(8*uz))),1.f),32.f);
 float reach=hii_reach(row)/pc,own=hii_own(row)/pc;
 // starlight of the disc [A]: 10 Lsun/pc^2 through 600 pc, and its scattered glow per unit V depth
 float jstar=1e-5f*pc*pc/(600/pc),back=.5e-5f*pc*pc;float4 amb=O[1]*old*(.12e-5f*pc*pc);
 float4*img=shared<float4>((size_t)N*N);float*steps=shared<float>((size_t)N*N);float*depth=shared<float>((size_t)N*N);
 auto march=[&](float3 dir,float jit,float tstop,float&ns,float&tauOut)->std::pair<float4,float4>{
  VtRay ray{};ray.o=eye;ray.d=dir;ray.t0=0;ray.t1=1e20;ray.fp0=0;ray.fp_rate=pix;ray.jitter=jit;
  // the dust around the region is marched too, so its outline is never cut by this renderer
  float b=-dot(eye-C,dir),h=std::max(reach,.75f*wide);float4 em{0,0,0,0},tr{1,1,1,1};tauOut=0;
  float t=std::max(0.f,b-h),end=std::min(b+h,tstop);VtSpan sp{};sp.t0=t;sp.t1=end;sp.n=1;if(end<=t)return{em,tr};
  VtMarchHits hits;hits.n=0;hits.glows=0;cpu_young(vt_prims_buf[0],sp,ray,&hits);uint nh=hii_begin(sp,ray);
  float vert=1e30;
  while(t<end&&ns<4096){ns+=1;float fp=pix*t;float st=std::max(std::min(1.4f*std::max(fp,voxel),vert),fp);
   if(law>0)st=std::min(st,std::max(fp,meanR/pc/law));
#ifdef HAS_LIMIT
   if(law==0&&nh)st=std::min(st,std::max(hii_limit(ray,t),fp));
#endif
   float dt=std::min(st,end-t),tm=t+jit*dt;float3 p=eye+dir*tm;
   vt_hint_dl=dir;float kd=cpu_disc(0,p,std::max(fp,.03f*dt));vert=.35f*std::max(vt_hint.z*vt_hint.y,.5f*vt_hint.x);
   float4 add=old*(jstar*dt);if(nh){HiiLight q=hii_step(ray,t,t+dt,kd);kd=kd*q.keep+q.dust/dt;add+=q.add+q.sca;}
   for(uint i=0;i<hits.glows;i++){auto&e=hits.glow[i];if(e.tag!=VT_GLOW_YOUNG)continue;float at=vt_gauss_cdf(t+dt-e.t,1/e.rate);if(at>e.at)add+=O[6]*(e.val*(at-e.at));e.at=at;}
   float dtau=kd*dt;add+=amb*dtau;float4 x=O[0]*dtau,s=w::exp(-w::min(x,mk4f(60.f)));float4 self=select((1.f-s)/w::max(x,mk4f(1e-4f)),1.f-.5f*x+x*x*.16666667f,x<mk4f(1e-3f));
   em+=tr*self*add;tr*=s;tauOut+=dtau;t+=dt;if(tauOut>14&&O[0].x>0)break;}
  if(tstop>1e19)em+=tr*old*back;return{em,tr};};
 double t1=now();
 par(N,[&](int y){for(int x=0;x<N;x++){float4 e{0,0,0,0};float ns=0,tau=0;float o=hsh(x+N*y)*2.3283064e-10f;for(int s=0;s<S;s++){float ja=frac_(o+s*.61803399f),jx=S>1?frac_(o*7+s*.7548777f):.5f,jy=S>1?frac_(o*13+s*.5698403f):.5f;float a=(x+jx-.5f*N)*pix,b=(y+jy-.5f*N)*pix;float3 d=normalize(view+rt*a+dn*b);float u;e+=march(d,ja,1e20,ns,u).first;tau+=u;}
  img[(size_t)y*N+x]=e/(float)S;steps[(size_t)y*N+x]=ns/S;depth[(size_t)y*N+x]=tau/S;}});
 double tMarch=now()-t1;
 // the listed stars, as points behind their own dust
 auto&L=q["list"];float area=pix*pix*dist*dist;for(size_t i=0;!only&&i+3<L.size();i+=4){float3 p=C+float3{L[i],L[i+1],L[i+2]}/pc-eye;float z=dot(p,view),sx=dot(p,rt)/z/pix+.5f*N,sy_=dot(p,dn)/z/pix+.5f*N;float ns=0,u;float4 tr=march(normalize(p),.5f,sqrtf(dot(p,p)),ns,u).second;float s2=.8f*N*N/1e6f;int r=5;for(int b=-r;b<=r;b++)for(int a=-r;a<=r;a++){int X=(int)sx+a,Y=(int)sy_+b;if(X<0||Y<0||X>=N||Y>=N)continue;float d2=(X+.5f-sx)*(X+.5f-sx)+(Y+.5f-sy_)*(Y+.5f-sy_);img[(size_t)Y*N+X]+=tr*O[6]*(L[i+3]/area*expf(-.5f*d2/s2)/(6.2831853f*s2));}}
 std::ofstream of(OUT+".f32",std::ios::binary);of.write((char*)img,(size_t)N*N*16);double ms=0;for(int i=0;i<N*N;i++)ms+=steps[i];
 std::ofstream(OUT+".tau",std::ios::binary).write((char*)depth,(size_t)N*N*4);
 std::ofstream(OUT+".steps",std::ios::binary).write((char*)steps,(size_t)N*N*4);
 std::ofstream mp(OUT+".map",std::ios::binary);mp.write((char*)(work+hb_levels(0)),(size_t)mapN*mapN*32);
 if(only){double e=0;for(int i=0;i<N*N;i++)e+=img[i].w;printf("light out / light used %.3f\n",e*pix*pix*dist*dist/((double)G("line")*state[0].y*state[0].z*(O[3].w+O[4].w+O[5].w)));}
 printf("%d meanR %.2f absorbed %.3f n2 %.1f voxel %.1f pc reach %.0f own %.0f build %.1f s march %.1f s steps %.1f\n",id,meanR,state[0].z,state[1].y,voxel*pc,reach*pc,own*pc,tBuild,tMarch,ms/N/N);
}
