// A small path tracer: triangles, BVH, sun + sky + lamps, rough and glossy materials, thin air. Only for drawing the pictures of places.
#pragma once
#include <array>
#include <vector>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <algorithm>
#include <functional>
#include <string>
#include <omp.h>
using namespace std;
struct V { float x=0,y=0,z=0; V(){} V(float a):x(a),y(a),z(a){} V(float a,float b,float c):x(a),y(b),z(c){} float operator[](int i)const{return i==0?x:i==1?y:z;} };
inline V operator+(V a,V b){return{a.x+b.x,a.y+b.y,a.z+b.z};} inline V operator-(V a,V b){return{a.x-b.x,a.y-b.y,a.z-b.z};} inline V operator*(V a,V b){return{a.x*b.x,a.y*b.y,a.z*b.z};}
inline V operator*(V a,float s){return{a.x*s,a.y*s,a.z*s};} inline V operator*(float s,V a){return a*s;} inline V operator/(V a,float s){return a*(1/s);} inline V operator-(V a){return{-a.x,-a.y,-a.z};}
inline V& operator+=(V&a,V b){a=a+b;return a;} inline float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;} inline V cross(V a,V b){return{a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};}
inline float len(V a){return sqrtf(dot(a,a));} inline V norm(V a){float l=len(a);return l>0?a/l:a;} inline V mix(V a,V b,float t){return a*(1-t)+b*t;} inline float mixf(float a,float b,float t){return a+(b-a)*t;}
inline float clampf(float x,float a=0,float b=1){return x<a?a:x>b?b:x;} inline float ss(float a,float b,float x){float t=clampf((x-a)/(b-a));return t*t*(3-2*t);} inline float fr(float x){return x-floorf(x);} inline V expv(V a){return{expf(a.x),expf(a.y),expf(a.z)};}
inline uint32_t hu(uint32_t x){x^=x>>16;x*=0x7feb352d;x^=x>>15;x*=0x846ca68b;x^=x>>16;return x;}
inline float h3(int x,int y,int z,int s=0){return hu(hu(hu(hu(x)+y)+z)+s)*(1.f/4294967296.f);}
inline float ns(V p,int s=0){int X=floorf(p.x),Y=floorf(p.y),Z=floorf(p.z);float u=p.x-X,v=p.y-Y,w=p.z-Z;u=u*u*u*(u*(u*6-15)+10);v=v*v*v*(v*(v*6-15)+10);w=w*w*w*(w*(w*6-15)+10);float r=0;for(int i=0;i<8;i++)r+=h3(X+(i&1),Y+(i>>1&1),Z+(i>>2),s)*(i&1?u:1-u)*(i&2?v:1-v)*(i&4?w:1-w);return r;}
inline float fbm(V p,int o,int s=0){float r=0,a=.5,t=0;for(int i=0;i<o;i++){r+=a*ns(p,s+i);t+=a;a*=.5;p=p*2.03f+V(3.1,1.7,5.3);}return r/t;}
inline float ridge(V p,int o,int s=0){float r=0,a=.5,t=0,w=1;for(int i=0;i<o;i++){float n=1-fabsf(ns(p,s+i)*2-1);n*=n*w;w=clampf(n*1.6f);r+=a*n;t+=a;a*=.5;p=p*2.05f+V(2.3,4.1,1.9);}return r/t;}
struct Rng{uint64_t s;float operator()(){s=s*6364136223846793005ULL+1442695040888963407ULL;uint32_t x=((s>>18)^s)>>27,r=s>>59;x=(x>>r)|(x<<((-r)&31));return (x>>8)*(1.f/16777216.f);}};
enum {HULL,PLAIN,WINDOWS,GLOW,GROUND,ROCK,SOLAR,DOME,PORTAL,RUST,PAINT,PAD,CONCRETE};
struct Mat{int t;V c;float rough=.5,metal=0,k=1,lit=.5;int fr=-1;}; // k: size of panels or windows, lit: share of lit windows or strength of a glow
struct Tri{V a,e1,e2,na,nb,nc;uint16_t m;uint8_t smooth;};
struct M34{V x{1,0,0},y{0,1,0},z{0,0,1},o; V pt(V p)const{return o+x*p.x+y*p.y+z*p.z;} V dir(V p)const{return x*p.x+y*p.y+z*p.z;} M34 at(V p)const{M34 r=*this;r.o=pt(p);return r;}
 M34 ry(float a)const{M34 r=*this;float c=cosf(a),s=sinf(a);r.x=x*c-z*s;r.z=x*s+z*c;return r;} M34 rx(float a)const{M34 r=*this;float c=cosf(a),s=sinf(a);r.y=y*c+z*s;r.z=z*c-y*s;return r;} M34 rz(float a)const{M34 r=*this;float c=cosf(a),s=sinf(a);r.x=x*c+y*s;r.y=y*c-x*s;return r;}};
