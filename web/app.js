"use strict";
const SIZE = 16;
function normalize(values,width,height){
  let x0=width,y0=height,x1=-1,y1=-1,count=0;
  for(let y=0;y<height;y++)for(let x=0;x<width;x++)if(values[y*width+x]>.15){x0=Math.min(x0,x);x1=Math.max(x1,x);y0=Math.min(y0,y);y1=Math.max(y1,y);count++;}
  if(count<2)return null;
  const w=x1-x0+1,h=y1-y0+1,s=12/Math.max(w,h),dw=Math.max(1,Math.floor(w*s+.5)),dh=Math.max(1,Math.floor(h*s+.5)),out=Array(SIZE*SIZE).fill(0),ox=Math.floor((SIZE-dw)/2),oy=Math.floor((SIZE-dh)/2);
  for(let y=0;y<dh;y++)for(let x=0;x<dw;x++)out[(oy+y)*SIZE+ox+x]=values[(y0+Math.min(h-1,Math.floor((y+.5)*h/dh)))*width+x0+Math.min(w-1,Math.floor((x+.5)*w/dw))];
  return out;
}
function forward(input,model){
  let x=input;
  model.weights.forEach((w,l)=>{
    const b=model.biases[l],out=b.map(v=>v*model.scale);
    for(let i=0;i<x.length;i++)for(let j=0;j<out.length;j++)out[j]+=x[i]*w[i][j]*model.scale;
    x=l===model.weights.length-1?out:out.map(v=>Math.max(0,v));
  });
  const max=Math.max(...x),e=x.map(v=>Math.exp(v-max)),sum=e.reduce((a,b)=>a+b,0);
  return e.map(v=>v/sum);
}
if(typeof module!=="undefined")module.exports={normalize,forward};
if(typeof document!=="undefined"){
const $=id=>document.getElementById(id),pad=$("pad"),ctx=pad.getContext("2d",{willReadFrequently:true}),preview=$("preview").getContext("2d");
let model=null, history=[], pointer=null,last=null, timer=null;
const samples=[]; const recorded=new Set(); let modelHash=null;
const rows=Array.from({length:10},(_,i)=>{const row=document.createElement("div");row.className="bar";row.innerHTML='<span>'+i+'</span><div class="track"><div class="fill"></div></div><span class="pct">—</span>'; $("bars").append(row);return row;});
function resetOutput(){
  $("digit-value").textContent="—";$("confidence").textContent="—";$("latency").textContent="Awaiting input";$("review").textContent="WAITING";$("message").textContent="Draw a digit to see the model's prediction.";
  rows.forEach(r=>{r.classList.remove("top-score");r.querySelector(".fill").style.width="0%";r.querySelector(".pct").textContent="—";});preview.clearRect(0,0,16,16);
}
function input(){const a=ctx.getImageData(0,0,256,256).data;return normalize(Array.from({length:65536},(_,i)=>a[i*4+3]/255),256,256);}
function refresh(){
  const n=input();$("hint").style.display=n?"none":"grid";$("undo").disabled=!history.length;$("predict").disabled=!model||!n;
  if(!n){resetOutput();updateFeedback(n);return;}
  const im=preview.createImageData(16,16);n.forEach((v,i)=>{im.data[i*4]=im.data[i*4+1]=im.data[i*4+2]=Math.round(v*255);im.data[i*4+3]=255;});preview.putImageData(im,0,0);
  updateFeedback(n);
  if(!model)return;
  const start=performance.now(),p=forward(n,model),best=p.indexOf(Math.max(...p)),score=p[best];
  $("digit-value").textContent=best;$("confidence").textContent=(score*100).toFixed(1)+"%";
  $("latency").textContent=(performance.now()-start).toFixed(1)+" ms inference";
  $("review").textContent=score>=model.threshold?"PREDICTED":"LOW SCORE";
  $("message").textContent=score>=model.threshold?"Top-scoring class: "+best+". Try another digit.":"Uncertain prediction. Try writing one clear digit.";
  rows.forEach((r,i)=>{r.classList.toggle("top-score",i===best);r.querySelector(".fill").style.width=(p[i]*100)+"%";r.querySelector(".pct").textContent=(p[i]*100).toFixed(1);});
}
function signature(n,label){return label+":"+n.map(v=>Math.round(v*255)).join(",");}
function updateFeedback(n=input()){
  const label=$("truth").value;
  $("record").disabled=!model||!n||!/^\d$/.test(label)||recorded.has(signature(n,label))||samples.length>=500;
  $("export").disabled=!samples.length;$("discard").disabled=!samples.length;
  $("sample-count").textContent=samples.length+" / 500 samples";
}
$("truth").addEventListener("change",()=>updateFeedback());
$("record").addEventListener("click",()=>{
  const n=input(),label=$("truth").value;
  if(!model||!n||!/^\d$/.test(label)||recorded.has(signature(n,label))||samples.length>=500)return;
  const p=forward(n,model);samples.push({label:Number(label),pixels:n.map(v=>Math.round(v*255)),prediction:p.indexOf(Math.max(...p)),score:Math.max(...p)});
  recorded.add(signature(n,label));
  $("feedback-message").textContent="Sample saved in this tab. Draw another digit to continue.";
  updateFeedback(n);
});
$("discard").addEventListener("click",()=>{samples.length=0;recorded.clear();$("feedback-message").textContent="All session samples discarded.";updateFeedback();});
$("export").addEventListener("click",()=>{
  if(!samples.length)return;
  const payload={schema_version:1,input_size:16,pixel_encoding:"uint8 grayscale 0..255",model_version:model.version,model_sha256:modelHash,samples};
  const url=URL.createObjectURL(new Blob([JSON.stringify(payload)],{type:"application/json"}));
  const a=document.createElement("a");a.href=url;a.download="digit-feedback.json";a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);
});
function point(e){const r=pad.getBoundingClientRect();return [(e.clientX-r.left)*256/r.width,(e.clientY-r.top)*256/r.height];}
function stroke(a,b){ctx.strokeStyle="#fff";ctx.fillStyle="#fff";ctx.lineWidth=Number($("brush").value);ctx.lineCap="round";ctx.lineJoin="round";ctx.beginPath();ctx.moveTo(...a);ctx.lineTo(...b);ctx.stroke();ctx.beginPath();ctx.arc(...b,ctx.lineWidth/2,0,Math.PI*2);ctx.fill();}
function queue(){clearTimeout(timer);timer=setTimeout(refresh,90);}
pad.addEventListener("pointerdown",e=>{if(pointer!==null||e.button!==0)return; e.preventDefault();pointer=e.pointerId;pad.setPointerCapture(pointer);history.push(ctx.getImageData(0,0,256,256));if(history.length>40)history.shift();last=point(e);stroke(last,last);$("hint").style.display="none";$("undo").disabled=false;queue();});
pad.addEventListener("pointermove",e=>{if(e.pointerId!==pointer)return;let next=point(e);stroke(last,next);last=next;queue();});
function finish(e){if(e.pointerId!==pointer)return;pointer=null;last=null;clearTimeout(timer);refresh();}
pad.addEventListener("pointerup",finish);pad.addEventListener("pointercancel",finish);pad.addEventListener("lostpointercapture",finish);
$("clear").addEventListener("click",()=>{clearTimeout(timer);ctx.clearRect(0,0,256,256);history=[];refresh();});
$("undo").addEventListener("click",()=>{if(history.length)ctx.putImageData(history.pop(),0,0);clearTimeout(timer);refresh();});
$("brush").addEventListener("input",()=>{$("brush-value").textContent=$("brush").value+" px";});
$("predict").addEventListener("click",refresh);
const embedded=id=>{const node=document.getElementById(id);return node?JSON.parse(node.textContent):null;};
const embeddedModel=embedded("embedded-model"),embeddedMetrics=embedded("embedded-metrics");
Promise.all([embeddedModel?Promise.resolve(embeddedModel):fetch("model.json").then(r=>{if(!r.ok)throw Error("model missing");return r.json();}),embeddedMetrics?Promise.resolve(embeddedMetrics):fetch("metrics.json").then(r=>r.ok?r.json():null).catch(()=>null)]).then(([m,metrics])=>{
  if(m.version!==1||m.size!==16||m.weights[0].length!==256||m.biases.at(-1).length!==10)throw Error("invalid model");
  model=m;$("model-status").classList.add("ready");$("model-status").innerHTML="<i></i> Model ready";
  if(metrics){modelHash=metrics.model_sha256||null;$("accuracy").textContent=(metrics.holdout_accuracy*100).toFixed(1)+"%";$("test-count").textContent=metrics.holdout;}refresh();
}).catch(()=>{$("model-status").textContent="Model unavailable";$("message").textContent="Serve this folder over HTTP and ensure model.json is present.";});
resetOutput();updateFeedback(null);
}
