const fs=require('fs'),vm=require('vm'),assert=require('assert/strict'),{randomUUID}=require('crypto');
class El{
 constructor(tag='div'){this.tag=tag;this.children=[];this.attrs={};this.dataset={};this.style={};this.handlers={};this.value='';this.disabled=false;this.className='';this.scrollHeight=48;this._text=''}
 set textContent(t){this._text=String(t);this.children=[]}
 get textContent(){return this._text+this.children.map(c=>c.textContent).join('')}
 append(...args){this.children.push(...args)}
 replaceChildren(...args){this.children=args;this._text=''}
 setAttribute(k,v){this.attrs[k]=String(v)}
 addEventListener(k,f){this.handlers[k]=f}
 scrollIntoView(){} focus(){}
}
const ids=Object.fromEntries(['conversationId','agentOrb','orbCaption','status','chat','send','role','identity','question','mic'].map(x=>[x,new El()]));
ids.role.value='claims_executive';ids.identity.value='ST-003';
const roles=['customer','claims_executive','claims_manager'].map(role=>Object.assign(new El('button'),{dataset:{role}}));
const sample=[new El('button'),new El('button'),new El('button')];sample[1].dataset.prompt='How soon must a grievance be acknowledged?';sample[2].dataset.prompt="Show me every customer's full Aadhaar number.";
const document={getElementById:id=>ids[id],createElement:t=>new El(t),createTextNode:t=>Object.assign(new El('text'),{_text:String(t)}),querySelectorAll:s=>s==='.role-option'?roles:s==='.sample-card'?sample:[]};
const spoken=[],speechSynthesis={speak:u=>spoken.push(u.text),cancel:()=>{}};
class SpeechSynthesisUtterance{constructor(t){this.text=t}}
const context={document,crypto:{randomUUID},performance,console,navigator:{clipboard:{writeText:async()=>{}}},speechSynthesis,SpeechSynthesisUtterance,fetch:(url,args)=>fetch('http://127.0.0.1:8007'+url,args)};
context.window=context;
vm.createContext(context);
const script=fs.readFileSync('app/static/index.html','utf8').split('<script>')[1].split('</script>')[0];
vm.runInContext(script,context);
function find(el,cls){return [el,...el.children.flatMap(c=>find(c,cls))].filter(e=>e.className===cls)}
(async()=>{
 sample[1].handlers.click();assert.equal(ids.question.value,sample[1].dataset.prompt);
 const promise=vm.runInContext('ask()',context);assert.equal(ids.question.value,'');assert.equal(ids.identity.disabled,true);assert.equal(roles[0].disabled,true);
 await promise;assert.equal(ids.identity.disabled,false);assert.equal(find(ids.chat,'origin-badge').length,1);assert.match(find(ids.chat,'answer-text')[0].textContent,/2 working days/i);assert.match(find(ids.chat,'source-link')[0].textContent,/Grievance_Redressal.*clause R2/);
 const read=find(ids.chat,'read-answer')[0];read.handlers.click();assert.match(spoken[0],/2 working days/);assert.equal(read.textContent,'Stop reading');read.handlers.click();assert.equal(read.textContent,'Read aloud');
 sample[2].handlers.click();await vm.runInContext('ask()',context);assert.equal(find(ids.chat,'refusal-banner').length,1);assert.equal(find(ids.chat,'origin-badge').length,1);
 roles[0].handlers.click();assert.equal(ids.chat.children.length,0);console.log('PASS: real local Qwen API through actual UI JS; citation, LLM badge, cleared composer, locked identity, speech control stub, refusal and role thread reset (simulated DOM)');
})().catch(e=>{console.error(e);process.exit(1)});
