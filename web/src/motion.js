export function mountMotion(){
const landingRoot=document.getElementById("nx-motion");



(()=>{const r=document.getElementById("nx-motion");const play=r.querySelector("#nxm-replay");const artworks=[r.querySelector(".hero-art"),...r.querySelectorAll(".visual")];function restart(art){art.classList.remove("motion-active");const els=art.querySelectorAll(".trace,.signal,.pulse,.bar");for(const el of els)el.style.animationName="none";void art.offsetWidth;for(const el of els)el.style.removeProperty("animation-name");art.classList.add("motion-active");}if("IntersectionObserver" in window){const observer=new IntersectionObserver(entries=>{for(const entry of entries){if(entry.isIntersecting){restart(entry.target);}else{entry.target.classList.remove("motion-active");}}},{threshold:0.15});for(const art of artworks)observer.observe(art);}else{for(const art of artworks)restart(art);}play.addEventListener("click",()=>{for(const art of artworks)restart(art);});let n=0,busy=false;const run=r.querySelector("#nxm-send"),graph=r.querySelector("#nxm-graph"),status=r.querySelector("#nxm-status"),mode=r.querySelector("#nxm-mode");for(const b of r.querySelectorAll("[data-kind]")){b.addEventListener("click",()=>{if(busy)return;mode.textContent=b.dataset.kind;for(const x of r.querySelectorAll("[data-kind]"))x.setAttribute("aria-pressed",String(x===b));});}run.addEventListener("click",async()=>{if(busy)return;busy=true;run.disabled=true;status.textContent="Starting IPC workers…";try{const selected=r.querySelector("[data-kind][aria-pressed=true]").dataset.kind;const mechanism=selected==="Shared"?"shared":selected.toLowerCase();const response=await fetch("/api/simulator",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({mechanism,workers:2,src:0,dst:1,data:"Hello from IPC Nexus"})});const result=await response.json();if(!response.ok)throw new Error(typeof result.detail==="string"?result.detail:"IPC request failed.");if(!result.messages.length)throw new Error("No confirmed delivery.");graph.classList.add("sending");status.textContent="Confirmed delivery · replaying event";await new Promise(resolve=>setTimeout(resolve,1450));n+=result.messages.length;status.textContent="Received · "+n+" delivered";}catch(e){status.textContent=e.message||"Cannot reach the local API."; }finally{graph.classList.remove("sending");run.disabled=false;busy=false;}});})();


(()=>{const root=document.getElementById("nx-motion"),hero=root.querySelector(".hero"),canvas=root.querySelector(".nxm-binary"),ctx=canvas.getContext("2d");if(!ctx)return;
let w=0,h=0,visible=true,frame=0,last=0;const reduced=window.matchMedia("(prefers-reduced-motion: reduce)");const stepX=8,stepY=12;
function size(){const b=hero.getBoundingClientRect();w=b.width;h=b.height;const dpr=Math.min(window.devicePixelRatio||1,2);canvas.width=Math.round(w*dpr);canvas.height=Math.round(h*dpr);ctx.setTransform(dpr,0,0,dpr,0,0);draw(0);}
function draw(t){ctx.clearRect(0,0,w,h);ctx.font="10px monospace";ctx.textAlign="center";ctx.textBaseline="middle";const cols=Math.ceil(w/stepX),rows=Math.ceil(h/stepY);for(let y=0;y<rows;y++){for(let x=0;x<cols;x++){const px=x*stepX+4,py=y*stepY+6,phase=x*.091+y*.14+t*.0008;const wave=.5+.5*Math.sin(phase+Math.sin(x*.05-y*.11)*2.8);const wide=.5+.5*Math.sin(x*.032-y*.084+t*.00045);const glow=Math.pow(wave*wide,1.4);const right=.23+.77*Math.pow(px/Math.max(w,1),.7);const a=(.11+glow*.7)*right;const hot=glow>.23;ctx.fillStyle=hot?"rgba(255,89,43,"+a+")":"rgba(139,139,139,"+(.21+glow*.35)*right+")";const code=(x*13+y*7+Math.floor(t/470+(x%7)*.24))%11;ctx.fillText(code<5?"0":"1",px,py);}}}
function animate(t){if(!visible||reduced.matches){frame=0;return;}if(t-last>40){draw(t);last=t;}frame=requestAnimationFrame(animate);}
function start(){if(!frame&&visible&&!reduced.matches)frame=requestAnimationFrame(animate);}
function stop(){if(frame)cancelAnimationFrame(frame);frame=0;}
size();if("ResizeObserver" in window)new ResizeObserver(size).observe(hero);else window.addEventListener("resize",size);
if("IntersectionObserver" in window){new IntersectionObserver(entries=>{visible=entries[0].isIntersecting;if(visible)start();else stop();},{threshold:.01}).observe(hero);}
reduced.addEventListener?.("change",()=>{if(reduced.matches){stop();draw(0);}else start();});start();
})();


