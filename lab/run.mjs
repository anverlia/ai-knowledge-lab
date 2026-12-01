import {spawnSync} from 'node:child_process';
import {createHash} from 'node:crypto';
import {readFileSync, writeFileSync, mkdtempSync, existsSync, mkdirSync} from 'node:fs';
import {join} from 'node:path';
import {tmpdir} from 'node:os';
import {performance} from 'node:perf_hooks';
import assert from 'node:assert/strict';

const cases = JSON.parse(readFileSync(new URL('./cases.json', import.meta.url)));
const folder = mkdtempSync(join(tmpdir(), 'anverlia-wiki-'));
const wiki = join(folder, 'wiki');
mkdirSync(wiki);
const raw = join(folder, 'raw');
mkdirSync(raw);
const ms = start => Number((performance.now() - start).toFixed(3));
const hash = text => createHash('sha256').update(text).digest('hex');

function git(args) {
  const run = spawnSync('git', args, {encoding:'utf8',env:{...process.env,LC_ALL:'C',LANG:'C',GIT_PAGER:'cat'}});
  if (run.error || ![0,129].includes(run.status)) throw Error(run.error?.message || run.stderr);
  return (run.stdout + run.stderr).replaceAll('\r\n','\n').trim();
}
const overview = git(['help','-a']).split('\n');
const sources = cases.map(([id, summary, question]) => {
  const line = overview.find(line => line.trim().split(/\s+/)[0] === id);
  assert.ok(line, id);
  const headline = line.trim().slice(id.length).trim();
  const body = headline + '\n' + git(['--no-pager',id,'-h']);
  assert.match(body, /usage: git/i);
  writeFileSync(join(raw,id+'.txt'),body);
  return {id,summary,question,headline,body};
});

function put(path, text) {
  if (existsSync(path) && readFileSync(path,'utf8') === text) return 0;
  writeFileSync(path,text);
  return 1;
}
const pages = new Map();
const ingestion = [];
for (const batch of [sources.slice(0,7),sources.slice(7,14),sources.slice(14),sources]) {
  const start=performance.now();
  let changed=0;
  for (const s of batch) {
    const body=readFileSync(join(raw,s.id+'.txt'),'utf8');
    const page={id:s.id,summary:s.summary,ref:s.id,fingerprint:hash(body),state:'current'};
    pages.set(s.id,page);
    const content=['# git '+s.id,s.summary,'[source](../raw/'+s.id+'.txt)','SHA-256 '+page.fingerprint].join('\n\n');
    changed+=put(join(wiki,s.id+'.md'),content);
  }
  const index=[...pages.keys()].map(id=>'- ['+id+']('+id+'.md)').join('\n');
  const indexChanged=put(join(wiki,'index.md'),index);
  ingestion.push({documents:batch.length,changed,indexChanged,ms:ms(start)});
}
assert.deepEqual(ingestion.map(i=>i.changed),[7,7,6,0]);

const stop=new Set('a an and are by can do each for how i in inside into is it its of on or the them this to two using what where which with'.split(' '));
const words = text => [...new Set((text.toLowerCase().match(/[a-z0-9]+/g)||[]).filter(w=>!stop.has(w)))];
function measure(documents, weighted) {
  const docs=documents.map(d=>({...d,terms:new Set(words(d.text))}));
  const frequency=new Map();
  for (const d of docs) for(const w of d.terms) frequency.set(w,(frequency.get(w)||0)+1);
  const start=performance.now();
  const misses=[];
  for (const s of sources) {
    const query=words(s.question);
    const ranked=docs.map(d=>{
      let score=0;
      for(const w of query) if(d.terms.has(w)) score+=weighted ? Math.log(1+docs.length/frequency.get(w)) : 1;
      return {id:d.id,score};
    }).sort((a,b)=>b.score-a.score || (a.id<b.id?-1:1));
    if (!ranked[0].score || ranked[0].id!==s.id) misses.push({gold:s.id,got:ranked[0].score?ranked[0].id:null});
  }
  return {correct:sources.length-misses.length,total:sources.length,ms:ms(start),misses};
}
const wikiDocs=[...pages.values()].map(p=>({id:p.id,text:p.id+' '+p.summary}));
const rawDocs=sources.map(s=>({id:s.id,text:s.id+' '+readFileSync(join(raw,s.id+'.txt'),'utf8')}));
const retrieval = Array.from({length:3},()=>({
  wiki:measure(wikiDocs,false), original:measure(rawDocs,false), weightedOriginal:measure(rawDocs,true)
}));

const pageList=[...pages.values()];
const evidence=new Map(sources.map(s=>[s.id,s.body]));
function lint(rows,index,registry) {
  const found=new Set();
  const seen=new Set();
  for(const row of rows) {
    if(seen.has(row.id)) found.add('duplicate');
    seen.add(row.id);
    if(!index.includes(row.id)) found.add('unlisted');
    if(!row.summary.trim()) found.add('empty');
    if(!row.fingerprint) found.add('no-digest');
    if(!registry.has(row.ref)) found.add('missing-source');
    else if(row.fingerprint && hash(registry.get(row.ref))!==row.fingerprint) found.add('drift');
    if(row.state!=='current') found.add('inactive');
  }
  if(index.some(id=>!seen.has(id))) found.add('index-target');
  return [...found];
}
const injections=[
  ['重复 ID',(r)=>r.push({...r[0]})],
  ['索引漏页',(_r,i)=>i.shift()],
  ['空正文',(r)=>{r[0].summary='';}],
  ['缺原文指纹',(r)=>{r[0].fingerprint='';}],
  ['来源不存在',(r)=>{r[0].ref='absent';}],
  ['原文有变',(_r,_i,e)=>e.set('status',e.get('status')+' v2')],
  ['失效页仍入库',(r)=>{r[0].state='retired';}],
  ['索引断链',(_r,i)=>i.push('absent')],
  ['语义写反',(r)=>{r[0].summary='Deletes all untracked files';}],
  ['错引但完整',(r)=>{r[0].ref=r[1].ref;r[0].fingerprint=r[1].fingerprint;}]
];
const baseline=lint(pageList,[...pages.keys()],evidence);
assert.deepEqual(baseline,[]);
const checks=injections.map(([fault,inject])=>{
  const rows=structuredClone(pageList),index=[...pages.keys()],registry=new Map(evidence);
  inject(rows,index,registry);
  const start=performance.now(), flags=lint(rows,index,registry);
  return {fault,flags,ms:ms(start)};
});
const sizes=[30,100,210].map(n=>{
  const distractors=Array.from({length:n-sources.length},(_,i)=>({
    id:'archive-'+String(i).padStart(3,'0'),
    text:'archived example '+sources[i%sources.length].summary
  }));
  return {pages:n,...measure([...wikiDocs,...distractors],false)};
});
const changes=[1,5,8,12];
const lag=[1,7].map(every=>{
  const rows=changes.map(day=>{
    const registry=new Map(evidence);
    registry.set('status',registry.get('status')+' revision '+day);
    const due=Array.from({length:22},(_,i)=>i).find(d=>d>=day && d%every===0 && lint(pageList,[...pages.keys()],registry).includes('drift'));
    return {day,detected:due,lag:due-day};
  });
  return {every,rows,mean:rows.reduce((total,r)=>total+r.lag,0)/rows.length};
});
const result={git:git(['--version']),node:process.version,ingestion,retrieval,baseline,checks,sizes,lag};
console.log(JSON.stringify(result,null,2));
console.error('Sandbox: '+folder);
