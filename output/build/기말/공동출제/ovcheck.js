// 글자 겹침·칸 넘침 검사: node 공동출제/ovcheck.js <회차폴더> [overlay.html|sol.html|cmp.html]
// build3/sol3/compare가 만든 html을 render3.js와 같은 순서로 꾸민 뒤, 글자(한 글자씩)와 수식(.katex 한 덩어리)의 상자가 서로 겹치거나 칸 밖으로 나가는 곳을 찾는다.
const fs=require('fs'),path=require('path');
const {chromium}=require('../node_modules/playwright-core');
(async()=>{const dir=path.resolve(process.argv[2]);const fn=process.argv[3]||'overlay.html';const f=path.join(dir,fn);
const b=await chromium.launch({executablePath:(()=>{for(const c of ['/opt/pw-browsers/chromium-1243/chrome-linux64/chrome','/opt/pw-browsers/chromium-1194/chrome-linux/chrome','/opt/pw-browsers/chromium']){try{if(fs.statSync(c).isFile())return c}catch(e){}}})()});
const p=await b.newPage();await p.goto('file://'+f,{waitUntil:'networkidle'});await p.evaluate(()=>document.fonts.ready);
await p.evaluate(require(path.join(dir,'eqfont.js')));await p.evaluate(()=>document.fonts.ready);
const s1skip=fs.readFileSync(path.join(dir,'render3.js'),'utf8').includes("k.closest('.s1'))continue");
await p.evaluate(([K,s1skip])=>{for(const k of document.querySelectorAll('.katex')){if(k.closest('.katex-display')||(s1skip&&k.closest('.s1')))continue;const h=(()=>{let t=1e9,b=-1e9;for(const e of k.querySelectorAll('*')){const r=e.getBoundingClientRect();if(r.height>0&&r.width>0){t=Math.min(t,r.top);b=Math.max(b,r.bottom)}}return b-t})(),fs=parseFloat(getComputedStyle(k).fontSize);if(h>2.1*fs){k.style.display='inline-block';k.style.padding=(K*h)+'px 0'}}},[0.16,s1skip]);
await p.evaluate(()=>{for(const e of document.querySelectorAll('.jl[style*=width]')){let ws=parseFloat(getComputedStyle(e).wordSpacing)||0;let n=0;while(e.scrollWidth>e.clientWidth+0.5&&n<60){ws-=0.25;e.style.wordSpacing=ws+'px';n++}}});
const res=await p.evaluate(()=>{
 const pgs=[...document.querySelectorAll('.pg')];const atoms=[];
 const inkRect=(k)=>{let l=1e9,t=1e9,r=-1e9,bb=-1e9;for(const base of k.querySelectorAll('.katex-html > .base, .katex-html > .tag')){const B=base.getBoundingClientRect();if(B.width<0.5)continue;l=Math.min(l,B.left);r=Math.max(r,B.right);for(const e of base.querySelectorAll('*')){if(e.children.length||e.closest('svg'))continue;const q=e.getBoundingClientRect();if(q.width>0.5&&q.height>0.5&&e.textContent.trim()){t=Math.min(t,q.top);bb=Math.max(bb,q.bottom)}}}return (l<r&&t<bb)?{left:l,top:t,right:r,bottom:bb}:null};
 for(const k of document.querySelectorAll('.katex')){if(k.parentElement.closest('.katex'))continue;const R=inkRect(k);if(R)atoms.push({el:k,r:R,t:k.textContent.slice(0,30)})}
 const tw=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);let n;
 while(n=tw.nextNode()){if(!n.textContent.trim()||n.parentElement.closest('.katex,style,script'))continue;
  const rg=document.createRange();
  for(let i=0;i<n.textContent.length;i++){if(!n.textContent[i].trim())continue;rg.setStart(n,i);rg.setEnd(n,i+1);const q=rg.getBoundingClientRect();if(q.width>0.5)atoms.push({el:n.parentElement,r:{left:q.left+0.6,top:q.top+q.height*0.2,right:q.right-0.6,bottom:q.bottom-q.height*0.2},t:n.textContent.slice(Math.max(0,i-8),i+8)})}}
 atoms.sort((a,b)=>a.r.top-b.r.top);
 const out=[];
 for(let i=0;i<atoms.length;i++)for(let j=i+1;j<atoms.length;j++){const A=atoms[i].r,B=atoms[j].r;if(B.top>=A.bottom)break;const w=Math.min(A.right,B.right)-Math.max(A.left,B.left),h=Math.min(A.bottom,B.bottom)-Math.max(A.top,B.top);
  if(w>2&&h>2){const e=atoms[i].el;const pg=pgs.indexOf(e.closest('.pg'));const blk=e.closest('[data-k]');out.push({pg,k:blk?blk.dataset.k:'',a:atoms[i].t,b:atoms[j].t,w:+w.toFixed(1),y:Math.round(A.top)})}}
 for(const a of atoms){const box=a.el.closest('.cond,.bx,.box,.jl,.q,.blk');if(!box)continue;const R=box.getBoundingClientRect();if(a.r.right>R.right+1.5){const blk=a.el.closest('[data-k]');out.push({pg:pgs.indexOf(a.el.closest('.pg')),k:blk?blk.dataset.k:'',over:box.className,a:a.t,by:+(a.r.right-R.right).toFixed(1),y:Math.round(a.r.top)})}}
 return out});
const seen=new Set();for(const o of res){const key=o.k+'|'+(o.over||'')+'|'+o.a;if(seen.has(key))continue;seen.add(key);console.log(JSON.stringify(o))}
console.log(path.basename(dir),fn,'겹침·넘침',res.length);await b.close()})();
