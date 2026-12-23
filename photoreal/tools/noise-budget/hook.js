// Buffers and textures readable; bind groups remember their contents; named compute passes can be skipped.
{const D=GPUDevice.prototype,cb=D.createBuffer,ct=D.createTexture,cg=D.createBindGroup,cv=GPUTexture.prototype.createView,E=new WeakMap()
D.createBuffer=function(x){return cb.call(this,x.usage&3?x:{...x,usage:x.usage|12})}
D.createTexture=function(x){return ct.call(this,{...x,usage:x.usage|3})}
GPUTexture.prototype.createView=function(x){const w=cv.call(this,x);w.__tex=this;return w}
D.createBindGroup=function(x){const g=cg.call(this,x);g.__e=new Map([...x.entries].map(e=>[e.binding,e.resource]));return g}
const cp=D.createComputePipeline,cpa=D.createComputePipelineAsync
D.createComputePipeline=function(x){const p=cp.call(this,x);E.set(p,x.compute.entryPoint);return p}
D.createComputePipelineAsync=async function(x){const p=await cpa.call(this,x);E.set(p,x.compute.entryPoint);return p}
const P=GPUComputePassEncoder.prototype,sp=P.setPipeline,dw=P.dispatchWorkgroups,di=P.dispatchWorkgroupsIndirect;window.__skip=new Set()
P.setPipeline=function(p){this.__p=E.get(p);return sp.call(this,p)}
P.dispatchWorkgroups=function(...a){if(!window.__skip.has(this.__p))return dw.apply(this,a)}
P.dispatchWorkgroupsIndirect=function(...a){if(!window.__skip.has(this.__p))return di.apply(this,a)}}
