import {readFileSync} from 'node:fs';
import assert from 'node:assert/strict';
import {generateKeyPairSync,sign} from 'node:crypto';
import {runInNewContext} from 'node:vm';
const {privateKey, publicKey}=generateKeyPairSync('ed25519');
const src=readFileSync(new URL('../functions/telegram-profile/index.ts',import.meta.url),'utf8');
const hex=Buffer.from(publicKey.export({format:'jwk'}).x,'base64url').toString('hex');
let handler,calls=0;
runInNewContext(src.replace(/const hex = '[a-f0-9]+';/,"const hex = '"+hex+"';"),{
 crypto,URLSearchParams,TextEncoder,atob,Headers,Response,Uint8Array,
 Deno:{serve:f=>handler=f,env:{get:k=>k==='SUPABASE_SECRET_KEYS'?'{}':'local'}},
 fetch:async(url,opts)=>{
  const args=JSON.parse(opts.body);
  if(url.endsWith('/diowed_people')){assert.equal(args.tid,42);return Response.json(null)}
  if(url.endsWith('/diowed_sync')){assert.equal(args.tid,42);return Response.json({solved:{}})}
  calls++;
  assert.deepEqual(JSON.parse(opts.body),{tid:42,handle:null,given_name:'Иван'});
  return Response.json({role:'user',joined:'2026-12-16'});
 }
});
const data=new URLSearchParams({auth_date:String(Math.floor(Date.now()/1000)),user:JSON.stringify({id:42,first_name:'Иван'})});
const payload='9176866034:WebAppData\nauth_date='+data.get('auth_date')+'\nuser='+data.get('user');
data.set('signature',sign(null,Buffer.from(payload),privateKey).toString('base64url'));
const post=body=>handler(new Request('https://localhost',{method:'POST',headers:{origin:'https://diowed-chess.mobilearrow16.chatgpt.site'},body}));
assert.equal((await post('')).status,401);
assert.equal((await post(data.toString())).status,200);
assert.equal(calls,1);
console.log('OK: signed profile, missing Telegram data, minimal stored fields');


const call=(op,patch)=>post(JSON.stringify({data:data.toString(),op,patch}));
assert.equal((await call('people')).status,403);
assert.equal((await call('sync',null)).status,200);
assert.equal((await call('sync',{})).status,400);
const patch={device:'abcd1234-abcd-1234-1234-abcd1234abcd',rev:1,moves:3,correct:1,stamp:0,solved:{},dates:{},active:null,pending:{}};
assert.equal((await call('sync',patch)).status,200);
console.log('OK: role restrictions and training requests');
