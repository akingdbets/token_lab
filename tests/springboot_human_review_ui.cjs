// DOM adapter unit tests; no browser, user labels, filesystem writes or network.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict'),path=require('node:path');
const file=path.join(__dirname,'../docs/review/springboot_multiturn_v2_human/index.html');
const page=fs.readFileSync(file,'utf8'),script=page.split('<script>')[1].split('</script>')[0];
const elements=new Map(),downloads=[],storage=new Map();
class Element {
 constructor(){this.value='';this.dataset={};this.files=[];this.options=[];this.textContent='';}
 set innerHTML(v){this.html=v;const vals=[...v.matchAll(/<option(?: value="([^"]*)")?>([^<]*)<\/option>/g)];if(vals.length)this.value=vals[0][1]??vals[0][2];}
 get innerHTML(){return this.html||'';}
 appendChild(o){this.options.push(o);}
 setAttribute(k,v){this[k]=v;}
 click(){if(this.download)downloads.push(this);}
}
const el=id=>{if(!elements.has(id))elements.set(id,new Element());return elements.get(id);};
el('scope').value='target';
const radios=['OK','수정 필요','제외'].map(value=>Object.assign(new Element(),{value}));
const tabs=['evidence','history','changes','checklist'].map(tab=>Object.assign(new Element(),{dataset:{tab}}));
const sandbox={document:{getElementById:el,createElement:()=>new Element(),querySelectorAll:s=>s.includes('verdict')?radios:tabs},localStorage:{getItem:k=>storage.get(k)||null,setItem:(k,v)=>storage.set(k,v)},URL:{createObjectURL:()=> 'blob:test',revokeObjectURL:()=>{}},Blob,console,setTimeout:fn=>fn(),confirm:()=>true};
vm.createContext(sandbox);vm.runInContext(script,sandbox);
const run=code=>vm.runInContext(code,sandbox);
assert.equal(run('visible.length'),234);assert.equal(run('Object.keys(state.labels).length'),0);
for(const [sid,turn] of [['sb_v2_09',0],['sb_v2_18',14],['sb_v2_19',4]]){
 run(`current='${sid}#${String(turn).padStart(2,'0')}';tab='changes';render();`);
 assert.match(el('context').innerHTML,/변경 전 질문/);assert.match(el('context').innerHTML,/변경 후 정답/);
}
run("tab='history';context();");assert.match(el('context').innerHTML,/직접 depends_on/);
run("tab='evidence';context();$('doc').value=DATA.items[current].pages[0];showDoc();");assert.match(el('docBody').innerHTML,/공식 원본/);
// Quotes with different indentation must still highlight the source.
run("current='sb_v2_02#00';tab='evidence';render();");
run("current=DATA.rows.find(r=>DATA.items[r.row_id].turn.evidence.some(e=>e.page&&e.quote.includes('jndi-name'))).row_id;render();$('doc').value='data/datasources.md';showDoc();");assert.match(el('docBody').innerHTML,/<mark>/);
el('reviewer').value='TEST ONLY';run("edit('verdict','수정 필요');edit('memo','quotes, commas\\nand newline');");assert.equal(storage.size,1);
assert.throws(()=>run("validateBackup({fingerprint:'wrong',labels:{}})"),/다른 데이터/);
assert.throws(()=>run("validateBackup({fingerprint:DATA.manifest.fingerprint,labels:{unknown:{verdict:'OK'}}})"),/알 수 없는/);
assert.throws(()=>run("validateBackup({fingerprint:DATA.manifest.fingerprint,labels:{[current]:{verdict:'final'}}})"),/잘못된/);
run("validateBackup({fingerprint:DATA.manifest.fingerprint,labels:state.labels});$('exportJson').onclick();$('exportCsv').onclick();");assert.equal(downloads.length,2);
run("$('clear').onclick();");assert.equal(run('Object.keys(state.labels).length'),0);
run("$('scope').value='all';refresh();");assert.equal(run('visible.length'),381);
console.log('PASS: initial blank labels, selection, three semantic diffs, history, source highlighting, scoped storage, backup validation, CSV/JSON export, clear, all-turn navigation. No real human labels recorded.');
