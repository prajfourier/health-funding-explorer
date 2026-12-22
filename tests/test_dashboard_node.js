/* DOM-mock smoke test for core rendering and filter logic. No third-party packages. */
const {readFileSync}=require("node:fs");
const vm=require("node:vm");
const assert=require("node:assert/strict");
const path=require("node:path");
const html=readFileSync(path.join(__dirname,"..","index.html"),"utf8");
const demo=html.match(/<script id="demo-data" type="application\/json">([\s\S]*?)<\/script>/)[1];
const script=html.match(/<script>\s*([\s\S]*?)<\/script>/)[1];
class Element {
  constructor(){this.textContent="";this.value="";this.children=[];this.style={};this.disabled=false;this.events={};}
  append(...children){this.children.push(...children);}
  replaceChildren(...children){this.children=children;}
  addEventListener(type,cb){this.events[type]=cb;}
  trigger(type){this.events[type]?.({target:this,preventDefault(){}});}
  click(){this.trigger("click");}
}
const nodes=new Map();
function node(id){if(!nodes.has(id))nodes.set(id,new Element());return nodes.get(id);}
node("demo-data").textContent=demo;
const doc={getElementById:node,createElement:()=>new Element(),querySelector:()=>new Element()};
vm.runInNewContext(script,{document:doc,Intl,Map,Set,URL,Blob,setTimeout,console});
assert.equal(node("kCount").textContent,"180");
assert.equal(node("notice").children[0].textContent,"SYNTHETIC DEMONSTRATION — not real funding results");
node("search").value="DEMO-001";node("search").trigger("input");
assert.equal(node("kCount").textContent,"1");
node("clear").click();
assert.equal(node("kCount").textContent,"180");
node("next").click();
assert.match(node("pageInfo").textContent,/13–24/);
node("prev").click();
assert.match(node("pageInfo").textContent,/1–12/);
node("search").value="not-an-award";node("search").trigger("input");
assert.equal(node("kCount").textContent,"0");
assert.equal(node("kAmount").textContent,"—");
node("demoButton").click();
assert.equal(node("kCount").textContent,"180");
assert.equal(node("rows").children.length,12);
console.log("Passed dashboard DOM-mock tests: initial render, filters, empty state, pagination, demo reset.");
