// The splash page's moving field of uptime ticks (pages.splash), shown while site-switch.txt says off.
(()=>{
const cv=document.querySelector('.field');if(!cv||!cv.getContext)return;
const g=cv.getContext('2d'),still=matchMedia('(prefers-reduced-motion: reduce)').matches;
const TW=5,TH=18,GX=4,GY=14,R=1.5;
let w,h,dpr,cols,rows,phase,speed,lit,bg,onC,last=0;
function tone(v){const p=document.createElement('i');p.style.color='var('+v+')';document.body.append(p);const c=getComputedStyle(p).color;p.remove();return c}
function tick(x,c,r){x.beginPath();x.roundRect?x.roundRect(c*(TW+GX),r*(TH+GY),TW,TH,R):x.rect(c*(TW+GX),r*(TH+GY),TW,TH);x.fill()}
function setup(){
dpr=Math.min(devicePixelRatio||1,2);w=innerWidth;h=innerHeight;cv.width=w*dpr;cv.height=h*dpr;
cols=Math.ceil(w/(TW+GX))+1;rows=Math.ceil(h/(TH+GY))+1;const n=cols*rows;
phase=new Float32Array(n);speed=new Float32Array(n);lit=new Uint8Array(n);
for(let i=0;i<n;i++){phase[i]=Math.random()*6.283;speed[i]=.35+Math.random()*.9;lit[i]=Math.random()<.16?1:0}
onC=tone('--tick');bg=document.createElement('canvas');bg.width=cv.width;bg.height=cv.height;
const b=bg.getContext('2d');b.scale(dpr,dpr);b.fillStyle=tone('--off');
for(let r=0;r<rows;r++)for(let c=0;c<cols;c++)tick(b,c,r)}
function frame(t){
g.setTransform(1,0,0,1,0,0);g.clearRect(0,0,cv.width,cv.height);g.drawImage(bg,0,0);
g.setTransform(dpr,0,0,dpr,0,0);g.fillStyle=onC;
const s=t/1000,front=(s*16)%(cols+rows*1.2+40)-20;
for(let r=0;r<rows;r++)for(let c=0;c<cols;c++){const i=r*cols+c;let a=0;
if(lit[i]){const v=Math.sin(s*speed[i]+phase[i]);a=v>0?v*v*v*.9:0}
const d=c+r*1.2-front;if(d>-7&&d<7)a=Math.max(a,(1-Math.abs(d)/7)*.5);
if(a>.02){g.globalAlpha=a;tick(g,c,r)}}
g.globalAlpha=1}
function loop(t){if(t-last>33){frame(t);last=t}requestAnimationFrame(loop)}
setup();if(still)frame(5000);else requestAnimationFrame(loop);
let z;addEventListener('resize',()=>{clearTimeout(z);z=setTimeout(()=>{setup();if(still)frame(5000)},150)});
matchMedia('(prefers-color-scheme: dark)').addEventListener('change',()=>{setup();if(still)frame(5000)});
})();
