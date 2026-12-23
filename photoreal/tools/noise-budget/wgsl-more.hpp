// Overloads the detector, display and meter shaders need beyond transport-split/rt.hpp.
#pragma once
#include "../transport-split/rt.hpp"
static inline int2 mk2i(float2 a){return __builtin_convertvector(a,int2);}static inline int2 mk2i(int2 a){return a;}
static inline uint2 mk2u(float2 a){return __builtin_convertvector(a,uint2);}static inline uint2 mk2u(int2 a){return __builtin_convertvector(a,uint2);}static inline uint2 mk2u(uint2 a){return a;}
namespace w{
static inline float3 pow(float3 a,float3 b){return float3{pow(a.x,b.x),pow(a.y,b.y),pow(a.z,b.z)};}
static inline float degrees(float x){return x*57.29577951f;}
static inline bool any(uint2 a){return a.x||a.y;}static inline bool all(uint2 a){return a.x&&a.y;}
static inline uint atomicLoad(uint*p){return *p;}static inline void atomicStore(uint*p,uint x){*p=x;}static inline uint atomicExchange(uint*p,uint x){uint o=*p;*p=x;return o;}
template<class T,class...A>static inline Arr<T,1+sizeof...(A)> array(T a,A...b){return Arr<T,1+sizeof...(A)>(a,b...);}
}
static std::vector<char> slurp(const std::string&n){FILE*f=fopen(n.c_str(),"rb");if(!f){fprintf(stderr,"missing %s\n",n.c_str());exit(1);}fseek(f,0,2);size_t s=ftell(f);rewind(f);std::vector<char>b(s);if(fread(b.data(),1,s,f)!=s)exit(1);fclose(f);return b;}
