// Dependency-free regression harness. Executes the actual tab controller
// initialization from the supplied checkout against a minimal DOM double.
// This is NOT a browser, screen-reader, or performance test.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const path = require('node:path');

const root = process.argv[2];
if (!root) throw new Error('Usage: node test-tabs.cjs /path/to/site-checkout');
const html = fs.readFileSync(path.join(root, 'content/space-between.html'), 'utf8');
const js = fs.readFileSync(path.join(root, 'public/space-between-assets/main-v6.js'), 'utf8');
const ids = ['landscape', 'evidence', 'implications', 'sources'];
const controller = js.slice(js.indexOf('function go('), js.indexOf('function study('));
assert(controller.startsWith('function go(') && controller.includes('sourceLink'), 'controller boundaries changed; review harness');
const attr = (tag, name) => tag.match(new RegExp('(?:^|\\s)' + name + '="([^"]*)"'))?.[1] ?? null;
const tabTags = [...html.matchAll(/<button\b[^>]*\brole="tab"[^>]*>/g)].map(x => x[0]);
const panelTags = [...html.matchAll(/<section\b[^>]*\brole="tabpanel"[^>]*>/g)].map(x => x[0]);
function setup(hash = '') {
  let active = null, scrolls = 0, redraws = 0;
  const create = (tag, dataset = {}) => ({
    id: attr(tag,'id'), dataset, hidden: /\shidden(?:\s|>)/.test(tag),
    tabIndex: attr(tag,'tabindex') === null ? 0 : Number(attr(tag,'tabindex')),
    attrs: new Map([['aria-selected', attr(tag,'aria-selected')]]),
    setAttribute(k,v) { this.attrs.set(k,v); }, focus() { active = this; }
  });
  const tabs = tabTags.map(t => create(t, {tab: attr(t,'data-tab')}));
  const panels = panelTags.map(t => create(t));
  const source = create('<a id="sourceLink">'), next = create('<button>',{go:'evidence'});
  const main = {scrollIntoView(){scrolls++}};
  const location = {hash};
  const ctx = {$:id => ({main,sourceLink:source}[id] || panels.find(p=>p.id===id)),
    $$:s=>s==='.tab'?tabs:s==='[data-go]'?[next]:[], location,
    history:{replaceState(_s,_t,url){location.hash=url}},
    matchMedia:()=>({matches:false}), requestAnimationFrame:()=>{},
    curr:'landscape',geo:true,drawMap(){redraws++}};
  vm.runInNewContext(controller,ctx);
  return {tabs,panels,source,next,location,get active(){return active},get scrolls(){return scrolls},get redraws(){return redraws}};
}
function selected(s,id) {
  assert.deepEqual(s.tabs.filter(t=>t.attrs.get('aria-selected')==='true').map(t=>t.dataset.tab),[id]);
  assert.deepEqual(s.panels.filter(p=>!p.hidden).map(p=>p.id),[id]);
}
function key(s,i,key) {
  s.tabs[i].focus();
  let prevented=false;
  s.tabs[i].onkeydown?.({key,preventDefault(){prevented=true}});
  return prevented;
}
let failed=0,passed=0;
function check(name,fn){try{fn();passed++;console.log('PASS',name)}catch(e){failed++;console.log('FAIL',name,':',e.message.split('\n')[0])}}
check('four unique tab-panel associations',()=>{
  assert.equal(tabTags.length,4);assert.equal(panelTags.length,4);
  for(let i=0;i<4;i++){
    assert.equal(attr(tabTags[i],'aria-controls'),ids[i]);
    assert.equal(attr(panelTags[i],'aria-labelledby'),attr(tabTags[i],'id'));
    assert.ok(attr(tabTags[i],'id'));assert.equal(attr(panelTags[i],'tabindex'),'0');
  }
});
check('initial state has one sequential tab stop',()=>{const s=setup();selected(s,'landscape');assert.deepEqual(s.tabs.map(t=>t.tabIndex),[0,-1,-1,-1])});
check('right arrow activates and focuses Evidence',()=>{const s=setup();assert.ok(key(s,0,'ArrowRight'));selected(s,'evidence');assert.equal(s.active,s.tabs[1]);assert.equal(s.location.hash,'#evidence');assert.equal(s.scrolls,0)});
check('right arrow wraps Sources to Landscape',()=>{const s=setup('#sources');assert.ok(key(s,3,'ArrowRight'));selected(s,'landscape');assert.equal(s.active,s.tabs[0]);assert.equal(s.redraws,1)});
check('left arrow wraps Landscape to Sources',()=>{const s=setup();assert.ok(key(s,0,'ArrowLeft'));selected(s,'sources');assert.equal(s.active,s.tabs[3])});
check('Home selects first tab',()=>{const s=setup('#evidence');assert.ok(key(s,1,'Home'));selected(s,'landscape');assert.equal(s.active,s.tabs[0])});
check('End selects last tab',()=>{const s=setup();assert.ok(key(s,0,'End'));selected(s,'sources');assert.equal(s.active,s.tabs[3])});
check('Tab key not intercepted',()=>{const s=setup();assert.equal(key(s,0,'Tab'),false);selected(s,'landscape')});
check('click activation still selects panel and keeps current hash',()=>{const s=setup();s.tabs[2].onclick();selected(s,'implications');assert.equal(s.location.hash,'#implications');assert.equal(s.scrolls,1)});
check('deep link activates correct panel without focus stealing',()=>{const s=setup('#evidence');selected(s,'evidence');assert.deepEqual(s.tabs.map(t=>t.tabIndex),[-1,0,-1,-1]);assert.equal(s.active,null);assert.equal(s.scrolls,0)});
check('next link focuses selected tab after switching panels',()=>{const s=setup();s.next.onclick();selected(s,'evidence');assert.equal(s.active,s.tabs[1])});
check('header sources link focuses selected tab',()=>{const s=setup();let stopped=false;s.source.onclick({preventDefault(){stopped=true}});assert.equal(stopped,true);selected(s,'sources');assert.equal(s.active,s.tabs[3])});
console.log(`${passed} passed; ${failed} failed`);process.exitCode=failed?1:0;
