// Real app.js executed with a deterministic DOM/canvas test double; not a browser/layout test.
const assert=require("node:assert/strict"),fs=require("node:fs"),vm=require("node:vm");
const nodes=new Map();
class El{
 constructor(id=""){this.id=id;this.textContent="";this.style={};this.disabled=false;this.value="19";this.children=[];this.handlers={};this.classes=new Set();this.classList={add:c=>this.classes.add(c),remove:c=>this.classes.delete(c),toggle:(c,on)=>on?this.classes.add(c):this.classes.delete(c)};this.parts={};}
 append(el){this.children.push(el)}
 querySelector(sel){return this.parts[sel]??=new El()}
 addEventListener(name,fn){this.handlers[name]=fn}
 fire(name,e={}){this.handlers[name]?.(e)}
 getBoundingClientRect(){return {left:0,top:0,width:256,height:256}}
 setPointerCapture(){}
}
class Canvas extends El{
 constructor(id,size){super(id);this.size=size;this.data=new Uint8ClampedArray(size*size*4);this.ctx={lineWidth:19,clearRect:()=>this.data.fill(0),getImageData:()=>({data:this.data.slice()}),putImageData:im=>this.data=im.data.slice(),createImageData:(w,h)=>({data:new Uint8ClampedArray(w*h*4)}),beginPath:()=>{},moveTo:(x,y)=>this.start=[x,y],lineTo:(x,y)=>this.end=[x,y],stroke:()=>{const [x,y]=this.start,[u,v]=this.end;for(let t=0;t<=1;t+=.005)this.mark(x+(u-x)*t,y+(v-y)*t,this.ctx.lineWidth/2)},arc:(x,y,r)=>this.circle=[x,y,r],fill:()=>this.mark(...this.circle)};}
 getContext(){return this.ctx}
 mark(cx,cy,r){for(let y=Math.max(0,Math.floor(cy-r));y<Math.min(this.size,cy+r+1);y++)for(let x=Math.max(0,Math.floor(cx-r));x<Math.min(this.size,cx+r+1);x++)if((x-cx)**2+(y-cy)**2<=r*r)this.data[(y*this.size+x)*4+3]=255}
}
const doc={getElementById:id=>{if(id.startsWith("embedded-"))return null;if(!nodes.has(id))nodes.set(id,id==="pad"?new Canvas(id,256):id==="preview"?new Canvas(id,16):new El(id));return nodes.get(id)},createElement:()=>new El()};
const context={document:doc,fetch:async path=>({ok:true,json:async()=>JSON.parse(fs.readFileSync("web/"+path,"utf8"))}),performance,clearTimeout,setTimeout,console};
vm.runInNewContext(fs.readFileSync("web/app.js","utf8"),context);
const $=id=>doc.getElementById(id);
const evt=(x,y)=>({pointerId:1,button:0,clientX:x*256,clientY:y*256,preventDefault(){}});
function draw(points){$("pad").fire("pointerdown",evt(...points[0]));for(const p of points.slice(1))$("pad").fire("pointermove",evt(...p));$("pad").fire("pointerup",evt(...points.at(-1)));}
(async()=>{
 await new Promise(r=>setTimeout(r,10));
 assert($("model-status").classes.has("ready"));
 assert.equal($("bars").children.length,10);assert($("predict").disabled);
 draw([[.48,.23],[.42,.30],[.51,.23],[.51,.79]]);
 assert.equal($("digit-value").textContent,1);assert(!$("predict").disabled);assert($("confidence").textContent.endsWith("%"));
 $("predict").fire("click");assert.equal($("digit-value").textContent,1);
 $("undo").fire("click");assert($("predict").disabled);assert.equal($("digit-value").textContent,"—");
 draw([[.3,.3],[.5,.2],[.7,.3],[.65,.5],[.3,.77],[.72,.77]]);
 assert.equal($("digit-value").textContent,2);
 $("brush").value="23";$("brush").fire("input");assert.equal($("brush-value").textContent,"23 px");
 $("clear").fire("click");assert.equal($("digit-value").textContent,"—");assert($("predict").disabled);
 console.log("DOM/canvas-double smoke passed: load, drawing, inference 1 and 2, scores, undo, brush, clear");
})().catch(e=>{console.error(e);process.exitCode=1});
