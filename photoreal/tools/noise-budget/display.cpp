// The detector and display shaders on the CPU (sky-and-lensing.wgsl).
// display <capture prefix> <optical.f32 w*h*4> <out.f32> <state words, comma separated> <seed> <mean 0|1> [w h: size of the optical image, default the frame's]
// out: per pixel, calibrated rgb (nMgy) then display rgb (0..1, before the survey dither). mean 1: the same without detector noise.
#include "wgsl-more.hpp"
#include "build/detector.gen.hpp"
#include <thread>
using namespace w;
int main(int c,char**v){std::string p=v[1];auto o=slurp(p+".0.obs"),a=slurp(p+".cam"),s=slurp(p+".sky"),q=slurp(v[2]);
 memcpy(&obs,o.data(),std::min(sizeof obs,o.size()));memcpy(&u_cam_opt,a.data(),std::min(sizeof u_cam_opt,a.size()));memcpy(&u_sky,s.data(),std::min(sizeof u_sky,s.size()));
 static float S[16];{char*e=v[4];for(int i=0;i<8;i++){S[i]=strtof(e,&e);if(*e==',')e++;}}auto_exp_ro=S;u_cam_opt.frame+=atoi(v[5]);bool mean=atoi(v[6]);if(c>8){obs.screen_cfg.x=atoi(v[7]);obs.screen_cfg.y=atoi(v[8]);}
 telescope_flux=(float4*)aligned_alloc(16,q.size());memcpy(telescope_flux,q.data(),q.size());int W=obs.screen_cfg.x,H=obs.screen_cfg.y;std::vector<float>out((size_t)W*H*6);
 // as renderer.ts: cells are exposed once where a detector pixel covers two or more render pixels
 float pitch=u_cam_opt.sampling.x;bool cells=false;std::vector<float4>cell;uint2 size=cell_extent();uint phases=detector_phases();
 auto par=[&](int n,auto f){std::vector<std::thread>t;for(int k=0;k<4;k++)t.emplace_back([=]{for(int i=k;i<n;i+=4)f(i);});for(auto&x:t)x.join();};
 if(pitch>=2&&u_cam_opt.opt1.x<.5f&&!mean){uint x=2*(std::ceil(W/(2*pitch))+3),y=2*(std::ceil(H/(2*pitch))+3);cells=(size_t)x*y*(u_cam_opt.opt3.y>.5f?1:4)<=(size_t)W*H;}
 if(cells){cell.resize((size_t)size.x*size.y*phases);cell_output=cell.data();par(size.y,[&](int y){for(uint z=0;z<phases;z++)for(uint x=0;x<size.x;x++)expose_cells(uint3{x,(uint)y,z});});cell_input=cell.data();}
 par(H,[&](int y){for(int x=0;x<W;x++){VsOut in;in.pos=float4{x+.5f,y+.5f,0,1};float2 P{x+.5f,y+.5f};float4 f=telescope_flux[(size_t)y*W+x];float3 m{f.x,f.y,f.z},e=mean?m:cells?sampled_image(P):detector_image(P,m);
  float4 d=develop_display(in,P,f,e);float*r=&out[((size_t)y*W+x)*6];r[0]=e.x;r[1]=e.y;r[2]=e.z;r[3]=d.x;r[4]=d.y;r[5]=d.z;}});
 FILE*w=fopen(v[3],"wb");fwrite(out.data(),4,out.size(),w);fclose(w);}
