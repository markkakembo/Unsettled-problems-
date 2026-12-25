// A turning globe on a canvas. It visits each located question in turn; drag it to look around.
const makeGlobe=(cv,{pins,onFocus,onOpen,tour=true,ms=1600,paths=null,past=null})=>{
const ctx=cv.getContext('2d'),RAD=Math.PI/180,xyz=(la,lo)=>[Math.cos(la*RAD)*Math.sin(lo*RAD),Math.sin(la*RAD),Math.cos(la*RAD)*Math.cos(lo*RAD)];
const rings=LAND.map(f=>{const o=[];for(let i=0;i<f.length;i+=2){const j=(i+2)%f.length,dx=((f[j]-f[i]+540)%360+360)%360-180,dy=f[j+1]-f[i+1],n=Math.max(1,Math.ceil(Math.hypot(dx,dy)/6));for(let k=0;k<n;k++)o.push(xyz(f[i+1]+dy*k/n,f[i]+dx*k/n))}return o});
const P=pins.map(p=>({...p,v:xyz(...p.at)})),INK='#0a1640',COL={history:'#e3342b',literature:'#1f55e6',philosophy:'#ffd21f',psychology:'#9fd0ff',physics:'#b49cff',chemistry:'#3fbf6a',biology:'#ff9a3c',mathematics:'#ffffff',language:'#ff86c6',myth:'#e8c552'};
let lon=20,lat=12,cur=-1,S=0,R=0,from=null,drag=null,moving=false,raf=0,next=0,seen=true,fly=1;
const turn=([x,y,z])=>{const a=-lon*RAD,b=lat*RAD,X=x*Math.cos(a)+z*Math.sin(a),Z=z*Math.cos(a)-x*Math.sin(a);return[X,y*Math.cos(b)-Z*Math.sin(b),y*Math.sin(b)+Z*Math.cos(b)]};
const px=([x,y])=>[S/2+x*R,S/2-y*R];
const size=()=>{const w=cv.clientWidth;if(!w)return;const d=Math.min(devicePixelRatio||1,2);cv.width=cv.height=Math.round(w*d);ctx.setTransform(d,0,0,d,0,0);S=w;R=w/2-16;paint()};
const paint=()=>{if(!S)return;ctx.clearRect(0,0,S,S);const disc=r=>{ctx.beginPath();ctx.arc(S/2,S/2,r,0,7)};
 disc(R);ctx.fillStyle='#1f55e6';ctx.fill();ctx.save();disc(R);ctx.clip();
 ctx.strokeStyle='#4c7bf2';ctx.lineWidth=1.2;const line=f=>{ctx.beginPath();let up=1;for(let i=0;i<=60;i++){const p=turn(f(i/60));if(p[2]<0){up=1;continue}const q=px(p);up?ctx.moveTo(...q):ctx.lineTo(...q);up=0}ctx.stroke()};
 for(let l=-60;l<=60;l+=30)line(t=>xyz(l,t*360));for(let m=0;m<360;m+=30)line(t=>xyz(t*180-90,m));
 ctx.fillStyle='#fff';ctx.beginPath();
 for(const r of rings){const o=[];let a=turn(r[r.length-1]);for(const v of r){const b=turn(v);if((a[2]>0)!==(b[2]>0)){const t=a[2]/(a[2]-b[2]),x=a[0]+(b[0]-a[0])*t,y=a[1]+(b[1]-a[1])*t,h=Math.hypot(x,y)||1;o.push([x/h,y/h,1,b[2]>0])}if(b[2]>0)o.push(b);a=b}
  if(o.length<3)continue;const s=o.findIndex(p=>p[3]===true),L=s>0?[...o.slice(s),...o.slice(0,s)]:o;ctx.moveTo(...px(L[0]));
  L.forEach((p,i)=>{if(i)ctx.lineTo(...px(p));if(p[3]===false){const q=L[(i+1)%L.length],s=Math.atan2(p[1],p[0]);let d=Math.atan2(q[1],q[0])-s;d=Math.atan2(Math.sin(d),Math.cos(d));for(let k=1;k<=12;k++)ctx.lineTo(...px([Math.cos(s+d*k/12),Math.sin(s+d*k/12)]))}});ctx.closePath()}
 ctx.fill('evenodd');
 if(paths)for(const l of paths(fly)){ctx.beginPath();ctx.setLineDash(l.dash||[]);ctx.lineWidth=l.w;ctx.strokeStyle=l.c;ctx.lineCap='round';let up=1;const n=l.p.length-1;for(let i=0;i<n;i++){const A=xyz(...l.p[i]),B=xyz(...l.p[i+1]),w=Math.acos(Math.max(-1,Math.min(1,A[0]*B[0]+A[1]*B[1]+A[2]*B[2])))||1e-6;for(let k=0;k<=40*l.u;k++){const a=Math.sin((1-k/40)*w)/Math.sin(w),b=Math.sin(k/40*w)/Math.sin(w),v=turn([0,1,2].map(j=>A[j]*a+B[j]*b));if(v[2]<0){up=1;continue}const q=px(v);up?ctx.moveTo(...q):ctx.lineTo(...q);up=0}}if(l.dash){ctx.stroke()}else{const c=ctx.strokeStyle,w=ctx.lineWidth;ctx.strokeStyle=INK;ctx.lineWidth=w+4;ctx.stroke();ctx.strokeStyle=c;ctx.lineWidth=w;ctx.stroke()}ctx.setLineDash([])}
 ctx.restore();disc(R);ctx.strokeStyle='#fff';ctx.lineWidth=4;ctx.stroke();
 P.map((p,i)=>[turn(p.v),p,i]).filter(x=>x[0][2]>.08).sort((a,b)=>(a[2]===cur)-(b[2]===cur)).forEach(([v,p,i])=>{const[x,y]=px(v),r=i===cur?13:past&&!past(i)?5:8;ctx.beginPath();ctx.arc(x,y,r+4,0,7);ctx.fillStyle='#fff';ctx.fill();ctx.beginPath();ctx.arc(x,y,r,0,7);ctx.fillStyle=COL[p.f];ctx.fill();ctx.lineWidth=i===cur?4:3;ctx.strokeStyle=INK;ctx.stroke()})};
const go=i=>{cur=i;const[la,lo]=P[i].at;from={lon,lat,t:performance.now(),dl:((lo-lon+540)%360+360)%360-180,la:Math.max(-32,Math.min(38,la))};onFocus(P[i].id);fly=0;if(!moving){lon=lo;lat=from.la;from=null;fly=1;paint()}else wake()};
const tick=t=>{raf=0;if(!moving||!seen)return;if(from){const u=Math.min(1,Math.max(0,(t-from.t)/ms)),e=u*u*(3-2*u);fly=e;lon=from.lon+from.dl*e;lat=from.lat+(from.la-from.lat)*e;if(u===1){lon=((lon%360)+360)%360;from=null;next=t+4200}paint()}else if(tour&&!drag&&t>next)go((cur+1)%P.length);raf=requestAnimationFrame(tick)};
const wake=()=>{if(!raf&&moving&&seen)raf=requestAnimationFrame(tick)};
const hit=e=>{const b=cv.getBoundingClientRect(),x=e.clientX-b.left,y=e.clientY-b.top;let best=-1,d=22;P.forEach((p,i)=>{const v=turn(p.v);if(v[2]<.08)return;const q=px(v),h=Math.hypot(q[0]-x,q[1]-y);if(h<d){d=h;best=i}});return best};
cv.addEventListener('pointerdown',e=>{drag={x:e.clientX,y:e.clientY,lon,lat,far:0};from=null;cv.setPointerCapture(e.pointerId)});
cv.addEventListener('pointermove',e=>{if(!drag){cv.style.cursor=hit(e)<0?'grab':'pointer';return}const dx=e.clientX-drag.x,dy=e.clientY-drag.y;drag.far=Math.max(drag.far,Math.hypot(dx,dy));lon=drag.lon-dx/R/RAD;lat=Math.max(-50,Math.min(50,drag.lat+dy/R/RAD));paint()});
const end=e=>{if(!drag)return;const tap=drag.far<7&&e.type==='pointerup';drag=null;next=performance.now()+6000;if(tap){const i=hit(e);if(i>=0)i===cur?onOpen(P[i].id):go(i)}};
cv.addEventListener('pointerup',end);cv.addEventListener('pointercancel',end);
new ResizeObserver(size).observe(cv);new IntersectionObserver(x=>{seen=x[0].isIntersecting;wake()}).observe(cv);
return{visit:i=>{if(i!==cur)go(i);else paint()},step:n=>go((cur+n+P.length)%P.length),play:on=>{moving=on;if(!on&&from){lon=from.lon+from.dl;lat=from.la;from=null;fly=1;paint()}next=performance.now()+4200;wake()},start:i=>{cur=i;from=null;fly=1;[lat,lon]=P[i].at;lat=Math.max(-32,Math.min(38,lat));onFocus(P[i].id);paint()}}};