(()=>{
 const root=document.getElementById("nx-motion"),canvas=root.querySelector("#nxm-shape-morph"),holder=canvas.parentElement,ctx=canvas.getContext("2d");if(!ctx)return;
 const N=2320,TAU=Math.PI*2; let seed=1927;
 function rnd(){seed=(1664525*seed+1013904223)>>>0;return seed/4294967296;}
 const dots=Array.from({length:N},()=>({a:rnd(),b:rnd(),c:rnd(),d:rnd(),e:rnd()}));
 const lerp=(a,b,t)=>a+(b-a)*t;
 const vertices=[];for(let x of [-1,1])for(let y of [-1,1])for(let z of [-1,1])vertices.push([x,y,z]);
 const edges=[];for(let i=0;i<8;i++)for(let j=i+1;j<8;j++)if(vertices[i].filter((v,k)=>v!==vertices[j][k]).length===1)edges.push([vertices[i],vertices[j]]);
 const cube=dots.map(p=>{const [a,b]=edges[Math.min(11,Math.floor(p.a*12))];const axis=a.findIndex((v,i)=>v!==b[i]),cross=[0,1,2].filter(i=>i!==axis),r=.155*Math.sqrt(p.c),theta=p.d*TAU,pt=a.map((v,i)=>lerp(v,b[i],p.b)*.89);pt[cross[0]]+=r*Math.cos(theta);pt[cross[1]]+=r*Math.sin(theta);return pt;});
 const hubs=[[0,0,0],[0,-1.15,0],[0,1.15,0],[-1.25,.15,.2],[1.25,-.15,-.2],[-.72,-.55,-.9],[.72,.55,.9]];
 const network=dots.map(p=>{let h=hubs[Math.min(6,Math.floor(p.a*7))];if(p.e<.16){let v=lerp(.12,.87,p.b);return h.map((x,i)=>x*v+(p.c-.5)*.05);}let v=p.b*2-1,q=p.c*TAU,rr=.40*Math.cbrt(p.d),f=Math.sqrt(1-v*v);return [h[0]+rr*f*Math.cos(q),h[1]+rr*v,h[2]+rr*f*Math.sin(q)];});
 const layers=dots.map(p=>{let y=(Math.min(2,Math.floor(p.a*3))-1)*.69;return[(p.b-.5)*2.4,y+(p.d-.5)*.22,(p.c-.5)*2.4];});
 const torus=dots.map(p=>{let a=p.a*TAU,b=p.b*TAU,rr=.46*Math.sqrt(p.c);return[(.88+rr*Math.cos(b))*Math.cos(a),rr*Math.sin(b),(.88+rr*Math.cos(b))*Math.sin(a)];});
 const targets=[cube,network,layers,torus];
 function project(p,rot){let c=Math.cos(rot),s=Math.sin(rot),x=p[0]*c-p[2]*s,z=p[0]*s+p[2]*c,y=p[1];const tilt=.42;return [x,y*Math.cos(tilt)-z*Math.sin(tilt),y*Math.sin(tilt)+z*Math.cos(tilt)];}
 // Correspondence by projected angle and radius for coherent particle transitions.
 for(const shape of targets){shape.sort((a,b)=>{const pa=project(a,.6),pb=project(b,.6);return Math.atan2(pa[1],pa[0])-Math.atan2(pb[1],pb[0])||Math.hypot(pa[0],pa[1])-Math.hypot(pb[0],pb[1]);});}
 let w=0,h=0,raf=0,visible=true,startTime=0,last=0;const reduced=window.matchMedia("(prefers-reduced-motion: reduce)");
 function resize(){const r=holder.getBoundingClientRect();w=r.width;h=r.height;const dpr=Math.min(window.devicePixelRatio||1,2);canvas.width=Math.round(w*dpr);canvas.height=Math.round(h*dpr);ctx.setTransform(dpr,0,0,dpr,0,0);draw(0);}
 function draw(ms){if(!w||!h)return;ctx.clearRect(0,0,w,h);const phase=(ms/4800)%targets.length,i=Math.floor(phase),frac=phase-i,u=Math.max(0,(frac-.46)/.54),mix=u*u*(3-2*u),angle=.58+Math.sin(ms*.00043)*.26,scale=Math.min(w,h)*.31;const aa=targets[i],bb=targets[(i+1)%targets.length];const projected=[];
 for(let k=0;k<N;k++){const a=aa[k],b=bb[k],d=dots[k],swirl=Math.sin(Math.PI*mix)*.09;const p=[lerp(a[0],b[0],mix)+Math.sin(d.a*TAU+ms*.001)*swirl,lerp(a[1],b[1],mix)+Math.cos(d.b*TAU+ms*.001)*swirl,lerp(a[2],b[2],mix)];let q=project(p,angle);projected.push({x:q[0],y:q[1],z:q[2],d,k});}
 projected.sort((a,b)=>a.z-b.z);
 const glow=ctx.createRadialGradient(w*.5,h*.5,0,w*.5,h*.5,scale*1.7);glow.addColorStop(0,"rgba(255,70,14,.17)");glow.addColorStop(1,"rgba(255,70,14,0)");ctx.fillStyle=glow;ctx.fillRect(0,0,w,h);
 for(const p of projected){const depth=(p.z+1.8)/3.6,light=(.5+.5*Math.sin(p.x*3+p.y*2-ms*.0017+p.z*.65)),perspective=3.8/(3.8-p.z*.32),x=w/2+p.x*scale*perspective,y=h/2+p.y*scale*perspective,z=Math.max(0,Math.min(1,depth)),alpha=.34+.65*z*(.47+.53*light),rad=Math.max(.85,Math.min(2.85,scale*.021))*(.85+.5*z),hot=light>.66&&z>.43;
 ctx.fillStyle=hot?"rgba(255,206,151,"+Math.min(1,alpha+.17)+")":"rgba(255,"+Math.round(68+light*57)+",28,"+alpha+")";
 if(p.d.e<.47){ctx.beginPath();ctx.arc(x,y,rad,0,TAU);ctx.fill();}
 else if(p.d.e<.84){ctx.fillRect(x-rad*.85,y-rad*.85,rad*1.7,rad*1.7);}
 else{ctx.strokeStyle=ctx.fillStyle;ctx.lineWidth=1.05;ctx.beginPath();ctx.moveTo(x-rad,y);ctx.lineTo(x+rad,y);ctx.moveTo(x,y-rad);ctx.lineTo(x,y+rad);ctx.stroke();}
 if(hot&&p.d.a<.13){ctx.fillStyle="rgba(255,97,29,.12)";ctx.beginPath();ctx.arc(x,y,rad*3.8,0,TAU);ctx.fill();}
 }
 }
 function animate(t){if(!visible||reduced.matches){raf=0;return;}if(!startTime)startTime=t;if(t-last>32){draw(t-startTime);last=t;}raf=requestAnimationFrame(animate);}
 function start(){if(!raf&&visible&&!reduced.matches)raf=requestAnimationFrame(animate);}
 function stop(){if(raf)cancelAnimationFrame(raf);raf=0;}
 resize();if("ResizeObserver" in window)new ResizeObserver(resize).observe(holder);else window.addEventListener("resize",resize);
 if("IntersectionObserver" in window)new IntersectionObserver(e=>{visible=e[0].isIntersecting;if(visible)start();else stop();},{threshold:.02}).observe(holder);
 reduced.addEventListener?.("change",()=>{if(reduced.matches){stop();draw(0);}else start();});
 root.querySelector("#nxm-replay").addEventListener("click",()=>{startTime=0;draw(0);start();});start();
})();


