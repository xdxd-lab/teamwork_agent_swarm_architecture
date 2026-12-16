// Resolve motion using independent sub-frame renders in approximate linear light.
// The accumulator is owned by the active camera. Read back one image at a time.
#include <cstddef>
#include <cmath>
#include <cstdint>
extern "C" void expose(float* __restrict sum, uint8_t* __restrict rgb, size_t n,
                       int index, int total){
    if(index==0){
        for(size_t j=0;j<n;j++){
            const float c=rgb[j]; sum[j]=c*c;
        }
    }else if(index+1<total){
        for(size_t j=0;j<n;j++){
            const float c=rgb[j]; sum[j]+=c*c;
        }
    }else{
        const float f=1.0f/total;
        for(size_t j=0;j<n;j++){
            const float c=rgb[j];
            rgb[j]=static_cast<uint8_t>(std::sqrt((sum[j]+c*c)*f)+0.5f);
        }
    }
}
