#import <Foundation/Foundation.h>
#import <Metal/Metal.h>
#import <MetalPerformanceShaders/MetalPerformanceShaders.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <algorithm>
using namespace std;
namespace studio{
id<MTLDevice> device;
id<MTLCommandQueue> queue;
id<MTLRenderPipelineState> mainP,mirrorP,shadowP;
id<MTLDepthStencilState> depthState;
id<MTLComputePipelineState> shrinkP,postP;
id<MTLTexture> target,rt,depth,mirror,mirrorDepth,shadowMap,blurb,blur,output,down;
MPSImageGaussianBlur *filter,*filter2;
id<MTLBuffer> geo,idx,poses,cam;
int W,H,rv,S;
struct Batch{unsigned start,indices,base,objects;};
id<MTLTexture> tex(int w,int h,MTLPixelFormat fmt,MTLTextureUsage usage,bool shared=false,int smp=1){
 auto d=[MTLTextureDescriptor texture2DDescriptorWithPixelFormat:fmt width:w height:h mipmapped:NO];
 d.storageMode=shared?MTLStorageModeShared:MTLStorageModePrivate;d.usage=usage;
 if(smp>1){d.textureType=MTLTextureType2DMultisample; d.sampleCount=smp;}
 return [device newTextureWithDescriptor:d];
}
void dispatch(id<MTLCommandBuffer> cmd,id<MTLComputePipelineState> pp,id<MTLTexture> a,id<MTLTexture>b,id<MTLTexture>d,id<MTLTexture>e,id<MTLTexture>f, int width,int height){
 auto enc=[cmd computeCommandEncoder];[enc setComputePipelineState:pp];
 [enc setTexture:a atIndex:0];[enc setTexture:b atIndex:1];[enc setTexture:d atIndex:2];[enc setTexture:e atIndex:3];[enc setTexture:f atIndex:4];
 [enc setBuffer:cam offset:0 atIndex:0];[enc dispatchThreads:MTLSizeMake(width,height,1) threadsPerThreadgroup:MTLSizeMake(16,16,1)];[enc endEncoding];
}
}
using namespace studio;
extern "C" int prepare(int w,int h,int samples,void *v,int nv,void *i,int ni){@autoreleasepool{
 W=w;H=h;S=samples;
 device=MTLCreateSystemDefaultDevice();if(!device){fprintf(stderr,"Metal unavailable\n");return 2;}
 fprintf(stderr,"Metal / %s : %dx%d (%d samples)\n",device.name.UTF8String,W,H,S);
 queue=[device newCommandQueue];
 NSError *err=nil;
 NSString *src=[NSString stringWithContentsOfFile:@"src/Aisle.metal" encoding:NSUTF8StringEncoding error:&err];
 id<MTLLibrary> lib=[device newLibraryWithSource:src options:nil error:&err];if(!lib){NSLog(@"%@",err);return 3;}
 auto build=[&](NSString *frag,int count){
  auto p=[[MTLRenderPipelineDescriptor alloc]init];p.vertexFunction=[lib newFunctionWithName:@"vert"];
  if(frag){p.fragmentFunction=[lib newFunctionWithName:frag];p.colorAttachments[0].pixelFormat=MTLPixelFormatRGBA16Float;}
  p.depthAttachmentPixelFormat=MTLPixelFormatDepth32Float;p.rasterSampleCount=count;
  NSError *e=nil;auto obj=[device newRenderPipelineStateWithDescriptor:p error:&e];if(!obj)NSLog(@"%@",e);return obj;
 };
 mainP=build(@"shade",S);mirrorP=build(@"shade",1);shadowP=build(nil,1);
 if(!mainP||!mirrorP||!shadowP)return 4;
 shrinkP=[device newComputePipelineStateWithFunction:[lib newFunctionWithName:@"shrink"] error:&err];if(!shrinkP){NSLog(@"%@",err);return 5;}
 postP=[device newComputePipelineStateWithFunction:[lib newFunctionWithName:@"grade"] error:&err];if(!postP){NSLog(@"%@",err);return 6;}
 auto z=[[MTLDepthStencilDescriptor alloc]init];z.depthCompareFunction=MTLCompareFunctionLess;z.depthWriteEnabled=YES;depthState=[device newDepthStencilStateWithDescriptor:z];
 auto dp=MTLPixelFormatDepth32Float;auto ct=MTLPixelFormatRGBA16Float;
 MTLTextureUsage usage=MTLTextureUsageShaderRead|MTLTextureUsageRenderTarget;
 MTLTextureUsage rw=MTLTextureUsageShaderRead|MTLTextureUsageShaderWrite;
 target=tex(W,H,ct,usage);if(S>1)rt=tex(W,H,ct,MTLTextureUsageRenderTarget,false,S);
 depth=tex(W,H,dp,MTLTextureUsageRenderTarget,false,S);
 mirror=tex(W/2,H/2,ct,usage);mirrorDepth=tex(W/2,H/2,dp,MTLTextureUsageRenderTarget);
 shadowMap=tex(2048,2048,dp,usage);
 blur=tex(W/4,H/4,ct,rw);blurb=tex(W/4,H/4,ct,rw);down=tex(W/4,H/4,ct,rw);
 filter=[[MPSImageGaussianBlur alloc]initWithDevice:device sigma:max(1.f,W/830.f)];filter.edgeMode=MPSImageEdgeModeClamp;
 filter2=[[MPSImageGaussianBlur alloc]initWithDevice:device sigma:max(2.f,W/224.f)];filter2.edgeMode=MPSImageEdgeModeClamp;
 output=tex(W,H,MTLPixelFormatRGBA8Unorm,MTLTextureUsageShaderWrite,true);
 geo=[device newBufferWithBytes:v length:nv options:MTLResourceStorageModeShared];
 idx=[device newBufferWithBytes:i length:ni options:MTLResourceStorageModeShared];
 poses=[device newBufferWithLength:160*32768 options:MTLResourceStorageModeShared];
 cam=[device newBufferWithLength:1024 options:MTLResourceStorageModeShared];
 return !output||!geo||!idx||!poses||!cam||!target||!shadowMap||!depth||!mirror;
}}
extern "C" int frame(void *camera,int cs,void *pos,int ps,Batch *b,int nb,void *dest){@autoreleasepool{
 if(ps>poses.length||cs>cam.length)return 7;
 memcpy(cam.contents,camera,cs);memcpy(poses.contents,pos,ps);
 auto cmd=[queue commandBuffer];
 for(int pass=2;pass>=0;pass--){
  auto d=[MTLRenderPassDescriptor renderPassDescriptor];
  if(pass!=2){
   auto ct=d.colorAttachments[0];
   ct.texture=pass?mirror:(S>1?rt:target);ct.clearColor=MTLClearColorMake(.018,.038,.07,1.);ct.loadAction=MTLLoadActionClear;
   if(!pass&&S>1){ct.resolveTexture=target;ct.storeAction=MTLStoreActionMultisampleResolve;}
   else ct.storeAction=MTLStoreActionStore;
  }
  auto z=d.depthAttachment;z.texture=pass==2?shadowMap:(pass?mirrorDepth:depth);z.loadAction=MTLLoadActionClear;z.clearDepth=1;
  z.storeAction=pass==2?MTLStoreActionStore:MTLStoreActionDontCare;
  auto r=[cmd renderCommandEncoderWithDescriptor:d];
  [r setRenderPipelineState:(pass==2?shadowP:pass?mirrorP:mainP)];
  [r setDepthStencilState:depthState];
  [r setVertexBuffer:geo offset:0 atIndex:0];[r setVertexBuffer:poses offset:0 atIndex:1];[r setVertexBuffer:cam offset:0 atIndex:2];[r setVertexBytes:&pass length:4 atIndex:3];
  if(pass!=2){
   [r setFragmentBuffer:cam offset:0 atIndex:0];[r setFragmentTexture:shadowMap atIndex:0];if(!pass)[r setFragmentTexture:mirror atIndex:1];else [r setFragmentTexture:target atIndex:1];
   [r setFragmentBytes:&pass length:4 atIndex:1];
  }else [r setDepthBias:.00021 slopeScale:1.2 clamp:.001];
  for(int n=0;n<nb;n++){
   auto e=b[n];if((pass>0&&e.objects&0x100000)||(pass==2&&e.objects&0x200000))continue;
   [r drawIndexedPrimitives:MTLPrimitiveTypeTriangle indexCount:e.indices indexType:MTLIndexTypeUInt32 indexBuffer:idx indexBufferOffset:e.start*4 instanceCount:e.objects&0xffff baseVertex:0 baseInstance:e.base];
  }
  [r endEncoding];
 }
 dispatch(cmd,shrinkP,target,down,nil,nil,nil,W/4,H/4);
 [filter encodeToCommandBuffer:cmd sourceTexture:down destinationTexture:blur];
 [filter2 encodeToCommandBuffer:cmd sourceTexture:blur destinationTexture:blurb];
 dispatch(cmd,postP,target,blur,blurb,down,output,W,H);
 [cmd commit];[cmd waitUntilCompleted];if(cmd.error){NSLog(@"%@",cmd.error);return 8;}
 [output getBytes:dest bytesPerRow:W*4 fromRegion:MTLRegionMake2D(0,0,W,H) mipmapLevel:0];
 return 0;
}}
