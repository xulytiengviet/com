'use strict';
const fs=require('node:fs'), crypto=require('node:crypto'), path=require('node:path'), readline=require('node:readline');
const p=path.resolve(process.env.CVNSS_CONVERTER || 'private/converter.js');
const expected='8137cdf0949444f5e7cec215befc9391d768701c9dafc5f93adcf3d0e58ba708';
if(crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex')!==expected) throw Error('Converter hash mismatch');
const c=require(p); if(!c.selfTest().ok) throw Error('Converter self-test failed');
const rl=readline.createInterface({input:process.stdin,crlfDelay:Infinity});
rl.on('line',line=>{try{const text=JSON.parse(line); if(typeof text!=='string') throw Error('expected string'); const r=c.fromCqn(text); const back=c.fromCvss(r.cvss).cqn; const words=r.cvss.toLowerCase().match(/[a-z]+/g)||[];const ambiguity=[...new Set(words)].map(code=>({code,candidates:c.candidatesForWord(code)})).filter(x=>x.candidates.length>1); console.log(JSON.stringify({cvn:r.cvn,cvss:r.cvss,canonical:back,exact:back===text,ambiguity}));}catch(e){console.log(JSON.stringify({error:String(e)}));}});