(()=>{
const root=document.getElementById("nx-motion"),reduced=window.matchMedia("(prefers-reduced-motion: reduce)");
const sections=[...root.querySelectorAll(".features,.lab,.more")];
for(let index=0;index<sections.length;index++){
 const section=sections[index],canvas=document.createElement("canvas");canvas.className="nxm-circuit-field";canvas.setAttribute("aria-hidden","true");section.prepend(canvas);const ctx=canvas.getContext("2d");if(!ctx)continue;
 let w=0,h=0,paths=[],frame=0,visible=false,last=0;
 const patterns=[
  [[-.02,.07],[.25,.07],[.30,.13],[.76,.13],[.81,.07],[1.03,.07]],
  [[-.03,.33],[.025,.33],[.025,.72],[.075,.82],[.42,.82],[.47,.94],[1.02,.94]],
  [[1.02,.28],[.97,.28],[.97,.59],[.92,.68],[.66,.68],[.60,.79],[.35,.79]],
  [[-.03,.86],[.16,.86],[.24,.96],[.65,.96],[.71,.88],[1.02,.88]],
  [[1.02,.04],[.86,.04],[.80,.18],[.54,.18],[.50,.25],[.36,.25]]
 ];
 function resize(){const b=section.getBoundingClientRect();w=b.width;h=b.height;const dpr=Math.min(window.devicePixelRatio||1,2);canvas.width=Math.round(w*dpr);canvas.height=Math.round(h*dpr);ctx.setTransform(dpr,0,0,dpr,0,0);paths=patterns.map((pattern,i)=>{const p=pattern.map(([x,y])=>[(index%2?1-x:x)*w,y*h]);const lengths=p.slice(1).map((v,j)=>Math.hypot(v[0]-p[j][0],v[1]-p[j][1]));return{p,lengths,total:lengths.reduce((a,b)=>a+b,0),offset:((i*173+index*97)%500),speed:65+i*13};});draw(0);}
 function dotAt(path,dist){let d=dist;for(let j=0;j<path.lengths.length;j++){const len=path.lengths[j];if(d<=len){const a=path.p[j],b=path.p[j+1],t=d/Math.max(len,1);return[a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t];}d-=len;}return path.p[path.p.length-1];}
 function draw(t){ctx.clearRect(0,0,w,h);ctx.lineWidth=.8;for(let i=0;i<paths.length;i++){const path=paths[i];ctx.strokeStyle=i%2?"rgba(145,72,46,.24)":"rgba(126,126,126,.20)";ctx.beginPath();path.p.forEach((p,j)=>j?ctx.lineTo(...p):ctx.moveTo(...p));ctx.stroke();for(let j=1;j<path.p.length-1;j++){const p=path.p[j];ctx.fillStyle="rgba(188,93,55,.26)";ctx.fillRect(p[0]-1.3,p[1]-1.3,2.6,2.6);}
 if(!path.total)continue;const progress=(t*.001*path.speed+path.offset)%(path.total+75);if(progress>path.total)continue;const [x,y]=dotAt(path,progress);const glow=ctx.createRadialGradient(x,y,0,x,y,8);glow.addColorStop(0,"rgba(255,122,61,.75)");glow.addColorStop(1,"rgba(255,74,24,0)");ctx.fillStyle=glow;ctx.fillRect(x-8,y-8,16,16);ctx.fillStyle="#ffc2a0";ctx.beginPath();ctx.arc(x,y,1.65,0,Math.PI*2);ctx.fill();for(let k=1;k<=4;k++){if(progress-k*5<0)break;const pt=dotAt(path,progress-k*5);ctx.fillStyle="rgba(255,85,25,"+(.47*(1-k/5))+")";ctx.beginPath();ctx.arc(pt[0],pt[1],1.2,0,Math.PI*2);ctx.fill();}
 }}
 function animate(t){if(!visible||reduced.matches){frame=0;return;}if(t-last>33){draw(t);last=t;}frame=requestAnimationFrame(animate);}
 function start(){if(!frame&&visible&&!reduced.matches)frame=requestAnimationFrame(animate);}
 function stop(){if(frame)cancelAnimationFrame(frame);frame=0;}
 resize();if("ResizeObserver" in window)new ResizeObserver(resize).observe(section);else window.addEventListener("resize",resize);
 if("IntersectionObserver" in window)new IntersectionObserver(entries=>{visible=entries[0].isIntersecting;if(visible)start();else stop();},{threshold:.01}).observe(section);else {visible=true;start();}
 reduced.addEventListener?.("change",()=>{if(reduced.matches){stop();draw(0);}else start();});
}
})();

}
