// The renderer's own march, one ray at a time, at any screen position.
// rays <scene dir> <view> <frame> <W> <H> <in.f32> <out.f32> [fp=2] [x=.12] [y=1] [ph=1] [dx= dy= dz=] [zoom=1] [froxel=0]
// in: x y phase per ray (full-resolution px; phase is the step offset, 0..1), consecutive groups of 32 are one 16 x 2 tile and should be neighbours.
// out: tau r g b depth per ray. fp = dust and light filter width in px (the renderer: 2), y = step length scale, ph = phases averaged,
// d* = eye shift in units of the scene, along the camera's right, down, forward. NP = processes.
#include "scene.hpp"
#include <unistd.h>
#include <sys/mman.h>
#include <sys/wait.h>
#include <chrono>
int main(int c,char**v){if(c<8)return 1;loadScene(v[1],v[2]);loadFrame(atoi(v[3]));int W=atoi(v[4]),H=atoi(v[5]);
 std::map<std::string,double>o={{"fp",2},{"x",.12},{"y",1},{"ph",1},{"dx",0},{"dy",0},{"dz",0},{"zoom",1},{"froxel",0}};
 for(int i=8;i<c;i++){std::string a=v[i];auto p=a.find('=');auto k=a.substr(0,p);if(!o.count(k)){fprintf(stderr,"option? %s\n",v[i]);return 1;}o[k]=atof(a.c_str()+p+1);}
 u_acc.grid=float4{2,0,0,0}; // captures older than this field hold nothing there
 // the full frame around the captured centre
 obs.cam_r0.w+=.5f*(W-obs.screen_cfg.x);obs.cam_r1.w+=.5f*(H-obs.screen_cfg.y);obs.screen_cfg.x=W;obs.screen_cfg.y=H;obs.reserved0.y*=o["zoom"];
 float3 right{obs.inv_cam_r0.x,obs.inv_cam_r1.x,obs.inv_cam_r2.x},down{obs.inv_cam_r0.y,obs.inv_cam_r1.y,obs.inv_cam_r2.y},fwd{-obs.inv_cam_r0.z,-obs.inv_cam_r1.z,-obs.inv_cam_r2.z};
 float3 mv=right*(float)o["dx"]+down*(float)o["dy"]+fwd*(float)o["dz"];obs.inv_cam_r0.w+=mv.x;obs.inv_cam_r1.w+=mv.y;obs.inv_cam_r2.w+=mv.z;
 band=uint4{0,2,1,16};ks.data=(uint*)calloc(4096,4);for(int i=0;i<5;i++)ks.data[i]=0;
 for(Img*t:{&out_a,&out_b,&out_d,&out_t,&prev_a,&prev_b,&prev_t}){t->w=16;t->h=2;t->p=(float4*)aligned_alloc(16,16*32);memset((void*)t->p,0,512);}
 size_t NP=getenv("NP")?atoi(getenv("NP")):4;
 // the light froxel of this frame, by the shader's own pass
 {int cell=std::max(1,(W/2+47)/48),fw=(W/2+cell-1)/cell,fh=(H/2+cell-1)/cell,fd=128;Tex cap=t_froxel;u_acc.cfg.z=cell;t_froxel.data.assign((size_t)fw*fh*fd*4,0.f);t_froxel.ch=4;t_froxel.m={{fw,fh,fd,t_froxel.data.data()}};out_froxel=Tex{};out_froxel.m={{fw,fh,fd,nullptr}};
  float*sh=(float*)mmap(0,t_froxel.data.size()*4,3,MAP_SHARED|MAP_ANON,-1,0);std::vector<pid_t>k;FROX=sh;FRW=fw;FRH=fh;
  for(size_t p=0;p<NP;p++){pid_t q=fork();if(q){k.push_back(q);continue;}for(int z=0;z<fd;z++)if(z%NP==p)for(int y=0;y<fh;y++)for(int x=0;x<fw;x++){reset_private();vt_loaded=0xFFFFFFFFu;light_froxel(uint3{(uint)x,(uint)y,(uint)z});}_exit(0);}
  for(pid_t q:k){int st;waitpid(q,&st,0);if(st)return 4;}memcpy(t_froxel.data.data(),sh,t_froxel.data.size()*4);
  if(o["froxel"]){double e=0,s=0;if(cap.data.size()==t_froxel.data.size())for(size_t i=0;i<cap.data.size();i++)if(i%4<3){e+=std::fabs(cap.data[i]-t_froxel.data[i]);s+=std::fabs(cap.data[i]);}printf("froxel against the captured one: mean |difference| / mean %.2e (%zu %zu)\n",e/s,cap.data.size(),t_froxel.data.size());}}
 auto in=[&]{std::string f=v[6];FILE*h=fopen(f.c_str(),"rb");fseek(h,0,2);size_t s=ftell(h);rewind(h);std::vector<float>b(s/4);fread(b.data(),4,b.size(),h);fclose(h);return b;}();
 size_t N=in.size()/3,T=(N+31)/32;float*out=(float*)mmap(0,N*20+64,3,MAP_SHARED|MAP_ANON,-1,0);int ph=o["ph"];FPX=o["fp"];u_acc.cfg.x=o["x"];u_acc.cfg.y=o["y"];u_acc.jit.w=1;
 size_t*next=(size_t*)mmap(0,4096,3,MAP_SHARED|MAP_ANON,-1,0);auto t0=std::chrono::steady_clock::now();std::vector<pid_t>kids;
 for(size_t p=0;p<NP;p++){pid_t q=fork();if(q){kids.push_back(q);continue;}
  for(;;){size_t i=__sync_fetch_and_add(next,1);if(i>=T)break;double a[32][5]={};
   for(int h=0;h<ph;h++){for(int k=0;k<32;k++){size_t r=std::min(i*32+k,N-1);float f=in[3*r+2]+(float)h/ph;f-=::floorf(f);RJ[k]=float3{f,.5f*in[3*r]-(k&15),.5f*in[3*r+1]-(k>>4)};}
    auto run=[&](auto f){for(int k=1;k<=32;k++){int li=k%32;reset_private();vt_loaded=0xFFFFFFFFu;f(li);}};
    memset((void*)out_t.p,0,512);memset((void*)out_d.p,0,512);
    run([&](int li){ks_classify(uint3{(uint)li%16,(uint)li/16,0},uint3{0,0,0},(uint)li);});int cls=ks.data[0];ks.data[1]=ks.data[2]=ks.data[3]=ks.data[4]=0;
    reset_private();vt_loaded=0xFFFFFFFFu;ks_tail(uint3{0,0,0});ks.data[1]=ks.data[2]=ks.data[3]=ks.data[4]=0;
    run([&](int li){uint3 wg{0,0,0},l{(uint)li%16,(uint)li/16,0};if(cls==1)ks_light(wg,l,li);else if(cls==2)ks_dense1(wg,l,li);else if(cls==3)ks_denseN(wg,l,li);else if(cls==4)ks_prim(wg,l,li);});
    for(int k=0;k<32;k++){float4 q=out_t.p[k];a[k][0]+=q.x;a[k][1]+=q.y;a[k][2]+=q.z;a[k][3]+=q.w;a[k][4]+=out_d.p[k].x;}}
   for(int k=0;k<32&&i*32+k<N;k++)for(int j=0;j<5;j++)out[(i*32+k)*5+j]=a[k][j]/ph;}
  {long v[5]={N_gamer_noise,N_vt_gas_direct_with_heights,N_stellar_emissivity,N_ks_interval,N_dv_froxel};for(int i=0;i<5;i++)__sync_fetch_and_add(next+8+i,(size_t)v[i]);}_exit(0);}
 for(pid_t q:kids){int st;waitpid(q,&st,0);if(st){fprintf(stderr,"worker failed %d\n",st);return 3;}}
 FILE*w=fopen(v[7],"wb");fwrite(out,20,N,w);fclose(w);fprintf(stderr,"%zu rays %d phases; a ray: noise %.1f gas %.1f stars %.1f steps %.1f light %.1f; %.1f s\n",N,ph,next[8]/(double)N/ph,next[9]/(double)N/ph,next[10]/(double)N/ph,next[11]/(double)N/ph,next[12]/(double)N/ph,std::chrono::duration<double>(std::chrono::steady_clock::now()-t0).count());return 0;}
