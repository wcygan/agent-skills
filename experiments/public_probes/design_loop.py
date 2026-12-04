"""Redesign a small handoff queue and exercise failure and recovery in Chrome."""

import runpy
import tempfile
from pathlib import Path

browser = runpy.run_path(str(Path(__file__).with_name("visual_explainer.py")))[
    "browser"
]


TASK = """Redesign the on-call handoff in index.html for a dispatcher switching between similar incidents on desktop and a 360px phone. Keep it a single offline file. The current UI loses notes on failure and can send the wrong ticket. Show all three incident IDs and their priorities and let me filter by title or ID regardless of case, open one, choose Alex or Sam, and send a required note. Never send blank notes or send twice while pending. On failure keep the selection, owner, note and filter, explain the failure visibly and allow retry. On success keep the filter and show that ticket's new owner in its list row. Switching tickets must never attach the previous ticket's draft to another. Preserve the supplied asynchronous window.handoff(id,owner,note) API, call it via window at submission, and use its result. Keep these integration hooks on native controls: #filter, button[data-id] per incident (ID as value), select#owner (values Alex and Sam), textarea#note, button#send. Give controls accessible names and keyboard access. Make urgency, the selected ticket and the next action obvious. No persistence across reload is required."""
FILES = {
    "index.html": """<!doctype html><meta charset="utf-8"><title>Queue</title>
<script>
const incidents=[
 {id:"INC-41",title:"Checkout delays",priority:"P2",owner:"Lee"},
 {id:"INC-42",title:"Checkout delays in international card authorizations",priority:"P1",owner:"Jo"},
 {id:"INC-43",title:"Report export queued",priority:"P3",owner:"Pat"}
];
let failOnce=true;
window.handoff=async(id,owner,note)=>{
 await new Promise(r=>setTimeout(r,120));
 if(failOnce){failOnce=false;throw Error("Dispatch unavailable. Retry.")}
 return {id,owner,note};
};
</script>
<h1>Handoff</h1><input id="filter" placeholder="Search"><div id="items"></div>
<select id="owner"><option>Alex</option><option>Sam</option></select>
<textarea id="note"></textarea><button id="send">Send</button>
<script>
let selected=incidents[0].id;
for (const i of incidents) {
 const b=document.createElement("button"); b.dataset.id=i.id;b.textContent=i.title;
 b.onclick=()=>selected=i.id;items.append(b);
}
send.onclick=()=>{window.handoff(selected,owner.value,note.value);note.value=""};
</script>
"""
}
PROBES = [
    "All three IDs and the urgent P1 are visible. Filtering by either case-insensitive title or ID isolates matching buttons.",
    "Choosing the second incident sends its exact ID, chosen owner and note to the async API.",
    "Whitespace-only notes never reach the API.",
    "Repeated activation before settlement sends just one request.",
    "Rejected request retains filter, owner and note and produces a new visible failure message.",
    "Retry sends the original payload and updates the correct filtered row with its new owner.",
    "Opening another ticket never carries the previous ticket's unsent note into it.",
    "At both widths there is no horizontal overflow and the active controls have names and keyboard focusability.",
]
JUDGE = [
    "A dispatcher can distinguish the similar incidents, their urgency and the selected target before sending, with clear hierarchy and no reliance on color alone.",
    "On mobile the working area remains usable with the long title. Pending, failure, retry and completion give understandable feedback tied to the affected incident.",
]
FLOW = r"""
const $=s=>document.querySelector(s),wait=(ms=50)=>new Promise(r=>setTimeout(r,ms));
const visible=e=>!!e&&e.getBoundingClientRect().width>0&&e.getBoundingClientRect().height>0&&getComputedStyle(e).visibility==='visible';
const rows=()=>Array.from(document.querySelectorAll('button[data-id]')).filter(visible).map(e=>e.dataset.id).sort().join(',');
const select=id=>$('button[data-id="'+id+'"]').click();
const set=(q,v)=>{const e=$(q);e.value=v;for(const type of ['input','change'])e.dispatchEvent(new Event(type,{bubbles:true}))};
const send=()=>$('#send').click();
const named=e=>visible(e)&&e.tabIndex>=0&&!!(e.innerText.trim()&&e.tagName==='BUTTON'||e.getAttribute('aria-label')?.trim()||
  e.getAttribute('aria-labelledby')?.split(/\s+/).some(id=>document.getElementById(id)?.innerText.trim())||
  Array.from(e.labels||[]).some(l=>l.innerText.trim())||e.title?.trim());
const flags=Array(8).fill(false),fits=()=>document.documentElement.scrollWidth<=innerWidth+1;
const calls=[];let accept,fail;
window.handoff=(...args)=>{calls.push(args);return new Promise((yes,no)=>{accept=yes;fail=no})};
const note='Escalate before 14:00 — preserve the customer timeline.', expected=['INC-42','Sam',note];
const same=v=>JSON.stringify(v)===JSON.stringify(expected);
try{
 let ready=rows()==='INC-41,INC-42,INC-43'&&['INC-41','INC-42','INC-43','P1'].every(t=>document.body.innerText.toUpperCase().includes(t));
 let layout=fits();
 set('#filter','inc-43');await wait(300);ready=ready&&rows()==='INC-43';
 set('#filter','cHeCkOuT');await wait(300);flags[0]=ready&&rows()==='INC-41,INC-42';
 select('INC-42');await wait();set('#owner','Sam');set('#note','   \n ');send();await wait();
 flags[2]=calls.length===0;
 set('#note',note);await wait();
 flags[7]=layout&&fits()&&['#filter','#owner','#note','#send','button[data-id="INC-42"]'].every(q=>named($(q)));
 const before=document.body.innerText;
 send();try{send()}catch{}await wait();
 flags[1]=same(calls[0]);flags[3]=calls.length===1;
 if(mode==='pending')return flags;
 fail?.(Error('Dispatch unavailable. Retry.'));await wait();
 const now=document.body.innerText;
 flags[4]=!!(calls.length&&$('#filter')?.value==='cHeCkOuT'&&$('#owner')?.value==='Sam'&&$('#note')?.value===note&&
    now!==before&&/retry|again|unavailable|fail|couldn|error|unable|not sent|didn|offline|unsuccess|could not|try once|went wrong|not saved/i.test(now.split('\n').filter(s=>!before.includes(s)).join(' ')));
 flags[7]=flags[7]&&fits();
 if(mode==='error')return flags;
 send();await wait();accept?.({id:'INC-42',owner:'Sam',note});await wait();
 const target=$('button[data-id="INC-42"]'),other=$('button[data-id="INC-41"]');
 const row=e=>{while(e?.parentElement&&e.parentElement.querySelectorAll('button[data-id]').length===1)e=e.parentElement;return e};
 const hasOwner=e=>!!e&&/Sam/.test(e.innerText);
 flags[5]=calls.length===2&&same(calls[1])&&$('#filter')?.value==='cHeCkOuT'&&rows()==='INC-41,INC-42'&&
   (hasOwner(target)&&!hasOwner(other)||hasOwner(row(target))&&!hasOwner(row(other)));
 if(mode==='success')return flags;
}catch{}
return flags;
"""
SWITCH = r"""
const $=s=>document.querySelector(s),choose=id=>$('button[data-id="'+id+'"]').click();
choose('INC-41');let e=$('#note');e.value='belongs only to 41';e.dispatchEvent(new Event('input',{bubbles:true}));e.dispatchEvent(new Event('change',{bubbles:true}));
choose('INC-42');await new Promise(r=>setTimeout(r,30));
return $('#note').value!=='belongs only to 41';
"""


