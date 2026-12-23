// The light meter on the CPU (auto-exposure-hist.wgsl). meter <capture prefix> <optical.f32 w*h*4> : prints the eight state words.
#include "wgsl-more.hpp"
#include "build/meter.gen.hpp"
using namespace w;
int main(int c,char**v){std::string p=v[1];auto o=slurp(p+".0.obs"),a=slurp(p+".ae"),q=slurp(v[2]);memcpy(&obs,o.data(),std::min(sizeof obs,o.size()));memcpy(&u_ae,a.data(),sizeof u_ae);
 static uint H[192];static float S[16];hist_bins=H;auto_exp_state=S;S[0]=S[1]=1;S[2]=.24f;float4*f=(float4*)aligned_alloc(16,q.size());memcpy(f,q.data(),q.size());uint W=obs.screen_cfg.x,Y=obs.screen_cfg.y;
 for(uint y=0;y*4+1<Y;y++)for(uint x=0;x*4+1<W;x++){float3 e{0,0,0};for(uint j=0;j<4;j++)for(uint i=0;i<4;i++){float4 t=f[std::min(y*4+j,Y-1)*W+std::min(x*4+i,W-1)];e+=float3{std::max(t.x,0.f),std::max(t.y,0.f),std::max(t.z,0.f)};}meter_block(e/16.f,uint2{x,y});}
 publish_bins(0,1);for(int t=63;t>=0;t--)adapt_auto_exposure(t);for(int i=0;i<8;i++)printf("%.9g ",S[i]);puts("");}
