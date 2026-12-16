#include <metal_stdlib>
using namespace metal;
struct View{float4x4 vp, light;float4 eye, focus, alert,feet[8],halo[4];};
struct Instance{float4x4 m; float4 meta,color,extra;};
struct V{packed_float3 p;packed_float3 n;float mat;float ao;};
struct Flow{float4 clip [[position]];float3 w,normal,obj;float ambient;float4 meta [[flat]];float4 color [[flat]];float4 extra [[flat]];};
vertex Flow vert(uint vid [[vertex_id]],uint ii [[instance_id]],device const V* v [[buffer(0)]],device const Instance* ins [[buffer(1)]],constant View &cam [[buffer(2)]],constant int&pass [[buffer(3)]]){
 V g=v[vid];Instance it=ins[ii]; Flow o;
 if(it.meta.x==19.f){
  float a=cam.eye.w*(3.57f+.43f*sin(it.meta.w))+it.meta.w;
  float2x2 rot=float2x2(float2(cos(a),sin(a)),float2(-sin(a),cos(a)));
  float3 pos=g.p, norm=g.n;
  pos.xy=rot*pos.xy;norm.xy=rot*norm.xy;g.p=pos;g.n=norm;
 }
 float4 p=it.m*float4(g.p,1);
 float3x3 M=float3x3(it.m[0].xyz,it.m[1].xyz,it.m[2].xyz);
 float3 n=M*(float3(g.n)/max(float3(1e-10),float3(dot(M[0],M[0]),dot(M[1],M[1]),dot(M[2],M[2]))));
 o.ambient=g.ao;o.normal=normalize(n);o.w=p.xyz;o.obj=g.p;
 o.meta=it.meta;if(g.mat>=0)o.meta.x=g.mat;o.color=it.color;o.extra=it.extra;
 // Episode 02 accessory finishes use the shell shading and self-shadowing.
 if(g.mat==30.f){o.meta.x=0.f;o.color.rgb=float3(1.,.964,.933);}
 if(g.mat==31.f){o.meta.x=0.f;o.color.rgb=mix(float3(1.,.514,.47),float3(.99,.209,.31),smoothstep(.72,1.22,g.p.y));}
 if(g.mat==32.f){o.meta.x=0.f;o.color.rgb=float3(.56,.081,.142);}
 if(pass==1)p.y=-p.y;
 o.clip=pass==2?cam.light*p:cam.vp*p;
 return o;
}
float sd(float2 p, float2 b, float r) {
 float2 d=abs(p)-b+r;
 return min(max(d.x,d.y),0.f)+length(max(d,float2(0)))-r;
}
float mark(float2 p, float2 b,float r) {return 1.-smoothstep(-.003,.003,sd(p,b,r));}
uint hash(uint n){n=(n^(n>>16u))*0x7feb352du;n=(n^(n>>15u))*0x846ca68bu;return n^(n>>16u);}
float rnd(thread uint &seed){seed=hash(seed);return float(seed)*(1./4294967296.);}
float3x3 orient(float y,float p){
 float sy=sin(y),cy=cos(y),sp=sin(p),cp=cos(p);
 return float3x3(float3(cy,0,-sy),float3(sy*sp,cp,cy*sp),float3(sy*cp,-sp,cy*cp));
}
float3 spec(float3 n,float3 l,float3 v,float rough,float3 f0) {
 float3 h=normalize(v+l);
 float nv=saturate(dot(n,v)),nl=saturate(dot(n,l)),nh=saturate(dot(n,h)),hv=saturate(dot(h,v));
 float aa=rough*rough*rough*rough;
 float d=nh*nh*(aa-1.)+1.;
 float k=(rough+1.)*(rough+1.)/8.;
 float3 F=f0+(1.-f0)*pow(1.-hv,5.f);
 return F*aa/(3.14159265*d*d*4*(nv*(1-k)+k)*(nl*(1-k)+k)+1e-5)*nl;
}
float3 environment(float3 r, float rough) {
 float3 c=mix(float3(.095,.115,.23),float3(.47,.68,1.),smoothstep(-.27,.84,r.y));
 float z=max(.06,r.z);
 float2 p=r.xy/z;
 float edge=.015+rough*rough*.7;
 float top=1.-smoothstep(-edge,edge,sd(float2(p.x+.24,p.y-.72-.16*p.x),float2(.75,.09),.055));
 float stripe=1.-smoothstep(-edge,edge,sd(float2(p.x+.94+.23*p.y,p.y-.32),float2(.08,.69),.05));
 float sec=1.-smoothstep(-edge,edge,sd(float2(p.x-.94,p.y+.16),float2(.16,.62),.08));
 c+=float3(.77,.92,1.)*(top*.72+stripe)*4.+float3(1.,.67,.47)*sec*2.6;
 c+=float3(.36,.68,1.)*2.5*pow(saturate(dot(r,normalize(float3(-.9,.32,-.55)))),6.f);
 c+=float3(.65,.52,1.)*3.6*pow(saturate(dot(r,normalize(float3(.87,.67,-.7)))),8.f);
 return c;
}
float lbar(float x,float w,float edge){return 1.-smoothstep(w,w+edge,abs(x));}
float pulses(float d,float w,float vel){return pow(saturate(cos(d*w-vel)),20.f);}
float cast(depth2d<float> sh,float3 q,float bias){
 constexpr sampler cs(coord::normalized, address::clamp_to_edge, filter::linear,compare_func::less_equal);
 float2 uv=q.xy*float2(.5,-.5)+.5;
 if(any(uv<0)||any(uv>1)||q.z<0||q.z>1)return 1;
 float lit=0;
 for(int j=0;j<4;j++){
  float a=1.57*j+.63;float2 du=float2(cos(a),sin(a));
  lit+=sh.sample_compare(cs,uv+du*.00054,q.z-bias);
 }
 return lit*.25;
}
float3 status(float3 a,float3 b,float2 q,float k,float t){
 float2 d=fract(q)-.5;
 float g=hash(uint(1e5+floor(q.y)*83+floor(q.x)*7+k*919))*(1./4294967296.);
 float L=1.-smoothstep(.092,.132,length(d));
 float on=.07+step(.38,cos(t*(6*g+1)+g*520))*.93;
 return mix(a,b,step(.74,g))*(L*on*3.2+.079*on*exp(-13*dot(d,d)));
}
float3 fcolor(float3 w,float3 n,float3 view,float3 refl,float t,float3 accent,constant View &cam,float shade){
 float2 p=w.xz;
 float2 tile=abs(fract(p*float2(.52,.66)+.5)-.5);
 float width=clamp(length(fwidth(p)),.001,.1);
 float gap=(1-smoothstep(.001,.003+width*.5,min(tile.x,tile.y)));
 float hair=(1-smoothstep(.0002,.0016+width*.6,abs(min(tile.x,tile.y)-.005)));
 float3 base=float3(.043,.078,.12);
 float band=abs(p.x);
 float center=saturate(1.-band*.17);
 float3 c=base*(.32+.68*shade)*(1+center*.6);
 float specA=.14+.37*pow(1.-saturate(view.y),2.f);
 float3 bright=float3(.04,.59,.91);
 c+=refl*specA*float3(.72,.86,.91);
 c=c*(1-gap*.68)+hair*.041;
 c+=float3(.01,.036,.05)*step(3.35,band);
 float lane=abs(band-3.45);
 c+=lbar(lane,.017,width)*bright*1.68;
 c+=lbar(lane-.085,.006,width)*bright*.39;
 float d=fract(p.y*.32+.3)-.5;
 c+=lbar(d,.036,width*.36)*lbar(lane,.037,width)*bright*1.6;
 c+=bright*exp(-12.*lane)*(.09+.55*pulses(p.y,1.2,t*3.5));
 float inner=band-1.96;
 c+=lbar(inner,.009,width)*float3(.33,.68,.78)*.38;
 float u=fract(p.y*1.31)-.5;
 c+=lbar(inner-.11,.075,width)*lbar(u,.009,width)*bright*.45;
 for(int j=0;j<8;j++){
  float4 f=cam.feet[j];
  float2 dd=(p-f.xy);
  c*=1.-f.w*(.57*exp(-dot(dd,dd)*3.6/f.z)+.27*exp(-dot(dd,dd)*.97/f.z));
 }
 for(int j=0;j<4;j++){
  float4 r=cam.halo[j];
  float dist=length(p-r.xy);
  float3 co=j==0?float3(.12,.96,.72):j==1?float3(.34,.4,.98):j==2?float3(1.,.45,.1):float3(.9,.25,.65);
  c+=r.w*co*(lbar(dist-r.z,.015,width)*2.+exp(-abs(dist-r.z)*17)*.81+.18*exp(-dist*1.1));
 }
 return c;
}
fragment float4 shade(Flow v [[stage_in]],constant View &cam [[buffer(0)]],constant int&pass [[buffer(1)]],depth2d<float> sh [[texture(0)]],texture2d<float> mirror [[texture(1)]]){
 float3 w=v.w,n=normalize(v.normal),obj=v.obj;
 float3 eye=cam.eye.xyz;if(pass==1)eye.y=-eye.y;
 float3 delta=eye-w;float dist=length(delta);float3 view=delta/dist;
 if(dot(n,view)<0)n=-n;
 int m=int(v.meta.x+.5); int role=int(v.meta.y+.5);
 float t=cam.eye.w, k=v.meta.w;
 float3 accent=v.color.rgb, base=accent;float metal=.5,rough=.37;
 float3 L=normalize(float3(-.56,1,.48)),L2=normalize(float3(.74,.45,.64)),L3=normalize(float3(.5,.63,-.81));
 float3 q=(cam.light*float4(w,1)).xyz;
 float sha=(m>=9&&m!=10)?1.:cast(sh,q,.00042);
 float3 color=0;
 if(m<9){
  float3 second=role==0?float3(.023,.202,.187):role==1?float3(.055,.065,.23):role==2?float3(.442,.102,.009):role==3?float3(.29,.05,.3):float3(.018,.115,.249);
  rough=.32;metal=.08;
  if(m==7){base=role==0?float3(1.,.197,.243):role==1?float3(.99,.388,.103):role==2?float3(.98,.102,.041):float3(.94,.184,.463);metal=.20;rough=.31;}
  if(m==8){base=role==0?float3(1.,.669,.163):role==1?float3(.877,.952,1.):role==2?float3(1.,.89,.66):float3(1.,.672,.225);metal=.51;rough=.24;}
  if(m==2){base=second;metal=.44;rough=.29;}
  if(m==3){base=float3(.47,.65,.76);metal=.85;rough=.21;}
  if(m==4){base=float3(.015,.024,.04);metal=.23;rough=.43;}
  if(m==5){base=float3(.006,.012,.029);metal=.07;rough=.26;}
  float3 f0=mix(float3(.043),base,metal);
  float fres=pow(1.-saturate(dot(n,view)),4.f);
  float3 ref=reflect(-view,n);
  color=base*(1.-metal)*(.29+.21*n.y+1.0*saturate(dot(L,n))*sha+.44*saturate(dot(L2,n))*float3(.94,.87,1.)+.23*saturate(-n.y)*float3(.4,.77,.93));
  color+=spec(n,L,view,rough+.14,f0)*sha*.93+spec(n,L2,view,rough+.1,f0)*.41+spec(n,L3,view,rough+.05,f0)*.75;
  color+=environment(ref,rough)*(f0+(1.-f0)*fres)*(m==5?.31:.72);
  float rim=saturate(dot(n,normalize(float3(-.55,.4,-.76))));
  color+=fres*(.47*float3(.23,.79,1.1)*rim+.26*accent+.09);
  color*=(.73+.27*sha)*(.18+.82*pow(saturate(v.ambient),1.64f));
  color*=mix(.5,1.,smoothstep(.0,.23,w.y));
  float lift=abs(k);
  float3 holo=mix(float3(.25,.82,1.),accent,.56);
  float side=sign(k);
  color+=lift*holo*(.119+.53*fres)*pow(max(0.,dot(n,normalize(float3(side,.15,.44)))),1.4f)*(.75+.25*sin(8.*t+17.*w.y));
  color+=holo*.044*fres*saturate(dot(n,L3));
  if(m==5){
   float3 r=reflect(-view,n);
   float gl=pow(saturate(dot(r,normalize(float3(side*1.45,.4,.34)))),10.);
   color+=holo*lift*gl*(.075+.09*smoothstep(.33,.63,cos(w.y*82.+w.x*6.1+t*1.2)));
  }
  if(m==1||m==6)color+=1.05*(m==6?float3(.12,1.,.81):accent)+.18;
  if(m==5){
   float2 q=obj.xy;q.x-=v.extra.x*.075;q.y-=.026+v.extra.w*.048;
   float2 d=float2(abs(q.x)-.293,q.y-.036);
   float3 ec=mix(accent,float3(1),.31);
   float bl=v.extra.y;
   float inside=mark(d,float2(.063,.016+bl*.112),.016+bl*.045);
   int mode=int(v.meta.z+.5);
   bool sweet=role==0&&(mode==5||mode==6);
   if(sweet)mode-=5;
   if(mode==1){
    float2 d2=float2(d.x,d.y+.037);
    inside=(1.-smoothstep(.021,.03,abs(length(d2)-.09)))*smoothstep(-.03,.0,d2.y);
   }else if(mode==2){
    inside=(1.-smoothstep(.018,.026,abs(abs(d.y)+.79*d.x-.031)))*(1.-smoothstep(.077,.085,abs(d.x)));
    ec=float3(1.,.38,.15);
   }else if(mode==4){
    // Pinched eyes (> <). abs(q.x) mirrors the right eye across the face.
    float2 vEye=float2(d.x+.066,abs(d.y-.014));
    float2 arm=float2(.128,.096);
    float distEye=length(vEye-arm*saturate(dot(vEye,arm)/dot(arm,arm)));
    inside=1.-smoothstep(.020,.028,distEye);
    ec=float3(1.,.38,.15);
   }else if(mode==3){
    inside=mark(d,float2(.08,.016+bl*.047),.025);
   }
   float2 d3=q;d3.y+=.12;
   float smile=abs(length(d3-float2(0,(mode==2||mode==4)?-.146:.065))-.113);
   float mouth=(1.-smoothstep(.012,.020,smile))*(1.-smoothstep(.067,.078,abs(d3.x)))*(1.-smoothstep(.06,.087,abs(d3.y+.043)));
   if(role==1)mouth=mark(d3+float2(0,.038),float2(.078,.014),.014);
   if(v.extra.z>.1)mouth=mark(d3+float2(0,.04),float2(.079,.014+v.extra.z*.059),.031);
   if(sweet){
    // Retain upturned mouth corners as the PM opens her mouth.
    float op=smoothstep(.025,.96,v.extra.z);
    float u=d3.x/(.077+.012*op);
    float bow=.024*min(u*u,1.);
    float y=(d3.y+.047+.012*op-bow)/(.016+.046*op);
    mouth=1.-smoothstep(.88,1.12,length(float2(u,y)));
   }
   color+=ec*(inside*2.28+mouth*1.27+.114*exp(-25.*dot(d,d)));
   float blush=mark(float2(abs(q.x)-.454,q.y+.137),float2(.075,.024),.022);
   if(role==0)color+=float3(1.21,.145,.22)*blush;
   if(role==2)color+=ec*.8*mark(float2(abs(q.x)-.455,q.y+.127),float2(.036,.018),.015);
   color*=.986+.014*cos(q.y*504.);
   float gl=.007*pow(saturate(cos(13*q.y+q.x*1.5-t*.91)),7.f);
   color+=gl*ec;
  }
 }else if(m==10){
  constexpr sampler s(coord::normalized, address::clamp_to_edge,filter::linear);
  float2 uv=v.clip.xy/cam.focus.xy;
  float2 r=float2(1.,2.)/cam.focus.xy;
  float3 refl=mirror.sample(s,uv).rgb*.4;
  for(int j=0;j<4;j++){float a=j*1.57+.35;refl+=.15*mirror.sample(s,uv+r*float2(cos(a),sin(a))*4.2).rgb;}
  color=fcolor(w,n,view,refl,t,accent,cam,sha);
 }else{
  float3 ref=reflect(-view,n);
  float fres=pow(1.-saturate(dot(n,view)),4.f);
  float sheen=.6+.4*sin(w.z*1.6+.3);
  float exposure=1.+.22*cos(w.z*1.35);
  color=base*(.33+.46*saturate(n.y)+.42*saturate(dot(L,n))+.21*saturate(dot(n,L2)))*exposure;
  color+=fres*(.07+.19*sheen)*float3(.24,.53,.73)*v.extra.x;
  color+=environment(ref,.34)*.022*v.extra.x;
  if(m==11){color=accent*v.color.a*(.95+.05*sin(7*t+w.z));}
  if(m==12){
   float2 p=obj.xy*float2(1.,1.);
   float light=saturate(.22+p.y*.2);
   float bands=1.-smoothstep(.29,.49,abs(fract((p.y+.5)*17)-.5));
   float grid=step(.13,abs(fract((p.x+.5)*14)-.5));
   color*=.55+.34*light+.21*bands*grid;
   float2 uv=(p+.5)*float2(10,17);
   float2 j=fract(uv)-.5;
   float shape=lbar(j.x,.401,.013)*lbar(j.y,.373,.017);
   float aa=clamp(length(fwidth(p)),.001,.12);
   color+=float3(.011,.025,.037)*shape;
   color*=1-.52*(1-smoothstep(.007,.022+aa,abs(j.y+.325)));
   color+=status(float3(.13,.96,.68),float3(.95,.46,.14),uv+float2(.22,-.13),k,t)*step(.2,p.x);
   color+=status(float3(.02,.45,.78),float3(.49,.73,.81),uv+float2(.24,.18),k*.54,t)*step(p.x,-.37)*.62;
   color+=float3(.024,.09,.145)*lbar(p.x-.12,.009,aa);
   color+=float3(.008,.031,.06)*(1-smoothstep(.016,.055,abs(j.y-.195)))*step(p.x,.04);
  }
  if(m==13){color=base*(.34+.07*sin(t*9.+k)+2.7*pulses(w.z,1.1,3.7*t+k));}
  if(m==16 || m==17 || m==18){
   float2 p=obj.xy;
   if(m==16){
    float r=length(p);float ang=atan2(p.y,p.x);
    float blade=.5+.5*sin(ang*9.+12.*r+t*(21.+2.*sin(k))+.36*k);
    color=float3(.012,.028,.051)+float3(.027,.069,.116)*smoothstep(.01,.76,blade);
    color*=.32+.68*smoothstep(.13,.15,r)*(1.-smoothstep(.394,.41,r));
    color+=.42*lbar(r-.405,.003,.011)*float3(.21,.57,.79);
    color+=.68*lbar(r-.138,.007,.006)*float3(.14,.78,.86);
    color+=float3(.055,.076,.105)*(1.-smoothstep(.085,.119,r));
    color+=.08*lbar(r-.458,.005,.012);
    color+=float3(.25,.32,.41)*(1.-smoothstep(.013,.023,length(abs(p)-.432)));
   }else if(m==17){
    color=float3(.004,.016,.033);
    float amp=.17*sin(10*p.x+t*3+k)+.049*sin(28*p.x+t*5.)+.058*sin(p.x*47.-t*8.1);
    color+=accent*(lbar(amp-p.y,.004,.021)*1.09+.134*step(p.y,amp))*.98;
    color+=accent*(1.-smoothstep(.0,.016,min(abs(fract(p.x*16.)-.5),abs(fract(p.y*7.)-.5))))*.12;
    color+=accent*status(accent,accent,float2((p.x+.5)*12.,(p.y+.5)*5.),k,t)*step(.33,p.y);
   }else{
    color=float3(.01,.02,.04);
    float2 loc=(p+.5)*float2(30,2);
    float2 grid=abs(fract(loc)-.5);
    float on=step(.18,fract(sin(floor(loc.x)*23.1+k+floor(loc.y)*13.4)*461.));
    color+=accent*lbar(grid.x,.23,.06)*lbar(grid.y,.25,.08)*on*1.34;
   }
  }
  if(m==19){
   color+=spec(n,L2,view,.42,float3(.22,.27,.34))*.75;
   color+=float3(.08,.17,.23)*smoothstep(.21,.307,length(obj.xy));
  }
  if(m==20){
   float2 p=obj.xy;
   float2 a=(p-float2(-.208,.004))*float2(1.47,1.);
   float2 b=float2(abs(a.x),a.y);
   float ears=step(.092,b.y)*step(abs(b.x-.156),.125-.68*(b.y-.092));
   float head=max(ears,mark(a,float2(.254,.202),.14));
   color=float3(.476,.628,.672);
   color=mix(color,float3(.053,.187,.24),head);
   float eyes=mark(b-float2(.105,.034),float2(.022,.05),.019);
   float blush=mark(b-float2(.174,-.052),float2(.038,.018),.014);
   float smile=lbar(length(b-float2(.044,-.040))-.044,.009,.009)*step(b.y,-.031);
   color+=float3(.25,.97,.74)*(eyes+smile)+float3(.93,.21,.09)*blush;
   for(int j=0;j<3;j++){
    float2 d=p-float2(.099,.188-.17*j);
    float check=lbar(d.y-(abs(d.x)-.028),.014,.009)*step(-.027,d.x)*step(d.x,.055);
    float len=.098+.028*sin(k+4*j);
    color=mix(color,float3(.024,.119,.19),mark(d-float2(.185,0.),float2(len,.019),.016));
    color=mix(color,float3(.01,.273,.199),check);
   }
  }
  if(m==14){
   float2 p=obj.xy;
   float2 u=fract((p+.5)*float2(26,4))-.5;
   color+=base*(1.-smoothstep(.22,.28,length(u)))*1.23;
  }
  if(m==15){
   float2 p=obj.xy+.5;
   float mask=1.-smoothstep(.055,.08,abs(fract(p.y*18)-.5));
   float len=fract(sin(floor(p.y*18)*218.1+13.1*k)*73.);
   color+=accent*mask*step(p.x,.12+.81*len)*(.55+.45*cos(9.*p.y+t));
  }
 }
 float fog=1.-exp(-max(0.f,dist-4.4)*.026);
 float3 air=mix(float3(.018,.042,.085),float3(.045,.113,.201),saturate(w.y/8.));
 color=mix(color,air,fog);
 if(m>=10)color*=mix(float3(1.),cam.alert.rgb,cam.alert.a);
 float defocus=cam.focus.w*min(1.f,max(0.f,abs(dist-cam.focus.z)-.55)/max(.01f,dist));
 return float4(min(color,14.),defocus);
}
kernel void shrink(texture2d<float,access::sample> t [[texture(0)]],texture2d<float,access::write> o [[texture(1)]],uint2 id [[thread_position_in_grid]]){
 if(id.x>=o.get_width()||id.y>=o.get_height())return;
 constexpr sampler s(coord::pixel, address::clamp_to_edge,filter::linear);
 float2 p=float2(id*4)+1.;
 float4 c=(t.sample(s,p)+t.sample(s,p+float2(2,0))+t.sample(s,p+2.)+t.sample(s,p+float2(0,2)))*.25;
 o.write(c,id);
}
kernel void grade(texture2d<float,access::read> t [[texture(0)]],texture2d<float,access::sample> soft [[texture(1)]],texture2d<float,access::sample> wide [[texture(2)]],texture2d<float,access::sample> down [[texture(3)]],texture2d<float,access::write> o [[texture(4)]],constant View &cam [[buffer(0)]],uint2 id [[thread_position_in_grid]]){
 if(id.x>=o.get_width()||id.y>=o.get_height())return;
 constexpr sampler s(coord::normalized,address::clamp_to_edge,filter::linear);
 float2 uv=(float2(id)+.5)/cam.focus.xy;
 float4 px=t.read(id),a=soft.sample(s,uv),b=wide.sample(s,uv);
 float f=saturate(px.a);
 float3 c=mix(px.xyz,down.sample(s,uv).rgb,saturate(f*1.6));
 c=mix(c,a.rgb,f*f*.86);
 c+=max(a.rgb-.27,0.f)*.24+max(b.rgb-.235,0.f)*.39;
 c+=b.rgb*.024;
 float2 q=uv-.5;
 c*=1.-.84*dot(q,q);
 c=max(float3(.001),c-.011)*float3(1.014,1.012,1.034);
 c=mix(c,.64+.36*(1-exp(-max(c-.64,0.f)/.36)),step(float3(.64),c));
 c=pow(saturate(c),float3(1./2.2));
 c+=.004*(float(hash(id.y*39377+id.x))/4294967296.-.5);
 o.write(float4(c,1.),id);
}
