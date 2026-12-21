import {api,connectionHelp} from "../lib/api";
import {useEffect,useId,useRef,useState} from "react";
import {Activity, ArrowDownToLine, Minus, Plus, Play, Square, AlertTriangle} from "lucide-react";

type EventRow = {id:number;text:string;kind?:string;src?:number;dst?:number;latency_ms?:number};
type RecordRow = {index:number;pid:number;alive:boolean;cpu:number|null;memory:number|null;status:string|null};
type Snapshot = {session:number;running:boolean;workers:number;mechanism:string;armed:boolean;status:string;alert:string;blocked:number[];waits:{index:number;held:string;requested:string}[];records:RecordRow[];count:number;elapsed:number;throughput:number;latency_ms:number;last_id:number;events:EventRow[]};
type Packet = EventRow & {received:number};
const initial:Snapshot={session:0,running:false,workers:4,mechanism:"pipe",armed:false,status:"Idle",alert:"",blocked:[],waits:[],records:[],count:0,elapsed:0,throughput:0,latency_ms:0,last_id:0,events:[]};
const names:Record<string,string>={pipe:"Pipe",queue:"Message queue",shared:"Shared memory"};
async function request(path:string,body?:object){
 return api<Snapshot>("live/"+path,body);
}
function positions(n:number){
 return Array.from({length:n},(_,i)=>{const angle=-Math.PI/2+(n===4? -Math.PI/4:0)+2*Math.PI*i/n;return {x:310+210*Math.cos(angle),y:160+115*Math.sin(angle)}});
}
function Flow({count,snapshot,packets}:{count:number;snapshot:Snapshot;packets:Packet[]}){
 const uid=useId();const points=positions(count);
 return <svg className="live-flow" viewBox="0 0 620 320" role="img" aria-label="Live IPC process graph with delivered message packets">
 <defs><pattern id={uid+"grid"} width="18" height="18" patternUnits="userSpaceOnUse"><circle cx="1" cy="1" r="0.8" fill="#333"/></pattern><marker id={uid+"arrow"} markerWidth="7" markerHeight="7" refX="6" refY="3" orient="auto"><path d="M0 0 L6 3 L0 6" fill="#ff713e"/></marker><marker id={uid+"wait"} markerWidth="7" markerHeight="7" refX="6" refY="3" orient="auto"><path d="M0 0 L6 3 L0 6" fill="#ff6262"/></marker></defs>
 <rect width="620" height="320" fill={"url(#"+uid+"grid)"}/>
 {snapshot.running&&packets.map(p=>{const a=points[p.src!],b=points[p.dst!];if(!a||!b)return null;const dx=b.x-a.x,dy=b.y-a.y,d=Math.hypot(dx,dy);const x1=a.x+dx/d*39,y1=a.y+dy/d*30,x2=b.x-dx/d*42,y2=b.y-dy/d*32;return <g key={snapshot.session+"-"+p.id}><line x1={x1} y1={y1} x2={x2} y2={y2} stroke="#ff713e" strokeWidth="1.6" opacity=".65" markerEnd={"url(#"+uid+"arrow)"}/><circle cx={0} cy={0} r="5" fill="#ffd2a4" className="live-packet"><animateMotion path={`M ${x1} ${y1} L ${x2} ${y2}`} dur="0.85s" fill="freeze"/></circle></g>})}
 {snapshot.running&&snapshot.waits.map(w=>{const other=snapshot.waits.find(v=>v.held===w.requested);const a=points[w.index],b=other&&points[other.index];if(!a||!b)return null;const dx=b.x-a.x,dy=b.y-a.y,d=Math.hypot(dx,dy);const mx=(a.x+b.x)/2-dy/d*45,my=(a.y+b.y)/2+dx/d*45;return <path key={w.index} d={`M ${a.x+dx/d*40} ${a.y+dy/d*30} Q ${mx} ${my} ${b.x-dx/d*44} ${b.y-dy/d*34}`} fill="none" stroke="#ff6262" strokeWidth="2" strokeDasharray="6 5" markerEnd={"url(#"+uid+"wait)"}/>})}
 {points.map((p,i)=>{const waiting=snapshot.running&&snapshot.blocked.includes(i),running=snapshot.running&&snapshot.records.some(r=>r.index===i&&r.alive);const color=waiting?"#ff6262":running?"#ff6d39":"#606060";return <g key={i} transform={`translate(${p.x} ${p.y})`}><rect x="-42" y="-30" width="84" height="60" rx="6" fill={waiting?"#32191b":running?"#261a14":"#161616"} stroke={color} strokeWidth="1.6"/><circle cx="-29" cy="-18" r="3" fill={color}/><text y="0" fill="#f4f4f4" textAnchor="middle" fontSize="19" fontWeight="700" fontFamily="monospace">P{i}</text><text y="17" fill={color} textAnchor="middle" fontSize="10" fontFamily="monospace">{waiting?"WAITING":running?"RUNNING":snapshot.running?"STARTING":"IDLE"}</text></g>})}
 </svg>
}
export default function LiveSimulator(){
 const [snap,setSnap]=useState(initial),[workers,setWorkers]=useState(4),[mechanism,setMechanism]=useState("pipe"),[armed,setArmed]=useState(false),[busy,setBusy]=useState(false),[error,setError]=useState(""),[connected,setConnected]=useState(false),[packets,setPackets]=useState<Packet[]>([]);
 const state=useRef(initial),pending=useRef(false),generation=useRef(0),timeline=useRef<HTMLDivElement>(null);
 function apply(next:Snapshot,full=false){
  const previous=state.current,changed=next.session!==previous.session;
  const events=full||changed?next.events:[...previous.events,...next.events.filter(e=>e.id>previous.last_id)];
  const combined={...next,events:events.slice(-2000)};state.current=combined;setSnap(combined);setConnected(true);
  if(next.running){
   setWorkers(next.workers);setMechanism(next.mechanism);setArmed(next.armed);
   const fresh=next.events.filter(e=>e.kind==="delivery"&&(changed||e.id>previous.last_id)).slice(-16).map(e=>({...e,received:Date.now()}));
   setPackets(old=>[...(changed?[]:old.filter(e=>Date.now()-e.received<1200)),...fresh].slice(-16));
  }else{setPackets([]);if(previous.running)setArmed(false)}
 }
 useEffect(()=>{let stopped=false;let timer:number;
  async function poll(){const epoch=generation.current;
   if(!pending.current)try{const previous=state.current;const next=await request("status?session="+previous.session+"&after="+previous.last_id);
    if(!stopped&&epoch===generation.current&&!pending.current){apply(next)}
   }catch{if(!stopped){setConnected(false)}}
   if(!stopped)timer=window.setTimeout(poll,300);
  }poll();return()=>{stopped=true;clearTimeout(timer)}
 },[]);
 useEffect(()=>{if(timeline.current)timeline.current.scrollTop=timeline.current.scrollHeight},[snap.last_id,snap.session]);
 async function action(start:boolean){if(pending.current)return;pending.current=true;generation.current++;setBusy(true);setError("");
  try{const next=await request(start?"start":"stop",start?{workers,mechanism,deadlock:armed}:{});apply(next,true)}
  catch(e){setError(e instanceof Error?e.message:String(e))}
  finally{pending.current=false;setBusy(false)}
 }
 function exportLog(){const url=URL.createObjectURL(new Blob([snap.events.map(e=>e.text).join("\n")+"\n"],{type:"text/plain"}));const a=document.createElement("a");a.href=url;a.download="ipc-nexus-live-log.txt";a.click();setTimeout(()=>URL.revokeObjectURL(url),1000)}
 const locked=snap.running||busy,count=snap.running?snap.workers:workers;
 return <div className="live-simulator">
 <div className="live-toolbar"><div className="live-control"><span>PROCESSES</span><div className="live-stepper"><button aria-label="Decrease processes" disabled={locked||workers<=2} onClick={()=>{setWorkers(v=>v-1);if(workers<=4)setArmed(false)}}><Minus size={14}/></button><strong>{workers}</strong><button aria-label="Increase processes" disabled={locked||workers>=8} onClick={()=>setWorkers(v=>v+1)}><Plus size={14}/></button></div></div>
 <label className="live-control">IPC TRANSPORT<select aria-label="IPC transport" disabled={locked} value={mechanism} onChange={e=>{setMechanism(e.target.value);setArmed(false)}}>{Object.entries(names).map(([key,name])=><option key={key} value={key}>{name}</option>)}</select></label>
 <button className="run live-button" disabled={locked||!connected} onClick={()=>action(true)}><Play size={15}/>Start</button><button className="secondary live-button live-stop" disabled={!snap.running||busy} onClick={()=>action(false)}><Square size={14}/>Stop</button>
 <button className="secondary live-button" aria-pressed={armed} title="Arm before starting with Shared memory and at least four processes" disabled={locked||mechanism!=="shared"||workers<4} onClick={()=>setArmed(v=>!v)}><AlertTriangle size={15}/>{armed?"Deadlock armed":"Force deadlock"}</button><button className="secondary live-button live-export" disabled={!snap.events.length} onClick={exportLog}><ArrowDownToLine size={14}/>Export log</button></div>
 {error&&<p className="live-alert" role="alert">{error}</p>}{!connected&&<p className="live-alert">{connectionHelp}</p>}
 <div className="live-grid"><section className="live-panel"><header><div><h3>Live IPC Flow</h3><p>Confirmed process-to-process deliveries</p></div><span className={snap.running?"live-status active":"live-status"}><i/>{snap.running?"LIVE":"STANDBY"}</span></header><Flow count={count} snapshot={snap} packets={packets}/><div className="live-graph-footer">{snap.running?names[snap.mechanism]+" · arrows follow actual received messages":"Select a transport and press Start."}<span>{count} WORKERS</span></div>{snap.waits.length>0&&<div className="live-locks">{snap.waits.map(w=><div key={w.index}>P{w.index} holds Lock {w.held} · waits for {w.requested}</div>)}</div>}</section>
 <section className="live-panel"><header><div><h3>CPU &amp; Process Monitor</h3><p>OS readings sampled every second</p></div><Activity size={18} color="#ff6d39"/></header>
 <div className="live-records">{snap.running?snap.records.map(r=><div className="live-record" key={r.index}><div><strong>P{r.index}</strong><span>PID {r.pid}</span><span className="live-cpu">CPU {r.cpu===null?"—":r.cpu.toFixed(1)+"%"}</span></div><div className="live-bar"><i style={{width:Math.min(100,r.cpu??0)+"%"}}/></div><div><span>RSS {r.memory===null?"—":r.memory.toFixed(1)+" MiB"}</span><span className={snap.blocked.includes(r.index)?"live-waiting":"live-alive"}>{snap.blocked.includes(r.index)?"Waiting · ":""}OS: {r.status??"sampling"} · {r.alive?"Alive":"Exited"}</span></div></div>):<p className="muted">Start the simulation to see live worker readings.</p>}</div>
 <div className="live-metrics"><h4>LIVE IPC METRICS</h4><div><span>Throughput</span><strong>{snap.throughput.toFixed(1)} <small>msg/s</small></strong></div><div><span>Avg. latency</span><strong>{snap.latency_ms.toFixed(2)} <small>ms</small></strong></div><div><span>Delivered</span><strong>{snap.count}</strong></div><p>{snap.status}</p></div></section></div>
 <section className="live-panel live-timeline"><header><div><h3>Event Timeline</h3><p>Actual worker events and message receipts</p></div><span className="muted">{snap.events.length} retained entries</span></header><div ref={timeline} className="live-log" aria-label="Event log">{snap.events.length?snap.events.map(e=><div key={snap.session+"-"+e.id} className={e.kind==="deadlock"||e.kind==="wait"?"live-log-alert":e.kind==="delivery"?"live-log-delivery":""}>{e.text}</div>):<div>Welcome to IPC Nexus. Waiting for simulation...</div>}</div>{snap.alert&&<div className="live-alert" role="alert"><AlertTriangle size={16}/>{snap.alert}</div>}</section>
 </div>
}