struct Node{V lo,hi;int l,n;};
struct Lamp{V p,c;};
struct Hit{float t=1e30f;int i=-1;float u,v;};
struct Scene{
 vector<M34> F;vector<Tri> T;vector<Mat> M;vector<Node> N;vector<Lamp> L;
 int mat(Mat m){M.push_back(m);return M.size()-1;}
 void tri(V a,V b,V c,int m){V n=norm(cross(b-a,c-a));T.push_back({a,b-a,c-a,n,n,n,(uint16_t)m,0});}
 void tris(V a,V b,V c,V na,V nb,V nc,int m){T.push_back({a,b-a,c-a,na,nb,nc,(uint16_t)m,1});}
 void quad(V a,V b,V c,V d,int m){tri(a,b,c,m);tri(a,c,d,m);}
 void box(M34 f,V h,int m,float bev=-1){ // chamfered: edges catch light
  if(bev<0)bev=min(min(h.x,h.y),h.z)*.12f;V i=h-V(bev);auto P=[&](int ax,int sx,int sy,int sz){V p(sx*(ax==0?h.x:i.x),sy*(ax==1?h.y:i.y),sz*(ax==2?h.z:i.z));return f.pt(p);};
  for(int s=-1;s<=1;s+=2){auto q=[&](V a,V b,V c,V d){if(s>0)quad(a,b,c,d,m);else quad(d,c,b,a,m);};q(P(0,s,-1,-1),P(0,s,1,-1),P(0,s,1,1),P(0,s,-1,1));q(P(1,-1,s,-1),P(1,-1,s,1),P(1,1,s,1),P(1,1,s,-1));q(P(2,-1,-1,s),P(2,1,-1,s),P(2,1,1,s),P(2,-1,1,s));}
  if(bev<=0)return;auto Q=[&](V a,V b,V c,V d){V n=cross(b-a,c-a),o=(a+b+c+d)/4-f.o;if(dot(n,o)<0)quad(d,c,b,a,m);else quad(a,b,c,d,m);};
  for(int a=-1;a<=1;a+=2)for(int b=-1;b<=1;b+=2){Q(P(0,a,b,-1),P(0,a,b,1),P(1,a,b,1),P(1,a,b,-1));Q(P(0,a,-1,b),P(0,a,1,b),P(2,a,1,b),P(2,a,-1,b));Q(P(1,-1,a,b),P(1,1,a,b),P(2,1,a,b),P(2,-1,a,b));for(int c=-1;c<=1;c+=2){V p=P(0,a,b,c),q=P(1,a,b,c),r=P(2,a,b,c);if(dot(cross(q-p,r-p),(p+q+r)/3-f.o)<0)tri(p,r,q,m);else tri(p,q,r,m);}}}
 // a hull drawn through sections {z, half width, half height, y, squareness}
 void loft(M34 f,vector<array<float,5>> s,int m,int n=72,int sub=5){vector<array<float,5>> q;int K=s.size();for(int i=0;i+1<K;i++){auto&a=s[max(0,i-1)],&b=s[i],&c=s[i+1],&d=s[min(K-1,i+2)];for(int j=0;j<sub;j++){float t=(float)j/sub;array<float,5> r;for(int k=0;k<5;k++){float u=(c[k]-a[k])*.5f,v=(d[k]-b[k])*.5f;if(k==0||i==0||i==K-2||c[0]-b[0]<.7f)r[k]=b[k]+(c[k]-b[k])*t;else r[k]=b[k]*(2*t*t*t-3*t*t+1)+u*(t*t*t-2*t*t+t)+c[k]*(3*t*t-2*t*t*t)+v*(t*t*t-t*t);}q.push_back(r);}}q.push_back(s[K-1]);int R=q.size();
  vector<V> P,N0;for(auto&r:q)for(int i=0;i<=n;i++){float a=6.2831853f*(i%n)/n,c=cosf(a),e=sinf(a),p=2/r[4];P.push_back(f.pt(V(r[1]*copysignf(powf(fabsf(c),p),c),r[3]+r[2]*copysignf(powf(fabsf(e),p),e),r[0])));}N0.assign(P.size(),V());auto I=[&](int j,int i){return j*(n+1)+(i%n);};
  for(int pass=0;pass<2;pass++)for(int j=0;j+1<R;j++)for(int i=0;i<n;i++){int a=I(j,i),b=I(j,i+1),c=I(j+1,i+1),d=I(j+1,i);if(!pass){V g=norm(cross(P[b]-P[a],P[d]-P[a])+cross(P[c]-P[b],P[d]-P[b]));V o=f.pt(V(0,q[j][3],q[j][0]));if(dot(g,(P[a]+P[c])*.5f-o)<0)g=-g;for(int k:{a,b,c,d})N0[k]+=g;}else{V na=norm(N0[a]),nb=norm(N0[b]),nc=norm(N0[c]),nd=norm(N0[d]);tris(P[a],P[b],P[c],na,nb,nc,m);tris(P[a],P[c],P[d],na,nc,nd,m);}}
  for(int e=0;e<2;e++){int j=e?R-1:0;V o=f.pt(V(0,q[j][3],q[j][0]));for(int i=0;i<n;i++)tri(o,P[I(j,i)],P[I(j,i+1)],m);}}
 // profile turned around the y axis: (radius, height) pairs
 void lathe(M34 f,vector<pair<float,float>> p,int n,int m,float a0=0,float a1=6.2831853f,bool sm=true){for(int i=0;i<n;i++){float A=a0+(a1-a0)*i/n,B=a0+(a1-a0)*(i+1)/n;V ca(cosf(A),0,sinf(A)),cb(cosf(B),0,sinf(B));for(size_t j=0;j+1<p.size();j++){auto[r0,y0]=p[j];auto[r1,y1]=p[j+1];if(r0==r1&&y0==y1)continue;float dr=r1-r0,dy=y1-y0,l=hypotf(dr,dy);V na=f.dir(norm(ca*dy+V(0,-dr,0))),nb=f.dir(norm(cb*dy+V(0,-dr,0)));V a=f.pt(ca*r0+V(0,y0,0)),b=f.pt(cb*r0+V(0,y0,0)),c=f.pt(cb*r1+V(0,y1,0)),d=f.pt(ca*r1+V(0,y1,0));if(l<=0)continue;if(!sm)na=nb=norm(na+nb);if(r0>1e-6)tris(a,c,b,na,nb,nb,m);if(r1>1e-6)tris(a,d,c,na,na,nb,m);}}}
 void cyl(M34 f,float r,float h,int m,int n=28){float b=min(r,h)*.1f;lathe(f,{{0,-h},{r-b,-h},{r,-h+b},{r,h-b},{r-b,h},{0,h}},n,m);}
 void rod(V a,V b,float r,int m,int n=8){V y=b-a;float l=len(y);y=y/l;V x=norm(cross(fabsf(y.y)<.9f?V(0,1,0):V(1,0,0),y));M34 f;f.x=x;f.y=y;f.z=cross(x,y);f.o=(a+b)*.5f;lathe(f,{{r,-l/2},{r,l/2}},n,m);}
 void truss(V a,V b,float w,float r,int m,V up=V(0,1,0)){V d=b-a;float l=len(d);d=d/l;V s=norm(cross(d,fabsf(dot(d,up))>.9f?V(1,0,0):up)),u=cross(s,d);V c[4]={s*w+u*w,s*-w+u*w,s*-w+u*-w,s*w+u*-w};int n=max(1,(int)roundf(l/(w*2)));for(int k=0;k<4;k++){rod(a+c[k],b+c[k],r,m,6);for(int i=0;i<n;i++){V p=a+d*(l*i/n),q=a+d*(l*(i+1)/n);rod(p+c[k],q+c[(k+1)%4],r*.6f,m,5);rod(p+c[k],p+c[(k+1)%4],r*.6f,m,5);}}}
 void ball(V o,float r,int m,int n,function<float(V)> d=nullptr,V sq=V(1)){vector<V> P,Nn;int w=n*2;for(int j=0;j<=n;j++)for(int i=0;i<=w;i++){float a=6.2831853f*(i%w)/w,b=3.14159265f*j/n;V q(sinf(b)*cosf(a),cosf(b),sinf(b)*sinf(a));P.push_back(o+q*sq*(r*(d?d(q):1)));}
  Nn.assign(P.size(),V());auto I=[&](int j,int i){return j*(w+1)+(i%w);};for(int j=0;j<n;j++)for(int i=0;i<w;i++){V a=P[I(j,i)],b=P[I(j,i+1)],c=P[I(j+1,i+1)],e=P[I(j+1,i)];V n1=cross(c-a,b-a)+cross(e-a,c-a);for(int k:{I(j,i),I(j,i+1),I(j+1,i+1),I(j+1,i)})Nn[k]+=n1;}for(auto&x:Nn)x=norm(x);Nn[I(0,0)]=V(0,1,0);
  for(int j=0;j<n;j++)for(int i=0;i<w;i++){int a=I(j,i),b=I(j,i+1),c=I(j+1,i+1),e=I(j+1,i);if(j)tris(P[a],P[b],P[c],Nn[a],Nn[b],Nn[c],m);if(j<n-1)tris(P[a],P[c],P[e],Nn[a],Nn[c],Nn[e],m);}}
 // small machinery scattered over the top (+y) of a frame
 void greeble(M34 f,float hx,float hz,int n,float s,Rng&r,vector<int> ms){for(int i=0;i<n;i++){float a=s*(.25f+r()*r()*1.3f),b=s*(.25f+r()*r()*1.3f),h=s*(.08f+r()*r()*.55f);float x=(r()*2-1)*max(0.f,hx-a),z=(r()*2-1)*max(0.f,hz-b);int m=ms[(int)(r()*ms.size())%ms.size()];if(r()<.18f)cyl(f.at(V(x,h,z)),a*.5f,h*1.3f,m,12);else box(f.at(V(x,h*.6f,z)),V(a,h,b),m,h*.12f);if(r()<.12f)rod(f.pt(V(x,0,z)),f.pt(V(x,s*(1.2f+r()*1.6f),z)),s*.022f,m,5);}}
 int build(int l,int r,vector<int>&id,vector<V>&c,vector<V>&lo,vector<V>&hi){int me=N.size();N.push_back({});V a(1e30f),b(-1e30f),ca(1e30f),cb(-1e30f);for(int i=l;i<r;i++){int k=id[i];a={min(a.x,lo[k].x),min(a.y,lo[k].y),min(a.z,lo[k].z)};b={max(b.x,hi[k].x),max(b.y,hi[k].y),max(b.z,hi[k].z)};V q=c[k];ca={min(ca.x,q.x),min(ca.y,q.y),min(ca.z,q.z)};cb={max(cb.x,q.x),max(cb.y,q.y),max(cb.z,q.z)};}
  N[me].lo=a;N[me].hi=b;if(r-l<=4){N[me].l=l;N[me].n=r-l;return me;}const int B=12;float best=1e30f;int bx=-1,bs=0;auto area=[](V a,V b){V d=b-a;return d.x*d.y+d.y*d.z+d.z*d.x;};
  for(int x=0;x<3;x++){float w=cb[x]-ca[x];if(w<=1e-12f)continue;V la[B],lb[B];int cnt[B]={};for(int i=0;i<B;i++){la[i]=V(1e30f);lb[i]=V(-1e30f);}for(int i=l;i<r;i++){int k=id[i],q=min(B-1,(int)((c[k][x]-ca[x])/w*B));cnt[q]++;la[q]={min(la[q].x,lo[k].x),min(la[q].y,lo[k].y),min(la[q].z,lo[k].z)};lb[q]={max(lb[q].x,hi[k].x),max(lb[q].y,hi[k].y),max(lb[q].z,hi[k].z)};}
   float ra[B];int rc[B];V A(1e30f),D(-1e30f);int n=0;for(int i=B-1;i>0;i--){A={min(A.x,la[i].x),min(A.y,la[i].y),min(A.z,la[i].z)};D={max(D.x,lb[i].x),max(D.y,lb[i].y),max(D.z,lb[i].z)};n+=cnt[i];ra[i]=n?area(A,D):0;rc[i]=n;}A=V(1e30f);D=V(-1e30f);n=0;for(int i=0;i<B-1;i++){A={min(A.x,la[i].x),min(A.y,la[i].y),min(A.z,la[i].z)};D={max(D.x,lb[i].x),max(D.y,lb[i].y),max(D.z,lb[i].z)};n+=cnt[i];if(!n||!rc[i+1])continue;float s=area(A,D)*n+ra[i+1]*rc[i+1];if(s<best){best=s;bx=x;bs=i;}}}
  int m;if(bx<0)m=(l+r)/2;else{float w=cb[bx]-ca[bx];m=partition(id.begin()+l,id.begin()+r,[&](int k){return min(B-1,(int)((c[k][bx]-ca[bx])/w*B))<=bs;})-id.begin();if(m==l||m==r)m=(l+r)/2;}
  build(l,m,id,c,lo,hi);int R=build(m,r,id,c,lo,hi);N[me].l=R;N[me].n=0;return me;}
 void ready(){int n=T.size();vector<int> id(n);vector<V> c(n),lo(n),hi(n);for(int i=0;i<n;i++){id[i]=i;V a=T[i].a,b=a+T[i].e1,d=a+T[i].e2;lo[i]={min(a.x,min(b.x,d.x)),min(a.y,min(b.y,d.y)),min(a.z,min(b.z,d.z))};hi[i]={max(a.x,max(b.x,d.x)),max(a.y,max(b.y,d.y)),max(a.z,max(b.z,d.z))};c[i]=(lo[i]+hi[i])*.5f;}N.reserve(n);build(0,n,id,c,lo,hi);vector<Tri> S(n);for(int i=0;i<n;i++)S[i]=T[id[i]];T.swap(S);fprintf(stderr,"%d tris ",n);}
 bool hit(V o,V d,Hit&h,bool any=false)const{V iv(1/(fabsf(d.x)<1e-12f?1e-12f:d.x),1/(fabsf(d.y)<1e-12f?1e-12f:d.y),1/(fabsf(d.z)<1e-12f?1e-12f:d.z));int st[64],sp=0,k=0;auto bb=[&](const Node&n){float a=(n.lo.x-o.x)*iv.x,b=(n.hi.x-o.x)*iv.x,t0=min(a,b),t1=max(a,b);a=(n.lo.y-o.y)*iv.y;b=(n.hi.y-o.y)*iv.y;t0=max(t0,min(a,b));t1=min(t1,max(a,b));a=(n.lo.z-o.z)*iv.z;b=(n.hi.z-o.z)*iv.z;t0=max(t0,min(a,b));t1=min(t1,max(a,b));return t1>=max(t0,0.f)&&t0<h.t?t0:1e30f;};bool f=false;
  if(bb(N[0])>=1e30f)return false;for(;;){const Node&n=N[k];if(n.n){for(int i=n.l;i<n.l+n.n;i++){const Tri&t=T[i];V p=cross(d,t.e2);float q=dot(t.e1,p);if(fabsf(q)<1e-14f)continue;float w=1/q;V s=o-t.a;float u=dot(s,p)*w;if(u<0||u>1)continue;V r=cross(s,t.e1);float v=dot(d,r)*w;if(v<0||u+v>1)continue;float x=dot(t.e2,r)*w;if(x>1e-4f&&x<h.t){h={x,i,u,v};f=true;if(any)return true;}}if(!sp)break;k=st[--sp];}else{int a=k+1,b=n.l;float x=bb(N[a]),y=bb(N[b]);if(x>y){swap(a,b);swap(x,y);}if(x>=1e30f){if(!sp)break;k=st[--sp];}else{k=a;if(y<1e30f)st[sp++]=b;}}}return f;}
};