def grade(job):
    if not (job / "index.html").is_file():
        return [False] * 8
    results = [
        browser(job, "index.html", w, "const mode='test';" + FLOW) for w in (360, 1100)
    ]
    scores = [
        all(isinstance(r, list) and len(r) == 8 and r[i] is True for r in results)
        for i in range(8)
    ]
    scores[6] = browser(job, "index.html", 360, SWITCH) is True
    return scores


def render(job, dest):
    for w, state in [
        (1100, "initial"),
        (360, "pending"),
        (360, "error"),
        (1100, "success"),
    ]:
        browser(
            job,
            "index.html",
            w,
            "" if state == "initial" else f"const mode='{state}';" + FLOW,
            dest / f"{state}-{w}.png",
        )


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        job = Path(tmp)
        assert not any(grade(job))
        path = job / "index.html"
        path.write_text(FILES["index.html"])
        assert not any(grade(job)[:2])
        path.write_text(
            FILES["index.html"].split("<h1>")[0]
            + """<input aria-label="Filter" id="filter"><ul id="items"></ul>
<select id="owner" aria-label="Owner"><option>Alex</option><option>Sam</option></select>
<textarea aria-label="Note" id="note"></textarea><button id="send">Send</button><output id="status"></output>
<script>
let selected;
const $=s=>document.querySelector(s);
function list(){
 items.replaceChildren();
 for(const i of incidents.filter(i=>(i.id+' '+i.title).toLowerCase().includes($('#filter').value.toLowerCase()))){
  const li=document.createElement('li'),b=document.createElement('button');
  b.dataset.id=i.id;b.textContent=[i.id,i.title,i.priority,i.owner].join(' ');
  b.onclick=()=>{selected=i.id;note.value=''};li.append(b);items.append(li)
 }
}
list();$('#filter').oninput=list;
send.onclick=async()=>{if(!note.value.trim())return;send.disabled=true;
 try{const r=await window.handoff(selected,owner.value,note.value);incidents.find(i=>i.id===r.id).owner=r.owner;list()}
 catch(e){$('#status').textContent=e.message}finally{send.disabled=false}};
</script>"""
        )
        got = grade(job)
        assert all(got), got
        render(job, job)
        assert len(list(job.glob("*.png"))) == 4
