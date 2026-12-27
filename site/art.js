/* All pictures are made here by code and lit on the graphics card: rocks, gems, planets, laser, scanner. */
(function Main(g) {
  const inWorker = typeof document === 'undefined';
  const COLORS = { quantainium:'#e8932a', savrilium:'#d9542b', stileron:'#a8322b', riccite:'#c9577f', lindinium:'#8a6fd0', ouratite:'#8e3fc0', bexalite:'#37b57e', borase:'#4d8fd0', gold:'#e0a83a', taranite:'#2fa89a', beryl:'#5fbf72', agricium:'#3fa9c4', laranite:'#7d58cc', tungsten:'#8b98a3', titanium:'#aab4ba', torite:'#b8662f', aslarite:'#63b0a4', hephaestanite:'#b5553c', corundum:'#c73a50', quartz:'#d9d2e2', copper:'#c06a3c', tin:'#a8a292', iron:'#8f4a33', aluminum:'#b3bcc2', silicon:'#6e80a0', ice:'#b5dcf0', hadanite:'#d9409f', janalite:'#e8c03a', dolivine:'#74b83a', aphorite:'#9a5fe0', beradom:'#d97a35', feynmaline:'#35b5d6', glacosite:'#6cc9da', carinite:'#d86a2a', 'carinite (pure)':'#e0862e', jaclium:'#4fce86', saldynium:'#d8ca45', sadaryx:'#d63a94' };
  const hash = s => { let h = 2166136261; for (const c of String(s)) { h ^= c.charCodeAt(0); h = Math.imul(h, 16777619); } return h >>> 0; };
  const rng = seed => () => { seed = (seed + 0x6D2B79F5) | 0; let t = Math.imul(seed ^ (seed >>> 15), 1 | seed); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
  const rgb = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16)), lin = h => rgb(h).map(x => (x / 255) ** 2.2);
  const color = k => COLORS[k] || `#${[0, 8, 16].map(b => (90 + ((hash(k) >> b) & 127)).toString(16)).join('')}`;
  const norm = v => { const l = Math.hypot(...v) || 1; return v.map(x => x / l); }, cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
  const dir = r => { const z = r() * 2 - 1, a = r() * 6.283, s = Math.sqrt(1 - z * z); return [Math.cos(a) * s, Math.sin(a) * s, z]; };
  // smooth 3D noise, about -1..1
  const cell = (x, y, z) => { let h = Math.imul(x, 374761393) ^ Math.imul(y, 668265263) ^ Math.imul(z, 2147483647 ^ 1274126177); h = Math.imul(h ^ (h >>> 13), 1274126177); return ((h ^ (h >>> 16)) >>> 0) / 2147483648 - 1; };
  function noise(x, y, z) { const X = Math.floor(x), Y = Math.floor(y), Z = Math.floor(z), f = t => t * t * t * (t * (t * 6 - 15) + 10), u = f(x - X), v = f(y - Y), w = f(z - Z), m = (a, b, t) => a + (b - a) * t; const q = k => m(m(cell(X, Y, Z + k), cell(X + 1, Y, Z + k), u), m(cell(X, Y + 1, Z + k), cell(X + 1, Y + 1, Z + k), u), v); return m(q(0), q(1), w); }
  const fbm = (p, f, n, o) => { let s = 0, a = .5; for (let i = 0; i < n; i++) { s += a * noise(p[0] * f + o, p[1] * f + o * 1.7, p[2] * f - o); f *= 2.03; a *= .5; } return s; };
  const balls = {};
  function ball(n) {
    if (balls[n]) return balls[n];
    const p = (1 + Math.sqrt(5)) / 2, v = [[-1, p, 0], [1, p, 0], [-1, -p, 0], [1, -p, 0], [0, -1, p], [0, 1, p], [0, -1, -p], [0, 1, -p], [p, 0, -1], [p, 0, 1], [-p, 0, -1], [-p, 0, 1]].map(norm);
    let f = [0, 11, 5, 0, 5, 1, 0, 1, 7, 0, 7, 10, 0, 10, 11, 1, 5, 9, 5, 11, 4, 11, 10, 2, 10, 7, 6, 7, 1, 8, 3, 9, 4, 3, 4, 2, 3, 2, 6, 3, 6, 8, 3, 8, 9, 4, 9, 5, 2, 4, 11, 6, 2, 10, 8, 6, 7, 9, 8, 1];
    for (let i = 0; i < n; i++) { const m = new Map(), o = [], mid = (a, b) => { const k = a < b ? a * 65536 + b : b * 65536 + a; let x = m.get(k); if (x === undefined) { x = v.length; v.push(norm([v[a][0] + v[b][0], v[a][1] + v[b][1], v[a][2] + v[b][2]])); m.set(k, x); } return x; }; for (let j = 0; j < f.length; j += 3) { const [a, b, c] = [f[j], f[j + 1], f[j + 2]], x = mid(a, b), y = mid(b, c), z = mid(c, a); o.push(a, x, z, b, y, x, c, z, y, x, y, z); } f = o; }
    return balls[n] = { v, f: new Uint16Array(f) };
  }
  // vertex: place 3, normal 3, ore masks 3, hollow 1, kind 1
  const STEP = 11;
  function rock(seed, parts, n, squash = 1) {
    const B = ball(n), r = rng(hash(seed)), o = r() * 50 + 3, N = B.v.length, d = new Float32Array(N * STEP), cuts = Array.from({ length: 11 }, () => [dir(r), .72 + r() * .26]), pits = Array.from({ length: 9 }, () => [dir(r), .1 + r() * .24]), ax = [1.02 + r() * .22, .84 + r() * .12, .95 + r() * .12];
    for (let i = 0; i < N; i++) {
      const p = B.v[i]; let R = 1.1 + .34 * fbm(p, 1.15, 3, o);
      for (const [q, h] of cuts) { const c = p[0] * q[0] + p[1] * q[1] + p[2] * q[2]; if (c > .1) { const t = h / c, e = .055, w = Math.max(0, Math.min(1, .5 + .5 * (t - R) / e)); R = t + (R - t) * w - e * w * (1 - w); } }
      let dent = 0; for (const [q, s] of pits) { const a = Math.acos(Math.max(-1, Math.min(1, p[0] * q[0] + p[1] * q[1] + p[2] * q[2]))) / s; if (a < 1.5) dent += s * (a < 1 ? -.27 * (1 - a * a) : 0) + s * .085 * Math.exp(-((a - 1) ** 2) * 22); }
      const crag = 1 - Math.abs(fbm(p, 2.7, 4, o + 9)) * 2, mid = fbm(p, 6.5, 3, o + 4); R += dent + (crag - .6) * .1 + mid * .055;
      const j = i * STEP; d[j] = p[0] * R * ax[0]; d[j + 1] = p[1] * R * ax[1] * squash; d[j + 2] = p[2] * R * ax[2]; d[j + 9] = Math.max(-1, Math.min(1, dent * 5 + (crag - .55) * 1.1 + mid * 1.3));
    }
    parts.slice(0, 3).forEach((pt, k) => { const a = new Float32Array(N); for (let i = 0; i < N; i++) { const p = B.v[i], s = o + 17 * (k + 1) + hash(pt.k) % 40; a[i] = .75 * (1 - Math.abs(noise(p[0] * 1.9 + s, p[1] * 1.9, p[2] * 1.9 - s)) * 2.2) + .8 * noise(p[0] * 1.25 - s, p[1] * 1.25 + s, p[2] * 1.25) + .3 * fbm(p, 5, 2, s); } const cut = Float32Array.from(a).sort()[Math.max(0, Math.min(N - 1, Math.floor(N * (1 - pt.pct / 100))))]; for (let i = 0; i < N; i++) d[i * STEP + 6 + k] = a[i] - cut; });
    for (let k = parts.length; k < 3; k++) for (let i = 0; i < N; i++) d[i * STEP + 6 + k] = -1;
    for (let i = 0; i < B.f.length; i += 3) { const [a, b, c] = [B.f[i] * STEP, B.f[i + 1] * STEP, B.f[i + 2] * STEP], ux = d[b] - d[a], uy = d[b + 1] - d[a + 1], uz = d[b + 2] - d[a + 2], vx = d[c] - d[a], vy = d[c + 1] - d[a + 1], vz = d[c + 2] - d[a + 2], x = uy * vz - uz * vy, y = uz * vx - ux * vz, z = ux * vy - uy * vx; for (const q of [a, b, c]) { d[q + 3] += x; d[q + 4] += y; d[q + 5] += z; } }
    return { d, f: B.f };
  }
  function gem(k, n) {
    const r = rng(hash(k)), base = rock(k + 'base', [], n, .42), d = Array.from(base.d), f = Array.from(base.f); for (let i = 1; i < d.length; i += STEP) d[i] -= .62;
    const list = Array.from({ length: 15 }, (_, i) => { const a = i * 2.4 + r() * .8, far = i ? .16 + Math.sqrt(i / 15) * .5 : 0; return { o: [Math.cos(a) * far, -.62 + r() * .05, Math.sin(a) * far], up: norm([Math.cos(a) * far * 1.5 + (r() - .5) * .25, 1, Math.sin(a) * far * 1.5 + (r() - .5) * .25]), w: (i ? .06 + r() * .1 : .2), h: i ? .32 + r() * .75 * (1.15 - far) : 1.3 }; });
    for (const c of list) {
      const s = norm(cross(c.up, [.31, .12, .94])), t = cross(c.up, s), sides = Array.from({ length: 6 }, () => .82 + r() * .3), at = (q, l, e) => { const a = q * 1.0472, w = c.w * e * sides[q % 6]; return c.o.map((x, j) => x + c.up[j] * l + (s[j] * Math.cos(a) + t[j] * Math.sin(a)) * w); }, tip = c.o.map((x, j) => x + c.up[j] * (c.h + c.w * 1.5) + s[j] * c.w * .22);
      const add = (...P) => { let N = norm(cross(P[1].map((x, j) => x - P[0][j]), P[2].map((x, j) => x - P[0][j]))); const m = P[0].map((x, j) => (x + P[1][j] + P[2][j]) / 3 - c.o[j]), l = m[0] * c.up[0] + m[1] * c.up[1] + m[2] * c.up[2]; if (N[0] * (m[0] - c.up[0] * l) + N[1] * (m[1] - c.up[1] * l) + N[2] * (m[2] - c.up[2] * l) < 0) N = N.map(x => -x); for (const p of P) { f.push(d.length / STEP); d.push(...p, ...N, -1, -1, -1, (p[1] + .62) / 1.6, 1); } };
      for (let q = 0; q < 6; q++) { const A = at(q, 0, 1), B = at(q + 1, 0, 1), D = at(q, c.h * (.9 + sides[q] * .1), .93), E = at(q + 1, c.h * (.9 + sides[(q + 1) % 6] * .1), .93); add(A, B, E); add(A, E, D); add(D, E, tip); }
    }
    return { d: new Float32Array(d), f: new Uint16Array(f) };
  }
  if (inWorker) { g.onmessage = e => { const { id, k, isGem, list, detail } = e.data, m = isGem ? gem(k, Math.min(detail, 4)) : rock(k, list, detail); g.postMessage({ id, d: m.d, f: m.f.slice() }, [m.d.buffer]); }; return; }
  // the heavy shape is made in the background; a light one stands in until it is ready
  const ready = new Map(), asked = new Set(); let helper = null;
  function shape(id, k, isGem, list, detail) {
    if (ready.has(id)) return ready.get(id);
    if (!asked.has(id)) { asked.add(id); try { if (!helper) { helper = new Worker(URL.createObjectURL(new Blob([`(${Main})(self)`], { type: 'text/javascript' }))); helper.onmessage = e => { if (ready.size > 12) { const old = ready.keys().next().value; ready.delete(old); asked.delete(old); } ready.set(e.data.id, e.data); }; } helper.postMessage({ id, k, isGem, list, detail }); } catch { ready.set(id, isGem ? gem(k, 4) : rock(k, list, 5)); } }
    return ready.get(id) || null;
  }
  const VS = `attribute vec3 p,n,o;attribute vec2 c;uniform mat3 R;uniform vec3 S;varying vec3 P,N,O;varying vec2 C;varying float Y;void main(){P=p;N=n;O=o;C=c;vec3 q=R*p;Y=q.y;gl_Position=vec4(q.xy*S.x+S.yz*S.x*0.+vec2(S.y,S.z),-q.z*.3,1.);}`;
  const FS = `precision highp float;varying vec3 P,N,O;varying vec2 C;varying float Y;uniform vec3 L,V,K0,K1,K2,H,T;uniform vec4 U;uniform float F;
  float h1(vec3 p){p=fract(p*.3183099+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
  vec3 h3(vec3 p){return vec3(h1(p),h1(p+17.3),h1(p+41.7));}
  float ns(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(h1(i),h1(i+vec3(1,0,0)),f.x),mix(h1(i+vec3(0,1,0)),h1(i+vec3(1,1,0)),f.x),f.y),mix(mix(h1(i+vec3(0,0,1)),h1(i+vec3(1,0,1)),f.x),mix(h1(i+vec3(0,1,1)),h1(i+vec3(1,1,1)),f.x),f.y),f.z);}
  float fb(vec3 p){float s=0.,a=.5;for(int i=0;i<5;i++){s+=a*ns(p);p=p.yzx*2.07+3.1;a*=.52;}return s;}
  float ht(vec3 p){float a=fb(p*7.+F),c=abs(ns(p*9.+F*2.)-.5);return a*.85-.17*smoothstep(.07,.0,c)*smoothstep(.35,.6,ns(p*3.1+F))+.18*ns(p*60.);}
  vec4 vo(vec3 x){vec3 b=floor(x),q=vec3(0);float d=9.,e=9.;for(int i=-1;i<=1;i++)for(int j=-1;j<=1;j++)for(int k=-1;k<=1;k++){vec3 g=b+vec3(i,j,k),r=g+h3(g)-x;float t=dot(r,r);if(t<d){e=d;d=t;q=g;}else if(t<e)e=t;}return vec4(q,sqrt(e)-sqrt(d));}
  vec3 sky(vec3 r){float a=max(dot(r,L),0.);return vec3(1.,.95,.86)*(pow(a,60.)*9.+pow(a,7.)*.55)+vec3(.25,.4,.6)*pow(max(dot(r,normalize(vec3(-L.x,.2,-L.z))),0.),5.)*.6+vec3(.05,.06,.075)*(1.+r.y);}
  vec3 tone(vec3 x){x*=1.12;x=x*(2.51*x+.03)/(x*(2.43*x+.59)+.14);return pow(clamp(x,0.,1.),vec3(.4545));}
  void main(){vec3 G=normalize(N),e;float fr;
   if(C.y>.5){ // gem crystal
    float y=C.x;vec3 b=normalize(G+.07*(vec3(ns(P*22.),ns(P*22.+9.),ns(P*22.+21.))-.5)),r=reflect(-V,b);fr=pow(1.-max(dot(b,V),0.),3.);
    vec3 q=refract(-V,b,.68);float in1=fb(P*5.+q*1.6+F),in2=smoothstep(.52,.75,fb(P*11.+q*3.));float thru=pow(max(dot(q,L),0.),2.);
    e=K0*(.05+.5*in1*in1+.75*thru+.35*max(dot(b,L),0.))*mix(.35,1.25,y)+K0*in2*.45+vec3(1)*in2*.05;e=mix(e,sky(r)*mix(vec3(1),K0*2.,.25),.1+.75*fr)+sky(r)*.16;
   }else{
    float E=.006,a=ht(P);vec3 g=vec3(ht(P+vec3(E,0,0)),ht(P+vec3(0,E,0)),ht(P+vec3(0,0,E)))-a;g/=E;g-=G*dot(g,G);vec3 b=normalize(G-g*.075);
    float w=(ns(P*13.+F)-.5)*.3+(ns(P*37.)-.5)*.2,m0=smoothstep(-.02,.03,O.x+w),m1=smoothstep(-.02,.03,O.y+w)*(1.-m0),m2=smoothstep(-.02,.03,O.z+w)*(1.-m0)*(1.-m1),m=max(m0,max(m1,m2));
    float big=fb(P*2.1+F*3.),gr=ns(P*95.);vec3 al=mix(vec3(.085,.076,.068),vec3(.25,.225,.195),smoothstep(.25,.75,big));al=mix(al,vec3(.2,.115,.07),.45*smoothstep(.5,.75,fb(P*3.3-F)));al*=.62+.6*a+.35*(gr-.5);al=mix(al,vec3(.36,.335,.3),.35*smoothstep(.1,.9,C.x));
    float ao=clamp(.62+.5*C.x,.12,1.)*mix(1.,.55,smoothstep(.45,.2,a)),nl=max(dot(b,L),0.)*smoothstep(-.08,.22,dot(G,L));vec3 r=reflect(-V,b);fr=pow(1.-max(dot(b,V),0.),4.);
    e=al*(nl*3.3*mix(ao,1.,.55)*vec3(1.,.95,.87)+ao*vec3(.055,.068,.09)+.1*max(dot(b,normalize(vec3(-L.x,-.1,-L.z))),0.)*vec3(.35,.5,.75))+.035*pow(max(dot(r,L),0.),14.)*nl;
    if(m>.01){vec3 k=(K0*m0+K1*m1+K2*m2)/max(m0+m1+m2,.01);k=mix(k,vec3(dot(k,vec3(.3,.59,.11))),.2)*mix(.45,1.05,smoothstep(.2,.65,a+.25*gr));vec4 v=vo(P*15.),u=vo(P*37.+5.);vec3 c=normalize(b+1.15*(h3(v.xyz)-.5)+.55*(h3(u.xyz)-.5)),rr=reflect(-V,c);float ed=smoothstep(.0,.12,v.w)*mix(.75,1.,smoothstep(0.,.15,u.w)),tw=.75+.5*h1(v.xyz+3.);
     float cl=max(dot(c,L),0.)*smoothstep(-.1,.2,dot(G,L));vec3 o=k*tw*(cl*1.5+.07*ao)+sky(rr)*mix(vec3(.6),k*2.2,.75)*(.3+.7*pow(1.-max(dot(c,V),0.),3.))*smoothstep(-.35,.25,dot(G,L)+.15)*ed+k*.035;o*=mix(.35,1.,ed)*mix(ao,1.,.5);e=mix(e,o,m*.96);}
    float d=distance(P,H),ck=ns(P*24.)*.6+a*.6,hot=U.x*exp(-d*d*(34.+30.*ck));e*=1.-.75*U.x*exp(-d*d*9.)*(1.-hot);e+=hot*mix(vec3(2.6,.35,.03),vec3(6.,3.4,1.4),smoothstep(.25,.9,hot))*1.5+al*U.x*vec3(3.,1.3,.4)*max(dot(b,normalize(H*1.35-P)),0.)*.55/(.06+d*d*3.);
   }
   if(U.y>.5){float s=Y-U.z,bn=exp(-s*s*900.),tr=smoothstep(.75,0.,s)*step(0.,s),ct=smoothstep(.09,.02,abs(fract(length(P)*11.+Y*5.)-.5)),gd=smoothstep(.05,.0,abs(fract(Y*13.)-.5)*.5);e+=vec3(.25,.85,1.)*(bn*1.5+tr*(.09+.42*ct+.3*gd)*.7);}
   gl_FragColor=vec4(tone(e),1.);}`;
  const PS = `precision highp float;varying vec3 P;uniform vec3 L,K0,K1;uniform vec4 U;uniform float F;
  float h1(vec3 p){p=fract(p*.3183099+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
  float ns(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(h1(i),h1(i+vec3(1,0,0)),f.x),mix(h1(i+vec3(0,1,0)),h1(i+vec3(1,1,0)),f.x),f.y),mix(mix(h1(i+vec3(0,0,1)),h1(i+vec3(1,0,1)),f.x),mix(h1(i+vec3(0,1,1)),h1(i+vec3(1,1,1)),f.x),f.y),f.z);}
  float fb(vec3 p){float s=0.,a=.5;for(int i=0;i<6;i++){s+=a*ns(p);p=p.yzx*2.07+3.1;a*=.52;}return s;}
  float cr(vec3 p){float s=0.;for(int o=0;o<3;o++){vec3 b=floor(p);for(int i=-1;i<=1;i++)for(int j=-1;j<=1;j++)for(int k=-1;k<=1;k++){vec3 g=b+vec3(i,j,k);float d=length(g+vec3(h1(g),h1(g+7.),h1(g+13.))-p),r=.15+.3*h1(g+3.);d/=r;s+=(d<1.?-(1.-d*d):0.)*r*.6+.18*r*exp(-(d-1.)*(d-1.)*20.);}p=p*2.1+5.;}return s;}
  float ht(vec3 p){return U.x>.5?fb(p*3.+F)*.25:fb(p*4.+F)*.35+cr(p*2.3+F)*.5;}
  void main(){vec3 G=normalize(P);float E=.01,a=ht(G);vec3 g=(vec3(ht(G+vec3(E,0,0)),ht(G+vec3(0,E,0)),ht(G+vec3(0,0,E)))-a)/E;g-=G*dot(g,G);vec3 b=normalize(G-g*(U.x>.5?.12:.3)),c;float m;
   if(U.y>.5){float w=fb(G*vec3(2.,3.,2.)+F);m=.5+.5*sin(G.y*17.+w*5.);c=mix(K0,K1,m*.8);b=G;}
   else{m=smoothstep(.38,.62,fb(G*2.2+fb(G*4.+F)*1.1+F));c=mix(K0,K1,m)*(.6+.8*fb(G*9.+F));}
   if(U.x>.5&&U.y<.5){float cl=smoothstep(.5,.78,fb(G*vec3(3.,4.5,3.)+fb(G*5.)*1.4+F*2.));c=mix(c,vec3(.75),cl*.75);b=normalize(mix(b,G,cl));}
   float nl=max(dot(b,L),0.)*smoothstep(-.1,.2,dot(G,L)),f=1.-max(G.z,0.);vec3 e=c*(nl*2.5+.015);if(U.x>.5)e+=mix(K0,vec3(.4,.6,1.),.6)*pow(f,3.)*max(dot(G,L)+.25,0.)*1.3;
   e=e*(2.51*e+.03)/(e*(2.43*e+.59)+.14);gl_FragColor=vec4(pow(clamp(e,0.,1.),vec3(.4545)),1.);}`;
  // one hidden canvas on the graphics card draws everything; pages get copies
  let gl = null, cv = null, progs = {}, dead = false; const buffers = new Map();
  function start() {
    if (gl || dead) return gl; cv = document.createElement('canvas'); gl = cv.getContext('webgl', { alpha: true, antialias: true, premultipliedAlpha: true }); if (!gl) { dead = true; return null; }
    cv.addEventListener('webglcontextlost', e => { e.preventDefault(); gl = null; progs = {}; buffers.clear(); });
    const make = fs => { const p = gl.createProgram(); for (const [t, s] of [[gl.VERTEX_SHADER, VS], [gl.FRAGMENT_SHADER, fs]]) { const h = gl.createShader(t); gl.shaderSource(h, s); gl.compileShader(h); if (!gl.getShaderParameter(h, gl.COMPILE_STATUS)) { console.error(gl.getShaderInfoLog(h)); dead = true; } gl.attachShader(p, h); } ['p', 'n', 'o', 'c'].forEach((n, i) => gl.bindAttribLocation(p, i, n)); gl.linkProgram(p); const u = {}; for (const n of ['R', 'S', 'L', 'V', 'K0', 'K1', 'K2', 'H', 'T', 'U', 'F']) u[n] = gl.getUniformLocation(p, n); return { p, u }; };
    progs = { rock: make(FS), planet: make(PS) }; if (dead) gl = null; else { gl.enable(gl.DEPTH_TEST); gl.enable(gl.CULL_FACE); } return gl;
  }
  function buffer(id, build) { let b = buffers.get(id); if (!b) { if (buffers.size > 14) { const [k, o] = buffers.entries().next().value; gl.deleteBuffer(o.a); gl.deleteBuffer(o.i); buffers.delete(k); } const m = build(); b = { a: gl.createBuffer(), i: gl.createBuffer(), n: m.f.length }; gl.bindBuffer(gl.ARRAY_BUFFER, b.a); gl.bufferData(gl.ARRAY_BUFFER, m.d, gl.STATIC_DRAW); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, b.i); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, m.f, gl.STATIC_DRAW); buffers.set(id, b); } return b; }
  const spin = (y, x) => { const c = Math.cos(y), s = Math.sin(y), a = Math.cos(x), b = Math.sin(x); return [c, b * s, -a * s, 0, a, b, s, -b * c, a * c]; }; // columns
  const back = (R, v) => [0, 1, 2].map(i => R[i * 3] * v[0] + R[i * 3 + 1] * v[1] + R[i * 3 + 2] * v[2]);
  function shoot(px, prog, buf, R, scale, o = {}) {
    if (cv.width !== px) { cv.width = cv.height = px; } gl.viewport(0, 0, px, px); if (!o.keep) { gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT); }
    const { p, u } = progs[prog]; gl.useProgram(p); gl.bindBuffer(gl.ARRAY_BUFFER, buf.a); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, buf.i); [[3, 0], [3, 3], [3, 6], [2, 9]].forEach(([n, at], i) => { gl.enableVertexAttribArray(i); gl.vertexAttribPointer(i, n, gl.FLOAT, false, STEP * 4, at * 4); });
    gl.uniformMatrix3fv(u.R, false, R); gl.uniform3f(u.S, scale, o.x || 0, o.y || 0); gl.uniform3fv(u.L, back(R, o.light || norm([-.62, .52, .5]))); gl.uniform3fv(u.V, back(R, [0, 0, 1])); const K = o.colors || []; ['K0', 'K1', 'K2'].forEach((k, i) => gl.uniform3fv(u[k], K[i] || [0, 0, 0])); gl.uniform3fv(u.H, o.hit ? back(R, o.hit) : [9, 9, 9]); gl.uniform4fv(u.U, o.u || [0, 0, 0, 0]); gl.uniform1f(u.F, o.seed || 0); gl.drawElements(gl.TRIANGLES, buf.n, gl.UNSIGNED_SHORT, 0); return cv;
  }
  const seedOf = s => (hash(s) % 97) / 7;
  function ore(px, k, isGem, parts, angle, detail, o = {}) { const list = parts || [{ k, pct: 30 }], id = k + (isGem ? 'g' : JSON.stringify(list)); let b; const full = detail > 5 && !buffers.has(id + detail) ? shape(id + detail, k, isGem, list, detail) : null; if (detail > 5 && !full && !buffers.has(id + detail)) detail = 3; b = buffer(id + detail, () => full || (isGem ? gem(k, Math.min(detail, 4)) : rock(k, list, detail))); return shoot(px, 'rock', b, spin(angle, isGem ? .28 : .3), (isGem ? .8 : .66) * (o.zoom || 1), { ...o, y: isGem ? -.02 : 0, colors: isGem ? [lin(color(k))] : list.map(p => lin(color(p.k))), seed: seedOf(k) }); }
  const pics = new Map(), slug = s => String(s).toLowerCase().normalize('NFD').replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
  const memo = (id, f) => { if (!pics.has(id)) { let u = ''; try { u = start() ? f().toDataURL('image/webp', .86) : ''; } catch { u = ''; } pics.set(id, u || 'icon.svg'); } return pics.get(id); };
  const drawOre = (k, isGem, px = 176) => ore(px, k, isGem, null, .7, 5, { zoom: isGem ? 1.02 : 1.14 });
  const LAND = { microtech:['#c9d6de', '#5d7d92'], hurston:['#9a7048', '#5a3d2b'], arccorp:['#8a4f38', '#4a3230'], crusader:['#d9a08e', '#a8636c'], genesis:['#2f5f86', '#4a7a45'], daymar:['#a8845a', '#6e5238'], yela:['#b9ccd6', '#7e98a8'], cellin:['#8d8780', '#5b5752'] };
  function drawPlace(name, type, px = 176) {
    const r = rng(hash(name)), big = /planet/i.test(type || '');
    if (!/planet|moon/i.test(type || '')) { for (let i = 0; i < 6; i++) { const a = i * 1.7 + r(), d = i ? .5 + r() * .28 : 0; ore0(px, name + i, i ? .1 + r() * .1 : .46, i ? Math.cos(a) * d : -.06, i ? Math.sin(a) * d * .8 : .02, r() * 6, i > 0); } return cv; }
    const dust = [['#8a6a50', '#4f3b30'], ['#93907f', '#57544c'], ['#7d8790', '#474f57'], ['#a35f40', '#5c3529'], ['#6f7f6a', '#3d483c'], ['#a89572', '#6a5a43']][hash(name) % 6], c = (LAND[name.toLowerCase()] || dust).map(lin);
    return shoot(px, 'planet', buffer('ball', () => { const B = ball(5), d = new Float32Array(B.v.length * STEP); B.v.forEach((v, i) => { for (let j = 0; j < 3; j++) d[i * STEP + j] = d[i * STEP + 3 + j] = v[j]; }); return { d, f: B.f }; }), spin(0, 0), big ? .94 : .78, { light: norm([-.6, .42, .62]), colors: c, u: [big ? 1 : 0, /crusader/i.test(name) ? 1 : 0, 0, 0], seed: seedOf(name) });
  }
  const ore0 = (px, id, s, x, y, a, keep) => shoot(px, 'rock', buffer('a' + hash(id) % 5, () => rock('ast' + hash(id) % 5, [], 4)), spin(a, .3), s, { x, y, keep, seed: seedOf(id) });
  const have = new Set((g.ART_READY || '').split(' '));
  const thumb = (k, isGem) => have.has('r-' + slug(k)) ? `img/r-${slug(k)}.webp` : memo('r' + k, () => drawOre(k, isGem));
  const placeId = (n, t) => /planet|moon/i.test(t || '') ? 'p-' + slug(n) : 'a-' + hash(n) % 8;
  const place = (n, t) => have.has(placeId(n, t)) ? `img/${placeId(n, t)}.webp` : memo('p' + n + t, () => drawPlace(n, t));
  // ---- moving pictures: canvas[data-rock] and canvas[data-scope]
  const calm = matchMedia('(prefers-reduced-motion: reduce)'); let last = 0, bits = [], level = 1, avg = 16, since = 0;
  const PACE = /^(localhost|127\.)/.test(location.hostname) ? 30 : 14; // on the PC that runs the game: half the pace, more left for the game
  function size(cv2) { const s = cv2.clientWidth, d = Math.min([1.75, 1.25, 1, .7][level], devicePixelRatio || 1), px = Math.round(s * d); if (cv2.width !== px || cv2.height !== px) cv2.width = cv2.height = px; return [s, d, px]; }
  function drawRock(el, t, dt) {
    const [s, d, px] = size(el); if (!s) return; const c = el.getContext('2d'), k = el.dataset.rock, isGem = el.dataset.gem === '1', hot = el.dataset.laser === '1', scan = el.dataset.scan === '1', parts = el.dataset.parts ? JSON.parse(el.dataset.parts) : null;
    if (!start()) { if (!el.dataset.pic) { el.dataset.pic = 1; const i = new Image(); i.onload = () => c.drawImage(i, 0, 0, el.width, el.height); i.src = thumb(k, isGem); } return; }
    const flick = .82 + .18 * Math.sin(t * 37) * Math.sin(t * 23.7), hit = [.2, -.16, .9], up = (Math.sin(t * .95) * 1.25);
    const img = ore(px, k, isGem, parts, t * .16, 6, { hit: hot ? hit : null, u: [hot ? flick : 0, scan ? 1 : 0, up, 0] });
    c.setTransform(1, 0, 0, 1, 0, 0); c.clearRect(0, 0, px, px); c.save(); c.translate(px / 2 + (hot ? (Math.random() - .5) * .7 * d : 0), px / 2 + Math.sin(t * .7) * px * .008); c.drawImage(img, -px / 2, -px / 2); c.restore(); c.setTransform(d, 0, 0, d, 0, 0);
    if (!hot) return;
    const x = s * .5 + hit[0] * .66 * s * .5, y = s * .5 - hit[1] * .66 * s * .5, X = s * 1.03, Y = s * 1.06; c.globalCompositeOperation = 'lighter'; c.lineCap = 'round';
    for (const [w, a, col] of [[s * .075, .035, '255,120,30'], [s * .035, .09, '255,130,40'], [s * .014, .35, '255,165,70'], [s * .0055, .95, '255,238,205']]) { const G = c.createLinearGradient(X, Y, x, y); G.addColorStop(0, `rgba(${col},${a * .55 * flick})`); G.addColorStop(1, `rgba(${col},${a * flick})`); c.strokeStyle = G; c.lineWidth = w; c.beginPath(); c.moveTo(X, Y); c.lineTo(x, y); c.stroke(); }
    const R = s * .2 * (.9 + .2 * flick), f = c.createRadialGradient(x, y, 0, x, y, R); f.addColorStop(0, `rgba(255,240,215,${.95 * flick})`); f.addColorStop(.12, `rgba(255,190,110,${.55 * flick})`); f.addColorStop(.4, `rgba(255,110,30,${.15 * flick})`); f.addColorStop(1, 'rgba(255,80,10,0)'); c.fillStyle = f; c.fillRect(x - R, y - R, R * 2, R * 2);
    for (let i = 0; i < 3 && bits.length < 90; i++) { const a = -.9 + Math.random() * 3.4, v = s * (.15 + Math.random() ** 2 * .95), dust = Math.random() < .22; bits.push({ x: 0, y: 0, vx: Math.cos(a) * v * (dust ? .22 : 1), vy: Math.sin(a) * v * (dust ? .22 : 1) - s * .12, l: 1, k: dust ? .5 : 1.1 + Math.random() * 1.6, dust, r: s * (.02 + Math.random() * .04) }); }
    bits = bits.filter(b => (b.l -= dt * b.k) > 0); for (const b of bits) { b.x += b.vx * dt; b.y += b.vy * dt; b.vx *= .985; b.vy = b.vy * .985 + (b.dust ? -s * .02 : s * .25) * dt; if (b.dust) { const q = b.r * (2.2 - b.l), h = c.createRadialGradient(x + b.x, y + b.y, 0, x + b.x, y + b.y, q); h.addColorStop(0, `rgba(190,140,100,${.13 * b.l})`); h.addColorStop(1, 'rgba(190,140,100,0)'); c.fillStyle = h; c.fillRect(x + b.x - q, y + b.y - q, q * 2, q * 2); } else { c.strokeStyle = `rgba(255,${120 + 125 * b.l | 0},${40 + 130 * b.l * b.l | 0},${b.l})`; c.lineWidth = 1.1; c.beginPath(); c.moveTo(x + b.x, y + b.y); c.lineTo(x + b.x - b.vx * .022, y + b.y - b.vy * .022); c.stroke(); } }
    c.globalCompositeOperation = 'source-over';
  }
  // the scanner: a look into the asteroid belt of this place. A wave runs from the ship through the belt and lights up every rock it meets.
  const shots = {}, shot = (k, isGem) => { if (!shots[k]) { shots[k] = new Image(); shots[k].src = thumb(k, isGem); } return shots[k]; };
  const views = new WeakMap(), far = [], sheet = (w, h) => { const x = document.createElement('canvas'); x.width = Math.max(1, Math.round(w)); x.height = Math.max(1, Math.round(h)); return x; };
  let deep = null;
  function space() { // gas, stars and the glow of the sun, painted once
    if (deep) return deep; const w = 220, h = 124, a = sheet(w, h), c = a.getContext('2d'), im = c.createImageData(w, h);
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
      const u = x / w * 3.1, v = y / h * 1.75, q = fbm([u, v, .3], 1.1, 4, 7), g1 = Math.max(0, .5 + fbm([u + q * 1.6, v + q, 1.2], 1.5, 5, 3)), g2 = Math.max(0, .42 + fbm([u - q, v + q * 1.9, 4.1], 2.3, 5, 21)), sun = Math.exp(-(((x / w - .1) * 1.9) ** 2 + ((y / h - .02) * 1.5) ** 2) * 2.4), veil = Math.max(0, fbm([u * .8, v * 1.6, 9], 2.7, 5, 33));
      const i = (y * w + x) * 4; im.data[i] = 5 + 16 * g1 * g1 + 46 * g2 ** 3 + 74 * sun * (.6 + g1 * .6) - 20 * veil; im.data[i + 1] = 13 + 58 * g1 * g1 + 14 * g2 ** 2 + 104 * sun * (.6 + g1 * .5) - 30 * veil; im.data[i + 2] = 30 + 84 * g1 * g1 + 56 * g2 ** 2 + 118 * sun * (.7 + g1 * .4) - 30 * veil; im.data[i + 3] = 255;
    }
    c.putImageData(im, 0, 0); deep = sheet(1400, 790); const d = deep.getContext('2d'), r = rng(77); d.imageSmoothingQuality = 'high'; d.drawImage(a, 0, 0, 1400, 790);
    for (let i = 0; i < 1100; i++) { const b = r() ** 5, z = .4 + b * 1.5, x = r() * 1400, y = r() * 790; d.fillStyle = `rgba(${205 + r() * 50 | 0},${215 + r() * 35 | 0},255,${.18 + b * .8})`; d.beginPath(); d.arc(x, y, z, 0, 6.2832); d.fill(); if (b > .72) { const g = d.createRadialGradient(x, y, 0, x, y, z * 7); g.addColorStop(0, 'rgba(170,210,255,.35)'); g.addColorStop(1, 'rgba(170,210,255,0)'); d.fillStyle = g; d.fillRect(x - z * 7, y - z * 7, z * 14, z * 14); } }
    return deep;
  }
  function stones() { // bare rocks of the belt, some turns of each, one per picture until all are there
    const n = far.length; if (n >= 20 || !start()) return; const a = sheet(150, 150), c = a.getContext('2d'); c.drawImage(ore0(150, 'belt' + n * 7, .62, 0, 0, n * 1.31, false), 0, 0); far.push(a);
  }
  function drawScope(el, t, still) {
    const W = el.clientWidth, H = el.clientHeight; if (!W) return; const d = Math.min([2, 1.5, 1.1, .8][level], devicePixelRatio || 1), pw = Math.round(W * d), ph = Math.round(H * d); if (el.width !== pw || el.height !== ph) { el.width = pw; el.height = ph; }
    const c = el.getContext('2d'), T = 6.2832, key = el.dataset.scope + W + 'x' + H; let v = views.get(el);
    if (!v || v.key !== key) {
      const r = rng(hash(el.dataset.scope || '')), list = JSON.parse(el.dataset.scope || '[]'), n = list.length || 1, two = W < 620 && n > 3, cols = two ? Math.ceil(n / 2) : n, rows = two ? 2 : 1, cw = W / cols, ch = H / rows;
      const rocks = list.map(([k, isGem, name, note], i) => { const col = i % cols, row = i / cols | 0, inRow = row < rows - 1 || n % cols === 0 ? cols : n % cols, z = .8 + r() * .36, S = Math.min(cw * 1.12, ch * (rows > 1 ? .74 : .72)) * z; return { k, isGem, name, note, i, z, S, x: W / 2 + (col - (inRow - 1) / 2) * cw + (r() - .5) * cw * .1, y: ch * (row + .43) + (rows > 1 ? 0 : (i % 2 ? .055 : -.05) * H) + (r() - .5) * ch * .04, a: r() * 6, w: (.09 + r() * .07) * (r() < .5 ? -1 : 1), p: r() * 6 }; }).sort((a, b) => a.z - b.z);
      const belt = Array.from({ length: Math.round(Math.min(260, W / 4)) }, () => { const z = r() ** 2.6; return { x: r(), y: .5 + (r() + r() + r() - 1.5) * (.34 + .3 * z), z, s: (5 + 52 * z * z) * (H / 300), n: r() * 20 | 0, a: r() * 6, w: (r() - .5) * .22 }; }).sort((a, b) => a.z - b.z);
      const dust = Array.from({ length: 46 }, () => ({ x: r(), y: r(), z: .3 + r(), s: .5 + r() * 1.5 }));
      views.set(el, v = { key, rocks, belt, dust, turn: 0, t0: still ? t - 60 : t });
    }
    const reach = Math.hypot(W * .62, H * 1.1), CYCLE = 6.2, age = (t - v.t0 + .4) % CYCLE, front = age / 2.5 * reach, ox = W / 2, oy = H * 1.1, first = t - v.t0 + .4 < CYCLE, pick = el.dataset.pick || '';
    c.setTransform(d, 0, 0, d, 0, 0); c.globalCompositeOperation = 'source-over'; c.globalAlpha = 1; c.imageSmoothingEnabled = true; c.imageSmoothingQuality = 'medium';
    const bg = space(), k0 = Math.max(W / 1400, H / 790) * 1.1, mx = W - 1400 * k0, my = H - 790 * k0; c.drawImage(bg, mx * (.5 + .5 * Math.sin(t * .021)), my * (.5 + .4 * Math.sin(t * .017 + 1)), 1400 * k0, 790 * k0);
    stones();
    const wave = (x, y) => front - Math.hypot(x - ox, y - oy), glow = q => q < 0 ? Math.exp(q / 7) : Math.exp(-q / (reach * .06));
    // the belt behind: the farther, the more it sinks into the blue of the distance
    const back0 = v.belt.filter(b => b.z < .72), near = v.belt.filter(b => b.z >= .72);
    const stone = b => {
      const im = far[b.n % (far.length || 1)]; if (!im) return; const x = ((b.x + t * (.0016 + .0085 * b.z)) % 1.16 - .08) * W, y = b.y * H + Math.sin(t * .2 + b.a) * 2 * b.z, s = b.s, q = Math.min(1, glow(wave(x, y))) * (age < 2.9 ? 1 : 0);
      c.save(); c.translate(x, y); c.rotate(b.a + t * b.w); c.globalAlpha = .5 + .5 * Math.min(1, b.z * 1.25); c.drawImage(im, -s / 2, -s / 2, s, s); if (q > .05) { c.globalCompositeOperation = 'lighter'; c.globalAlpha = q * .85; c.drawImage(im, -s / 2, -s / 2, s, s); c.drawImage(im, -s / 2, -s / 2, s, s); } c.restore();
      if (q > .25) { c.globalCompositeOperation = 'lighter'; const g = c.createRadialGradient(x, y, 0, x, y, s * .8); g.addColorStop(0, `rgba(80,220,255,${q * .3})`); g.addColorStop(1, 'rgba(80,220,255,0)'); c.fillStyle = g; c.fillRect(x - s, y - s, s * 2, s * 2); c.globalCompositeOperation = 'source-over'; }
    };
    back0.forEach(stone); c.globalAlpha = 1;
    // light through the dust, coming from the sun
    c.globalCompositeOperation = 'lighter'; for (const [a, w, al] of [[.42, .1, .05], [.62, .17, .045], [.86, .08, .05]]) { const sw = a + Math.sin(t * .06 + a * 9) * .012, L = W * 1.25, g = c.createLinearGradient(0, 0, Math.cos(sw) * L, Math.sin(sw) * L); g.addColorStop(0, `rgba(190,235,255,${al * 1.5})`); g.addColorStop(1, 'rgba(120,190,255,0)'); c.fillStyle = g; c.beginPath(); c.moveTo(-W * .02, -H * .1); c.lineTo(Math.cos(sw - w / 2) * L, Math.sin(sw - w / 2) * L); c.lineTo(Math.cos(sw + w / 2) * L, Math.sin(sw + w / 2) * L); c.closePath(); c.fill(); }
    // the wave itself: a thin bright shell with a fading trail
    if (front < reach * 1.18) { const al = Math.max(0, 1 - front / (reach * 1.18)) ** .7; const g = c.createRadialGradient(ox, oy, Math.max(0, front - reach * .2), ox, oy, front + 2); g.addColorStop(0, 'rgba(60,190,255,0)'); g.addColorStop(.86, `rgba(70,205,255,${.1 * al})`); g.addColorStop(.985, `rgba(150,240,255,${.42 * al})`); g.addColorStop(1, 'rgba(150,240,255,0)'); c.fillStyle = g; c.beginPath(); c.arc(ox, oy, front + 2, 0, T); c.fill(); c.strokeStyle = `rgba(215,250,255,${.8 * al})`; c.lineWidth = 1.3; c.beginPath(); c.arc(ox, oy, front, 0, T); c.stroke(); }
    c.globalCompositeOperation = 'source-over';
    near.forEach(stone); c.globalAlpha = 1;
    const vg = c.createRadialGradient(W / 2, H * .48, Math.min(W, H) * .45, W / 2, H * .5, Math.hypot(W, H) * .56); vg.addColorStop(0, 'rgba(2,5,18,0)'); vg.addColorStop(1, 'rgba(2,5,18,.6)'); c.fillStyle = vg; c.fillRect(0, 0, W, H);
    // the rocks of this place turn in front; two of them are drawn anew in each picture
    const n = v.rocks.length; for (let q = 0; q < 2 && n; q++) { const o = v.rocks[(v.turn + q) % n]; o.due = true; } v.turn = (v.turn + 2) % (n || 1); const gpu = start();
    let fresh = 0; const tags = [];
    for (const o of v.rocks) {
      const y = o.y + Math.sin(t * .5 + o.p) * H * .008, x = o.x + Math.cos(t * .31 + o.p) * W * .003, q = wave(x, y) / reach * 2.5, on = q > 0 && q < 1.15, picked = pick === o.k;
      if (gpu && (o.due || on || !o.cv) && (o.cv || !fresh)) { if (!o.cv) { o.cv = sheet(1, 1); fresh = 1; } o.due = false; const px = Math.min(420, Math.max(40, Math.round(o.S * d / 8) * 8)); if (o.cv.width !== px) o.cv.width = o.cv.height = px; const u = o.cv.getContext('2d'); u.clearRect(0, 0, px, px); u.drawImage(ore(px, o.k, o.isGem, o.isGem ? null : [{ k: o.k, pct: 40 }], o.a + t * o.w, 5, { u: [0, on ? 1 : 0, 1.25 - q * 2.3, 0], zoom: .98 }), 0, 0); }
      const im = o.cv && o.cv.width > 1 ? o.cv : shot(o.k, o.isGem); if (im instanceof HTMLImageElement && !(im.complete && im.naturalWidth)) continue;
      const seen = first ? Math.max(0, Math.min(1, (q - .45) * 2.4)) : 1, hot = q > .2 && q < 4 ? Math.exp(-(q - .2) * .9) : 0, s = o.S * (1 + .02 * hot);
      if (hot > .04 || picked) { c.globalCompositeOperation = 'lighter'; const col = rgb(color(o.k)).map(z => Math.min(255, z + 40)), g = c.createRadialGradient(x, y, s * .16, x, y, s * .72), al = Math.max(hot * .42, picked ? .34 : 0); g.addColorStop(0, `rgba(${col},${al})`); g.addColorStop(1, `rgba(${col},0)`); c.fillStyle = g; c.fillRect(x - s, y - s, s * 2, s * 2); c.globalCompositeOperation = 'source-over'; }
      c.drawImage(im, x - s / 2, y - s / 2, s, s); o.hx = x; o.hy = y; if (seen > 0) tags.push([o, x, y, s, seen, Math.max(hot, picked ? 1 : 0)]);
    }
    // corners around what was found, and its name
    const f = Math.max(12.5, Math.min(17, W * .017)); c.textAlign = 'center'; c.textBaseline = 'middle';
    for (const [o, x, y, s, seen, hot] of tags) {
      const b = s * (.44 + .1 * (1 - seen)), e = s * .1, al = seen * (.34 + .6 * hot); c.strokeStyle = `rgba(150,238,255,${al})`; c.lineWidth = 1.6; c.lineCap = 'round'; c.beginPath(); for (const [p, q] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) { c.moveTo(x + p * b, y + q * (b - e)); c.lineTo(x + p * b, y + q * b); c.lineTo(x + p * (b - e), y + q * b); } c.stroke();
      const ty = Math.min(H - f * 1.4, y + b + f * 1.15), name = o.name, note = o.note || ''; c.font = `700 ${f}px system-ui,sans-serif`; const w1 = c.measureText(name).width; c.font = `650 ${f * .88}px system-ui,sans-serif`; const w2 = note ? c.measureText(note).width + 8 : 0, w = w1 + w2 + 20;
      c.globalAlpha = seen; c.fillStyle = `rgba(5,14,34,${.62 + .1 * hot})`; c.beginPath(); if (c.roundRect) c.roundRect(x - w / 2, ty - f * .92, w, f * 1.84, f * .92); else c.rect(x - w / 2, ty - f * .92, w, f * 1.84); c.fill(); if (hot > .5) { c.strokeStyle = `rgba(120,232,255,${hot * .8})`; c.lineWidth = 1.2; c.stroke(); }
      c.textAlign = 'left'; c.font = `700 ${f}px system-ui,sans-serif`; c.fillStyle = '#f2fbff'; c.fillText(name, x - w / 2 + 10, ty + .5); if (note) { c.font = `650 ${f * .88}px system-ui,sans-serif`; c.fillStyle = '#6fe3ff'; c.fillText(note, x - w / 2 + 18 + w1, ty + .5); } c.globalAlpha = 1;
    }
    for (const p of v.dust) { const x = ((p.x + t * .012 * p.z) % 1.04 - .02) * W, y = ((p.y + Math.sin(t * .1 + p.x * 9) * .012)) * H, q = Math.min(1, glow(wave(x, y))) * (age < 2.9 ? 1 : 0); c.fillStyle = `rgba(200,235,255,${.16 * p.z + .7 * q})`; c.beginPath(); c.arc(x, y, p.s * (1 + q), 0, T); c.fill(); }
    return !gpu || (far.length >= 20 && v.rocks.every(o => o.cv && o.cv.width > 1));
  }
  // which rock of the scanner lies under the finger
  function rockAt(el, x, y) { const v = views.get(el), r = el.getBoundingClientRect(); let best = null, m = 1; for (const o of (v && v.rocks) || []) { const q = Math.hypot(x - r.left - (o.hx ?? o.x), (y - r.top - (o.hy ?? o.y)) * .85) / (o.S * .62); if (q < m) { m = q; best = o.k; } } return best; }
  function frame(now) {
    requestAnimationFrame(frame); if (document.hidden) { last = now; return; } const gap = now - last; if (gap < (level > 1 ? 30 : PACE)) return; last = now; const dt = Math.min(.08, gap / 1000); let n = 0;
    for (const el of document.querySelectorAll('canvas[data-rock],canvas[data-scope]')) { if (calm.matches && el.dataset.done) continue; const r = el.getBoundingClientRect(); if (r.bottom < 0 || r.top > innerHeight) continue; n++; if (el.dataset.rock) { el.dataset.done = 1; drawRock(el, now / 1000, dt); } else if (drawScope(el, now / 1000, calm.matches)) el.dataset.done = 1; }
    // a slow device gets a smaller picture until it moves evenly
    if (n && gap < 400) { avg += (gap - avg) * .06; if (++since > 45) { if (avg > (level > 1 ? 30 : PACE) + 14 && level < 3) { level++; since = 0; avg = PACE; } } }
  }
  requestAnimationFrame(frame);
  function gauge(label, text, part, tone) {
    const p = Math.max(0, Math.min(1, part)), P = (a, r) => `${(60 + Math.cos(a) * r).toFixed(1)} ${(58 + Math.sin(a) * r).toFixed(1)}`, A = i => 2.53 + i / 20 * 4.36; let ticks = ''; for (let i = 0; i <= 20; i++) ticks += `<path class="tick ${i % 5 ? '' : 'big'}" d="M${P(A(i), 39)}L${P(A(i), i % 5 ? 36 : 32)}"/>`;
    return `<div class="gauge"><svg viewBox="0 0 120 96" aria-hidden="true"><circle cx="60" cy="58" r="56" class="dial"/><path d="M19 86.7A50 50 0 1 1 101 86.7" pathLength="100" class="g0"/><path d="M19 86.7A50 50 0 1 1 101 86.7" pathLength="100" class="g1" style="stroke:var(--${tone});--to:${100 - p * 100}"/>${ticks}</svg><b class="num">${text}</b><span>${label}</span></div>`;
  }
  g.Art = { color, thumb, place, gauge, slug, placeId, drawOre, drawPlace, start, rockAt };
})(window);
