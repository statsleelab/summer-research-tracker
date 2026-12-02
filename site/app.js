const state={programs:[],query:"",area:"",deadline:"",sort:"deadline"};
const $=s=>document.querySelector(s);
const clean=s=>(s||"").toLowerCase();
const fmtDate=s=>{
  if(!s) return "TBA / rolling";
  const [y,m,d]=s.split("-").map(Number);
  return new Intl.DateTimeFormat("en-US",{month:"short",day:"numeric",year:"numeric"}).format(new Date(y,m-1,d));
};
const deadlineBadge=p=>{
  if(!p.deadline) return "TBA / rolling";
  const [y,m,d]=p.deadline.split("-").map(Number);
  const days=Math.ceil((new Date(y,m-1,d,23,59,59)-new Date())/86400000);
  if(days<0) return "Deadline passed";
  if(days===0) return "Due today";
  return days+" days left";
};
const node=(tag,cls,text)=>{
  const el=document.createElement(tag);
  if(cls) el.className=cls;
  if(text!==undefined) el.textContent=text;
  return el;
};
function detail(label,value){
  const box=node("div","detail"),b=node("b","",label),s=node("span","",value||"—");
  box.append(b,s); return box;
}
function card(p){
  const el=node("article","card");
  const top=node("div","card-top"),head=node("div"),inst=node("p","institution",p.institution),h=node("h2","",p.program),badge=node("span","badge",deadlineBadge(p));
  head.append(inst,h); top.append(head,badge);
  const details=node("div","details");
  details.append(
    detail("Deadline",fmtDate(p.deadline)+(p.deadline_note?" · "+p.deadline_note:"")),
    detail("Location",p.location),
    detail("Program dates",p.program_dates),
    detail("Stipend",p.stipend),
    detail("Housing",p.housing),
    detail("Travel",p.travel),
    detail("Eligibility",p.citizenship),
    detail("Status",p.status)
  );
  const areas=node("div","areas");
  (p.areas||[]).forEach(a=>areas.append(node("span","tag",a)));
  const link=node("a","", "Official program page →"); link.href=p.url; link.target="_blank"; link.rel="noopener";
  el.append(top,details,areas,link); return el;
}
function render(){
  let rows=state.programs.filter(p=>{
    const hay=clean([p.institution,p.program,p.location,...(p.areas||[])].join(" "));
    const q=!state.query||hay.includes(clean(state.query));
    const a=!state.area||(p.areas||[]).includes(state.area);
    const d=!state.deadline||(state.deadline==="dated"?!!p.deadline:!p.deadline);
    return q&&a&&d;
  });
  rows.sort((a,b)=>{
    if(state.sort==="institution") return a.institution.localeCompare(b.institution);
    if(a.deadline&&b.deadline) return a.deadline.localeCompare(b.deadline);
    if(a.deadline) return -1;if(b.deadline) return 1;
    return a.institution.localeCompare(b.institution);
  });
  const out=$("#results"); out.replaceChildren(...rows.map(card));
  $("#empty").hidden=rows.length>0;
  $("#program-count").textContent=rows.length+" of "+state.programs.length+" programs";
}
fetch("./data/programs.json")
  .then(r=>{if(!r.ok) throw new Error("Could not load program data"); return r.json()})
  .then(data=>{
    state.programs=data.programs||[];
    $("#cycle").textContent=data.meta?.cycle||"";
    $("#updated").textContent=data.meta?.last_updated?"Last verified "+data.meta.last_updated:"";
    const areas=[...new Set(state.programs.flatMap(p=>p.areas||[]))].sort();
    areas.forEach(a=>{const o=document.createElement("option");o.value=o.textContent=a;$("#area").append(o)});
    render();
  })
  .catch(err=>{$("#program-count").textContent=err.message;console.error(err)});
$("#search").addEventListener("input",e=>{state.query=e.target.value;render()});
$("#area").addEventListener("change",e=>{state.area=e.target.value;render()});
$("#deadline-filter").addEventListener("change",e=>{state.deadline=e.target.value;render()});
$("#sort").addEventListener("change",e=>{state.sort=e.target.value;render()});
