// Telegram third-party validation. No bot token or client-supplied role.
const bot = '9176866034';
const origin = 'https://diowed-chess.mobilearrow16.chatgpt.site';
const hex = 'e7bf03a2fa4602af4580703d88dda5bb59f32ed8b02a56c187fe7d34caed242d';
const key = crypto.subtle.importKey('raw', Uint8Array.from(hex.match(/../g), x=>parseInt(x,16)), 'Ed25519', false, ['verify']);
const headers = {'Access-Control-Allow-Origin':origin,'Access-Control-Allow-Headers':'content-type','Access-Control-Allow-Methods':'POST, OPTIONS','Cache-Control':'no-store'};
async function identify(raw, maxAge=600){
 if(!raw || raw.length>12000) throw Error();
 const p = new URLSearchParams(raw);
 if(new Set(p.keys()).size!==p.size) throw Error();
 const age = Date.now()/1000 - Number(p.get('auth_date'));
 if(!Number.isFinite(age)||age < -30||age>maxAge) throw Error();
 const sig = p.get('signature').replace(/-/g,'+').replace(/_/g,'/').replace(/=+$/,'');
 if(sig.length!==86) throw Error();
 p.delete('signature'); p.delete('hash'); p.sort();
 const data = bot+':WebAppData\n'+Array.from(p,([k,v])=>k+'='+v).join('\n');
 if(!await crypto.subtle.verify('Ed25519',await key,Uint8Array.from(atob(sig+'=='),c=>c.charCodeAt(0)),new TextEncoder().encode(data))) throw Error();
 const u=JSON.parse(p.get('user'));
 if(!Number.isSafeInteger(u.id)||u.id<=0||typeof u.first_name!=='string') throw Error();
 return {tid:u.id,handle:u.username??null,given_name:u.first_name};
}

