// Run: node tests/site.test.js   (or one group: journey, flows, wide, narrow; needs Playwright with Chromium)
const {chromium}=require('playwright'),assert=require('assert'),path=require('path');
const U='file://'+path.resolve(__dirname,'../index.html'),shots=process.env.SHOTS;
// Stand-in for the claude.ai per-person store, kept outside the page so it survives reloads.
const fake=()=>{const F=window.claude={use:async n=>n==='user'?{id:async()=>'u1'}:n==='db'?{collection:p=>{if(p!=='data/users/u1')throw Error(p);let cb;const S=()=>JSON.parse(localStorage.getItem('SERVER')||'{}'),w=o=>{localStorage.setItem('SERVER',JSON.stringify(o));fire()},fire=()=>cb?.({metadata:{fromCache:false},docs:Object.entries(S()).map(([id,d])=>({id,data:()=>Object.freeze(d)}))});return{onSnapshot:f=>{cb=f;setTimeout(fire,30)},doc:k=>({set:async v=>w({...S(),[k]:v}),delete:async()=>{const o=S();delete o[k];w(o)}})}}}:null}};
(async()=>{const proxy=process.env.HTTPS_PROXY&&{server:process.env.HTTPS_PROXY},b=await chromium.launch(proxy?{proxy}:{});
const flow=async store=>{const c=await b.newContext({viewport:{width:1280,height:900}});if(store)await c.addInitScript(fake);const p=await c.newPage();p.on('pageerror',e=>{throw e});
 await p.goto(U);await p.check('#fields-history',{force:true});await p.check('#ways-3',{force:true});await p.check('#places-Africa',{force:true});await p.fill('#name','<b>Ada');await p.click('#setup button');
 assert.equal(await p.textContent('#hello'),'Welcome, <b>Ada');assert.equal(await p.getAttribute('#tabs [data-tab=you]','aria-pressed'),'true');
 assert.match(await p.textContent('#list .card >> nth=0'),/Suits you: history, code and data, Africa/);
 await p.click('#list .save >> nth=0');assert.equal(await p.textContent('#badge'),'1');
 await p.goto(U+'#q-ajami');await p.selectOption('#stage','2');await p.fill('#note','check <i>scribes</i>');await p.goto(U+'#desk');
 assert.match(await p.textContent('#v-desk'),/check <i>scribes<\/i>/);await p.waitForTimeout(150);
 assert.match(await p.textContent('#v-desk .where'),store?/Claude account/:/this browser/);
 if(store){const s=await p.evaluate(()=>{const s=JSON.parse(localStorage.SERVER);localStorage.removeItem('unsettled-v1');return s});assert.equal(s.ajami.note,'check <i>scribes</i>');assert.equal(s.ajami.stage,2)}
 await p.reload();await p.waitForTimeout(150);assert.equal(await p.textContent('#badge'),'2');
 await p.goto(U+'#q-ajami');assert.equal(await p.inputValue('#note'),'check <i>scribes</i>');
 await p.goto(U+'#start');if(!store)assert.match(await p.textContent('#mine'),/left off.*Ajami/s);if(shots)await p.screenshot({path:shots+'/me.png'});
 await p.goto(U+'#desk');if(shots)await p.screenshot({path:shots+'/desk.png'});await p.click('#wipe');await p.click('#wipe');await p.waitForTimeout(150);assert.equal(await p.isHidden('#badge'),true);
 if(store)assert.equal(await p.evaluate(()=>localStorage.SERVER),'{}');await c.close()};
const pages=async()=>{const p=await b.newPage();p.on('pageerror',e=>{throw e});await p.goto(U);const ids=await p.$$eval('#list a',a=>a.map(x=>x.getAttribute('href')));assert.equal(ids.length,40);assert.deepEqual(await p.evaluate(()=>JOURNEY.stops.filter(s=>!Q.find(q=>q.id===s.q)?.at||s.o.length!==3||s.route&&!JOURNEY.routes[s.route])),[]);assert.deepEqual(await p.evaluate(()=>Q.filter(q=>!ART[q.id]||!q.w||!q.p||!q.g).map(q=>q.id)),[]);assert.equal(await p.evaluate(()=>Object.keys(ART).length),40);
 for(const i of ids){await p.goto(U+i);assert(await p.isVisible('#v-question h1'))}
 await p.click('#rep');assert.equal(await p.inputValue('#pick'),ids.at(-1).slice(3));for(const i of['claim','evid','fals','ai'])await p.fill('#'+i,'x');await p.click('#form button');assert.match(await p.textContent('#outt'),/Evidence\nx/);
 await p.goto(U+'#start');await p.fill('#find','meroitic');assert.match(await p.textContent('#count'),/^1 of/);await p.fill('#find','');await p.click('.panel [data-f=psychology]');assert.match(await p.textContent('#count'),/^10 of/);await p.selectOption('#region','Africa');assert.match(await p.textContent('#count'),/^2 of/);
 const t=await p.textContent('#stopt');await p.click('#nxt');assert.notEqual(await p.textContent('#stopt'),t);await p.click('#motion');assert.equal(await p.textContent('#motion'),'Play motion');assert.equal(await p.$eval('.hang',e=>getComputedStyle(e).animationName),'none');await p.reload();assert.equal(await p.textContent('#motion'),'Play motion')};
const trip=async store=>{const c=await b.newContext({viewport:{width:1280,height:900}});if(store)await c.addInitScript(fake);const p=await c.newPage();p.on('pageerror',e=>{throw e});await p.goto(U);assert.equal(await p.textContent('#gotrip'),'Begin the journey');await p.click('#gotrip');await p.click('[data-to="1"]');
 for(let i=1;i<=10;i++){assert.equal(await p.textContent('#jcount'),`Stop ${i} of 10`);if(i===4){await p.click('.row [data-to="5"]');continue}await p.click(`[data-o="${i%3}"]`);await p.click(`[data-s="${i%3+1}"]`);assert.match(await p.textContent('#answer'),/weigh this/);
  if(shots&&!store&&[1,5,9].includes(i)){await p.waitForTimeout(2900);await p.screenshot({path:`${shots}/trip${i}.png`})}
  if(i===3){await p.reload();assert.equal(await p.textContent('#jcount'),'Stop 3 of 10');await p.click('#redo');await p.click('[data-o="0"]');await p.click('[data-s="1"]')}await p.click('#answer .sun')}
 assert.match(await p.textContent('#panel'),/9 of 10/);assert.equal(await p.textContent('#mycode'),'U480-804804');await p.fill('#their','nope');await p.click('#cmp');assert.match(await p.textContent('#cmpout'),/does not look right/);
 await p.fill('#their','u480-804808');await p.click('#cmp');assert.match(await p.textContent('#cmpout'),/same answer to 8 of 9/);await p.click('#play');await p.click('#keep');assert.equal(await p.textContent('#badge'),'9');if(shots)await p.screenshot({path:`${shots}/tripend${store?'-s':''}.png`,fullPage:true});
 await p.goto(U+'#q-ubuntu');assert.match(await p.textContent('aside'),/Your answer on the journey.*Ubuntu Atlas/s);await p.goto(U+'#start');assert.equal(await p.textContent('#gotrip'),'See my cord');
 if(store){await p.evaluate(()=>localStorage.removeItem('unsettled-v1'));await p.goto(U+'#journey');await p.reload();await p.waitForTimeout(200);assert.match(await p.textContent('#panel'),/9 of 10/)}await c.close()};
const looks=async(w,cs)=>{const p=await b.newPage({viewport:{width:w,height:900},colorScheme:cs});for(const h of['start','journey','q-hatata','desk','how','contribute']){await p.goto(U+'#'+h);await p.evaluate(()=>document.fonts.ready);assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),`${h} overflows at ${w}`);if(shots)await p.screenshot({path:`${shots}/${h}-${w}-${cs}.png`,fullPage:h!=='start'&&h!=='journey'})}};
const groups={journey:()=>[trip(false),trip(true)],flows:()=>[flow(false),flow(true),pages()],wide:()=>[looks(1280,'light'),looks(1280,'dark')],narrow:()=>[looks(720,'light'),looks(360,'light'),looks(360,'dark')]},pick=process.argv[2];
await Promise.all((pick?[pick]:Object.keys(groups)).flatMap(g=>groups[g]()));
await b.close();console.log((pick||'All')+' checks passed')})().catch(e=>{console.error(e);process.exit(1)});
