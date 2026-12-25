// Checks every question file. Run: node scripts/check.js
const fs=require('fs'),path=require('path'),dir=path.join(__dirname,'../questions'),bad=[],ids=new Set(),orders=new Set();
const FIELD=['history','literature','philosophy','psychology','physics','chemistry','biology','mathematics','language','myth'],CHECK=['expert judgement','new evidence','rerun the code','proof checker'],REGION=['Africa','Americas','Asia','Europe','Pacific','Worldwide'],LOG=['added','correction','review','specialist review','result'],SEEN=['full text','summary only'];
const KEYS=['id','order','field','check','title','summary','whyItMatters','place','region','coordinates','known','wouldSettle','wouldNotCount','firstStep','sources','log'];
const all=fs.readdirSync(dir).filter(f=>f.endsWith('.json')).map(f=>{const say=m=>bad.push(`${f}: ${m}`);let q;try{q=JSON.parse(fs.readFileSync(path.join(dir,f),'utf8'))}catch(e){say('is not valid JSON. '+e.message);return null}
 for(const k of KEYS)if(!(k in q))say(`"${k}" is missing`);for(const k of Object.keys(q))if(!KEYS.includes(k))say(`"${k}" is not a known key`);
 if(q.id+'.json'!==f||!/^[a-z0-9-]+$/.test(q.id))say('id must match the file name, in lower case');if(ids.has(q.id))say('id is used twice');ids.add(q.id);if(!Number.isInteger(q.order)||orders.has(q.order))say('order must be a whole number nobody else uses');orders.add(q.order);
 if(!FIELD.includes(q.field))say('field must be one of: '+FIELD.join(', '));if(!CHECK.includes(q.check))say('check must be one of: '+CHECK.join(', '));if(!REGION.includes(q.region))say('region must be one of: '+REGION.join(', '));
 if(q.coordinates!==null&&!(Array.isArray(q.coordinates)&&q.coordinates.length===2&&Math.abs(q.coordinates[0])<=90&&Math.abs(q.coordinates[1])<=180))say('coordinates must be null or [latitude, longitude]');
 for(const[k,n]of[['title',90],['summary',160],['whyItMatters',220],['place',60],['wouldNotCount',260],['firstStep',300]])if(typeof q[k]!=='string'||!q[k].trim()||q[k].length>n)say(`${k} must be text of at most ${n} characters`);
 for(const[k,lo,hi]of[['known',2,5],['wouldSettle',2,5]])if(!Array.isArray(q[k])||q[k].length<lo||q[k].length>hi||q[k].some(x=>typeof x!=='string'||!x.trim()||x.length>900))say(`${k} needs ${lo} to ${hi} entries`);
 if(!Array.isArray(q.sources)||!q.sources.length)say('needs at least one source');else for(const s of q.sources){if(!s.title||!/^https:\/\/[^\s"<>]+$/.test(s.url||''))say('every source needs a title and an https link');if(!SEEN.includes(s.checked))say('source "checked" must be: '+SEEN.join(' or '));if(s.doi&&!/^10\.\d{4,9}\/\S+$/.test(s.doi))say('DOI looks wrong: '+s.doi)}
 if(!Array.isArray(q.log))say('log must be a list');else for(const l of q.log){if(!/^\d{4}-\d\d-\d\d$/.test(l.date||'')||!l.by||!l.note||!LOG.includes(l.type))say('log entries need date, by, note and a type: '+LOG.join(', '));if(l.type==='specialist review'&&!/^https:\/\//.test(l.link||''))say('a specialist review needs a link that shows who the reviewer is')}
 if(/<\/?[a-z!]/i.test(JSON.stringify(q)))say('contains HTML, which is not allowed');return q}).filter(Boolean).sort((a,b)=>a.order-b.order);
if(require.main===module){if(bad.length){console.error(bad.join('\n'));process.exit(1)}
 const {bundle}=require('./build.js');for(const[f,t]of Object.entries(bundle(all)))if(fs.readFileSync(path.join(__dirname,'..',f),'utf8')!==t){console.error(f+' is out of date. Run: node scripts/build.js');process.exit(1)}
 console.log(all.length+' question files are valid')}
module.exports={all,bad};
