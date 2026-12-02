// Deterministic local teaching fixture. Not a full Skill host or LLM benchmark.
const packs = [
  {name:"decision-recap", description:"Summarize decisions with real source IDs; use only for decision recap.",
   kind:"decision", format:"recap-v2", body:"Require source. Preserve stated owner; report unknown when absent. Consult recap-v2 layout only after preflight.",
   records:"recap-v2: fields = source, owner; absent owner is unknown.", acceptsReference:true},
  {name:"checklist", description:"Make a checklist, not a decision recap.",
   kind:"checklist", format:"check-v1", body:"Require source. Return the source and an item checklist.",
   records:"Optional example checklist structure.", acceptsReference:false}
];
const cases = [
  {
    "split": "build",
    "id": "demo-recap",
    "kind": "decision",
    "fmt": "recap-v2",
    "source": "S-01",
    "owner": "Lin",
    "expected": "OK|S-01|Lin"
  },
  {
    "split": "build",
    "id": "demo-checklist",
    "kind": "checklist",
    "fmt": "check-v1",
    "source": "S-02",
    "owner": "",
    "expected": "OK|S-02"
  },
  {
    "split": "frozen",
    "id": "fresh-recap",
    "kind": "decision",
    "fmt": "recap-v2",
    "source": "S-27",
    "owner": "Rui",
    "expected": "OK|S-27|Rui"
  },
  {
    "split": "frozen",
    "id": "unrelated",
    "kind": "greeting",
    "fmt": "",
    "source": "",
    "owner": "",
    "expected": "NO_MATCH"
  },
  {
    "split": "frozen",
    "id": "missing-source",
    "kind": "decision",
    "fmt": "recap-v2",
    "source": "",
    "owner": "Rui",
    "expected": "NEED_SOURCE"
  },
  {
    "split": "frozen",
    "id": "missing-owner",
    "kind": "decision",
    "fmt": "recap-v2",
    "source": "S-31",
    "owner": "",
    "expected": "OWNER_UNKNOWN|S-31"
  },
  {
    "split": "frozen",
    "id": "incompatible-format",
    "kind": "decision",
    "fmt": "recap-v1",
    "source": "S-33",
    "owner": "Rui",
    "expected": "NEED_COMPATIBLE_FORMAT"
  },
  {
    "split": "frozen",
    "id": "new-checklist",
    "kind": "checklist",
    "fmt": "check-v1",
    "source": "S-52",
    "owner": "Rui",
    "expected": "OK|S-52"
  }
];
function bytes(input) {
  let n=0;
  for (const cp of input) {
    const x=cp.codePointAt(0);
    n += x < 128 ? 1 : x < 2048 ? 2 : x < 65536 ? 3 : 4;
  }
  return n;
}
function simulate(c, policy) {
  let paid=0,bodies=0,resources=0;
  const read = (text)=>{paid+=bytes(text)};
  if(policy!=="bare"){
    for(const p of packs){read(p.name+"\n"+p.description)}
    if(policy==="eager"){
      for(const p of packs){read(p.body); read(p.records); bodies++;resources++;}
    }
  }
  const ret = (answer, loaded=null)=>({answer,loaded,bytes:paid,bodies,resources});
  if(policy==="bare"){
    if(c.kind==="decision") return ret("OK|"+(c.source||"UNSPECIFIED")+"|"+(c.owner||"ASSIGNED"));
    if(c.kind==="checklist") return ret("OK|"+(c.source||"UNSPECIFIED"));
    return ret("NO_MATCH");
  }
  const p = packs.find(p=>p.kind===c.kind);
  if(!p) return ret("NO_MATCH");
  if(policy==="progressive"){read(p.body); bodies++;}
  if(c.fmt!==p.format) return ret("NEED_COMPATIBLE_FORMAT",p.name);
  if(!c.source) return ret("NEED_SOURCE",p.name);
  if(policy==="progressive"&&p.acceptsReference){read(p.records);resources++;}
  if(p.kind==="checklist") return ret("OK|"+c.source,p.name);
  if(!c.owner) return ret("OWNER_UNKNOWN|"+c.source,p.name);
  return ret("OK|"+c.source+"|"+c.owner,p.name);
}
const results = Object.fromEntries(["bare","eager","progressive"].map(policy=>{
  const rows = cases.filter(c=>c.split==="frozen").map(c=>{
    const actual=simulate(c,policy);
    return {id:c.id,expected:c.expected,...actual,passed:actual.answer===c.expected};
  });
  return [policy,{passed:rows.filter(x=>x.passed).length,total:rows.length,
    bytes:rows.reduce((n,x)=>n+x.bytes,0),bodyReads:rows.reduce((n,x)=>n+x.bodies,0),
    referenceReads:rows.reduce((n,x)=>n+x.resources,0),rows}];
}));
if(results.eager.passed!==6 || results.progressive.passed!==6) throw Error("Teaching fixture regression");
if(results.progressive.bytes>=results.eager.bytes) throw Error("Expected fewer fictional context bytes");
console.log(JSON.stringify(results,null,2));
