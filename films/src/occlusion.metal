#include <metal_stdlib>
#include <metal_raytracing>
using namespace metal;
using namespace raytracing;
kernel void contact(primitive_acceleration_structure accel [[buffer(0)]],
 device const packed_float3 *xyz [[buffer(1)]],
 device const packed_float3 *ns [[buffer(2)]],
 device float *shadow [[buffer(3)]],uint i [[thread_position_in_grid]]){
 float3 n=normalize(float3(ns[i]));
 float3 up=abs(n.y)>.95?float3(1,0,0):float3(0,1,0);
 float3 a=normalize(cross(up,n)),b=cross(n,a);
 ray r;r.min_distance=.0005;r.max_distance=.39;
 r.origin=float3(xyz[i])+n*.0021;
 intersector<triangle_data> ix;ix.assume_geometry_type(geometry_type::triangle);
 float hit=0.;
 for(uint j=0;j<256;j++){
  float az=j*2.39996323+.38f;
  float u=(j+.5)/256.;
  float3 dr=a*(cos(az)*sqrt(u))+b*(sin(az)*sqrt(u))+n*sqrt(1.-u);
  r.direction=dr;
  auto z=ix.intersect(r,accel);
  if(z.type!=intersection_type::none)hit+=1.-smoothstep(.0,.39,z.distance);
 }
 shadow[i]=1.-hit/256.;
}