// A bot-only request registers a private correspondent and returns no account data.
async function registerAllowed(value){
 if(typeof value!=='string'||value.length!==64)return false;
 const bytes=await crypto.subtle.digest('SHA-256',new TextEncoder().encode(value));
 return Array.from(new Uint8Array(bytes),n=>n.toString(16).padStart(2,'0')).join('')==='61509727df7a1a7002db11cb4fe87cf2ff8d98824a24bd02dc8a9188d1d2c8ff';
}
function validPatch(p){
 const map=x=>x&&typeof x==='object'&&!Array.isArray(x);
 const n=x=>Number.isSafeInteger(x)&&x>=0;
 const puzzle=x=>map(x)&&typeof x.id==='string'&&/^[a-zA-Z0-9_-]{1,48}$/.test(x.id)
  &&typeof x.fen==='string'&&x.fen.length<=150&&Array.isArray(x.solution)&&x.solution.length>0&&x.solution.length<150
  &&x.solution.every(m=>typeof m==='string'&&/^[a-h][1-8][a-h][1-8][qrbn]?$/.test(m))
  &&n(x.ply??0)&&(x.ply??0)<x.solution.length;
 return map(p)&&/^[a-f0-9-]{36}$/.test(p.device)&&n(p.rev)&&n(p.moves)&&n(p.correct)&&p.correct<=p.moves
  &&n(p.stamp)&&p.stamp<Date.now()+86400000&&map(p.solved)&&map(p.pending)&&map(p.dates)
  &&Object.keys(p.solved).every(k=>/^[a-zA-Z0-9_-]{1,48}$/.test(k))
  &&Object.keys(p.dates).every(k=>/^\d{1,6}$/.test(k))
  &&Object.entries(p.pending).every(([k,v])=>puzzle(v)&&k===v.id)
  &&(p.active===null||puzzle(p.active));
}
async function rpc(name,params){
 const secret=JSON.parse(Deno.env.get('SUPABASE_SECRET_KEYS')||'{}').default || Deno.env.get('SUPABASE_SERVICE_ROLE_KEY');
 if(!secret)throw Error();
 const auth=new Headers({'apikey':secret,'Content-Type':'application/json'});
 if(!secret.startsWith('sb_secret_'))auth.set('Authorization','Bearer '+secret);
 const res=await fetch(Deno.env.get('SUPABASE_URL')+'/rest/v1/rpc/'+name,{method:'POST',headers:auth,body:JSON.stringify(params)});
 if(!res.ok)throw Error();
 return await res.json();
}
async function lookupChess(nick){
 const base='https://api.chess.com/pub/player/'+nick.toLowerCase();
 async function read(suffix){
  const res=await fetch(base+suffix,{headers:{'User-Agent':'DiowedChess/0.2.3 (+https://t.me/DiowedChessBot)'},signal:AbortSignal.timeout(6000),redirect:'error'});
  if(!res.ok){
   await res.body?.cancel();
   if(res.status===404&&!suffix)return null;
   throw Error()
  }
  return await res.json()
 }
 const info=await read('');
 if(!info)return null;
 if(info.username?.toLowerCase()!==nick.toLowerCase())throw Error();
 const stats=await read('/stats');
 return {nick:info.username,avatar:info.avatar,ratings:['rapid','blitz','bullet'].map(k=>stats['chess_'+k]?.last?.rating??null)}
}
Deno.serve(async req=>{
 const reply=(status,body)=>Response.json(body,{status,headers});
 if(req.method==='OPTIONS')return new Response(null,{status:204,headers});
 if(req.method!=='POST')return reply(405,{error:'post_required'});
 const fromBot=req.headers.has('x-diowed-registration');
 if(!fromBot&&req.headers.get('origin')!==origin)return reply(403,{error:'origin'});
 let profile, input;
 try{
  const raw=await req.text();
  if(raw.length>2000000)return reply(413,{error:'size'});
  input=raw.startsWith('{')?JSON.parse(raw):{data:raw};
  if(fromBot){
   if(!await registerAllowed(req.headers.get('x-diowed-registration')))throw Error();
   if(!Number.isSafeInteger(input.id)||input.id<=0||typeof input.first_name!=='string')throw Error();
   profile={tid:input.id,handle:input.username??null,given_name:input.first_name};
  }else{
   profile=await identify(input.data,['sync','preferences','chess'].includes(input.op)?14400:600);
  }
 }catch{return reply(401,{error:'telegram_required'})}
 try{
  const tid=profile.tid;
  if(fromBot){await rpc('diowed_login',profile);return reply(200,{ok:true})}
  if(input.op==='people'){
   const page=await rpc('diowed_people',{tid,needle:String(input.needle||'').slice(0,64),start_at:Math.max(0,Number(input.offset)|0)});
   return page?reply(200,page):reply(403,{error:'developer_only'});
  }
  if(input.op==='sync'){
   if(input.patch!=null&&!validPatch(input.patch))return reply(400,{error:'invalid_progress'});
   const state=await rpc('diowed_sync',{tid,patch:input.patch??null});
   return reply(200,{state});
  }
  if(input.op==='chess'){
   if(typeof input.nickname!=='string'||!/^[a-zA-Z0-9_-]{1,50}$/.test(input.nickname))return reply(400,{error:'invalid_nick'});
   const card=await lookupChess(input.nickname);
   return card?reply(200,card):reply(404,{error:'not_found'});
  }
  if(input.op==='preferences'){
   const {choice,nickname}=input;
   if(!['link','skip','unlink'].includes(choice)||(choice==='link'&&(typeof nickname!=='string'||!/^[a-zA-Z0-9_-]{1,50}$/.test(nickname))))return reply(400,{error:'invalid_choice'});
   return reply(200,await rpc('diowed_preferences',{tid,choice,nickname:choice==='link'?nickname:null}));
  }
  return reply(200,await rpc('diowed_login',profile));
 }catch{return reply(503,{error:'profile_unavailable'})}
});
