const { chromium } = require("playwright"); const fs=require("fs");
(async()=>{const b=await chromium.launch(),p=await b.newPage();await p.goto("file:///home/user/schmefyo.github.io/chilean-spanish/index.html");await p.waitForTimeout(1500);
const l=await p.evaluate(()=>window.__audioLines().map(l=>({...l,id:window.SpeechEngine.audioId(l.text,l.speaker)})));await b.close();
const u=[...new Map(l.map(x=>[x.id,x])).values()];fs.writeFileSync("lines.json",JSON.stringify(u,null,1));console.log(u.length, u.filter(x=>x.speaker).length);})();
