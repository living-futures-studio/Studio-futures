// Node built-ins only. Executes actual handoff.js with a deliberately minimal DOM double.
// It does not simulate rendering, real accessibility APIs, focus, or native form behavior.
const fs = require('node:fs');
const vm = require('node:vm');
const assert = require('node:assert/strict');
const path = require('node:path');
let count = 0;
const check = (actual, expected, message) => {assert.equal(actual, expected, message); count++};
const node = (dataset = {}) => ({
  dataset, textContent: '', attrs: {}, listeners: {},
  setAttribute(name, value) { this.attrs[name] = value },
  addEventListener(name, callback) { this.listeners[name] = callback },
  click() { this.listeners.click() }
});
const lenses = ['kit','luis','nora'].map(p=>node({perspective:p}));
const stages = ['initial','confirmed'].map(s=>node({stage:s}));
const form = Object.assign(node(), {answer:null, reset(){this.answer=null}});
const els = Object.fromEntries(['#feedback','#lens','#finding','#finding-label .label','#next'].map(s=>[s,node()]));
els['#decision']=form;
const context = vm.createContext({
  document:{
    querySelector: s=>els[s],
    querySelectorAll:s=>s==='[data-perspective]'?lenses:stages
  },
  FormData: class {constructor(f){this.f=f}get(){return this.f.answer}}
});
vm.runInContext(fs.readFileSync(path.join(__dirname,'handoff.js'),'utf8'),context);
const submit = answer => {
  form.answer=answer;
  let prevented=false;
  form.listeners.submit({preventDefault(){prevented=true}});
  check(prevented,true,'form submission remains local');
  return els['#feedback'].textContent;
};
check(els['#finding-label .label'].textContent,'Unknown','default uncertainty');
check(submit(null),'Choose a conclusion before checking.','missing choice');
for(const stage of stages){
  stage.click();
  check(form.answer,null,'stage clears choice');
  check(els['#feedback'].textContent,'','stage clears old feedback');
  check(stages.filter(s=>s.attrs['aria-pressed']==='true').length,1,'one active stage');
  const snapshot=[els['#finding'].textContent,els['#finding-label .label'].textContent,els['#next'].textContent].join('|');
  const expected=stage.dataset.stage==='initial'?'unknown':'confirmed';
  for(const perspective of lenses){
    perspective.click();
    check(lenses.filter(l=>l.attrs['aria-pressed']==='true').length,1,'one active perspective');
    check([els['#finding'].textContent,els['#finding-label .label'].textContent,els['#next'].textContent].join('|'),snapshot,'evidence unchanged');
    check(els['#lens'].textContent.toLowerCase().startsWith(perspective.dataset.perspective),true,'lens rendered');
    for(const answer of ['confirmed','unknown','absent'])
      check(submit(answer).startsWith('Supported.'),answer===expected,stage.dataset.stage+'/'+perspective.dataset.perspective+'/'+answer);
  }
}
stages[0].click();
check(els['#finding-label .label'].textContent,'Unknown','returning to initial restores uncertainty');
check(form.answer,null,'returning to initial clears choice');
check(els['#feedback'].textContent,'','returning to initial clears response');
console.log('PASS: '+count+' assertions; all 18 stage × perspective × answer combinations (DOM double, no browser).');
