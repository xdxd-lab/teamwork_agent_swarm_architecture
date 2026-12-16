#import <Foundation/Foundation.h>
#import <Metal/Metal.h>
#include <cmath>
#include <cstdio>
#include <chrono>
#include <vector>
#include <fstream>
#include <sstream>
#include <string>
using namespace std;
int main(int argc,char **argv){@autoreleasepool{

 id<MTLDevice> dev=MTLCreateSystemDefaultDevice();if(!dev||!dev.supportsRaytracing){puts("GPU ray tracing unavailable");return 2;}
 id<MTLCommandQueue> queue=[dev newCommandQueue];
 NSError *err=nil; NSString *src=[NSString stringWithContentsOfFile:@"src/occlusion.metal" encoding:NSUTF8StringEncoding error:&err];
 id<MTLLibrary> lib=[dev newLibraryWithSource:src options:nil error:&err];if(!lib){NSLog(@"%@",err);return 3;}
 id<MTLComputePipelineState> pipe=[dev newComputePipelineStateWithFunction:[lib newFunctionWithName:@"contact"] error:&err];
 if(!pipe){NSLog(@"%@",err);return 4;}
 // An optional directory bakes only the alternate PM mesh.
 const string dir=argc>1 ? string(argv[1])+"/" : "work/lighting/";
 for(int index=0;index<(argc>1?1:5);index++){@autoreleasepool{
  ifstream in(dir+to_string(index)+".mesh",ios::binary);uint32_t nv,nt;in.read((char*)&nv,4);in.read((char*)&nt,4);if(!in)return 9;
  auto buf=[&](size_t n){id<MTLBuffer> b=[dev newBufferWithLength:n options:MTLResourceStorageModeShared];in.read((char*)b.contents,n);return b;};
  auto vertices=buf(nv*12), normals=buf(nv*12), faces=buf(nt*12);if(!in)return 9;
  auto geo=[MTLAccelerationStructureTriangleGeometryDescriptor descriptor];
  geo.vertexBuffer=vertices;geo.vertexStride=12;geo.vertexFormat=MTLAttributeFormatFloat3;
  geo.indexBuffer=faces;geo.indexType=MTLIndexTypeUInt32;geo.triangleCount=nt;geo.opaque=YES;
  auto desc=[MTLPrimitiveAccelerationStructureDescriptor descriptor];desc.geometryDescriptors=@[geo];
  auto sizes=[dev accelerationStructureSizesWithDescriptor:desc];
  auto accel=[dev newAccelerationStructureWithSize:sizes.accelerationStructureSize];
  auto scratch=[dev newBufferWithLength:sizes.buildScratchBufferSize options:MTLResourceStorageModePrivate];
  auto cm=[queue commandBuffer];auto builder=[cm accelerationStructureCommandEncoder];
  [builder buildAccelerationStructure:accel descriptor:desc scratchBuffer:scratch scratchBufferOffset:0];[builder endEncoding];[cm commit];[cm waitUntilCompleted];
  if(cm.error){NSLog(@"%@",cm.error);return 5;}
  printf("mesh %d, %d triangles\n",index,nt);fflush(stdout);
  auto output=[dev newBufferWithLength:nv*4 options:MTLResourceStorageModeShared];
  auto cmd=[queue commandBuffer];auto enc=[cmd computeCommandEncoder];
  [enc setComputePipelineState:pipe];[enc setAccelerationStructure:accel atBufferIndex:0];
  [enc setBuffer:vertices offset:0 atIndex:1];[enc setBuffer:normals offset:0 atIndex:2];[enc setBuffer:output offset:0 atIndex:3];
  [enc dispatchThreads:MTLSizeMake(nv,1,1) threadsPerThreadgroup:MTLSizeMake(128,1,1)];[enc endEncoding];[cmd commit];[cmd waitUntilCompleted];
  if(cmd.error){NSLog(@"%@",cmd.error);return 6;}
  ofstream out(dir+to_string(index)+".ao",ios::binary);out.write((char*)output.contents,nv*4);if(!out)return 7;
 }}
}return 0;}
