 'use strict';
const panel=document.querySelector('#display'),codeNode=document.querySelector('#display-code'),instruction=document.querySelector('#instruction'),codeState=document.querySelector('#code-state'),validity=document.querySelector('#validity-fill'),progress=document.querySelector('.validity-track');
let expires=0,busy=false,stopped=false,tryAt=0;
const token=sessionStorage.getItem('cirvalt-admin-token');
function show(state,text,hint){
  panel.dataset.state=state;
  if(codeNode.textContent!==text)codeNode.textContent=text;
  instruction.textContent=hint;
}
function updateProgress(seconds){
  const left=Math.min(120,Math.max(0,seconds)),ratio=left/120;
  const level=ratio>.5?'fresh':ratio>.2?'warning':'danger';
  validity.style.width=(ratio*100)+'%';
  validity.dataset.level=panel.dataset.validity=level;
  progress.setAttribute('aria-valuenow',String(left));
}
function signedOut(){
  stopped=true;expires=0;updateProgress(0);
  show('error','Entre no Admin','Faça login e abra o telão na mesma aba.');
  const link=document.createElement('a'); link.href='/admin/?telao=1'; link.textContent='Entrar no Admin e voltar ao telão';
  codeState.replaceChildren(link);
}
async function next(){
  if(busy||stopped||Date.now()<tryAt||document.hidden)return;
  if(!token){signedOut();return}
  busy=true;
  let timeout;
  try{
    const controller=typeof AbortController==='function'?new AbortController():null;
    const signal=controller?.signal;
    if(controller)timeout=setTimeout(()=>controller.abort(),7000);
    const c=await fetch('/v1/csrf',{cache:'no-store',credentials:'same-origin',signal});
    if(!c.ok)throw Error();
    const {csrf_token:csrf}=await c.json();
    if(typeof csrf!=='string'||!csrf)throw Error();
    const r=await fetch('/v1/admin/display-code',{method:'POST',cache:'no-store',credentials:'same-origin',signal,
      headers:{Authorization:'Bearer '+token,'X-CSRF-Token':csrf}});
    if(r.status===401||r.status===403){signedOut();return}
    if(r.status===429){
      expires=0;tryAt=Date.now()+5000;updateProgress(0);
      show('loading','••••••','O código anterior foi usado. Aguarde o próximo.');
      codeState.textContent='Aguardando o próximo código';return;
    }
    if(!r.ok)throw Error();
    const j=await r.json(),t=Date.parse(j.expires_at);
    if(j.platform_synced!==true||typeof j.code!=='string'||!/^\d{6}$/.test(j.code)||!(t>Date.now()))throw Error();
    expires=t;
    show('ready',j.code.slice(0,3)+'-'+j.code.slice(3),'Use os seis números em cirvalt.pages.dev/participar.');
    draw();
  }catch{
    expires=0;tryAt=Date.now()+8000;updateProgress(0);
    show('error','Aguarde','Sem código confirmado. Tentando novamente…');
    codeState.textContent='Aguardando plataforma';
  }finally{clearTimeout(timeout);busy=false}
}
function draw(){
  if(stopped)return;
  const left=Math.max(0,Math.ceil((expires-Date.now())/1000));
  updateProgress(left);
  if(left){
    codeState.textContent='Válido por '+String(Math.floor(left/60)).padStart(2,'0')+':'+String(left%60).padStart(2,'0');
    return;
  }
  if(expires){
    expires=0;
    show('loading','••••••','Aguarde a confirmação do próximo código.');
    codeState.textContent='Preparando código';
  }
  void next();
}
setInterval(draw,1000);
document.addEventListener('visibilitychange',draw);
async function refreshRanking(){
      const region=document.querySelector('#ranking-state');
      try{
        const response=await fetch('/v1/ranking',{cache:'no-store'});
        if(!response.ok)throw new Error('Ranking indisponível');
        const data=await response.json();
        if(!data.available)throw new Error('Ranking indisponível');
        const list=document.createElement('ol');list.className='kiosk-ranks';
        for(const [i,entry] of (Array.isArray(data.entries)?data.entries:[]).entries()){
          const row=document.createElement('li'),pos=document.createElement('span'),person=document.createElement('span'),points=document.createElement('span');
          pos.className='kiosk-pos';person.className='kiosk-name';
          if(i===0){
            const crown=document.createElement('span');crown.innerHTML='<svg class="kiosk-crown" aria-hidden="true" width="16" height="14" viewBox="0 0 24 20" fill="currentColor"><path d="M2 4l5.5 4L12 2l4.5 6L22 4l-3 12H5L2 4zm3 14h14v2H5z"/></svg>';pos.append(crown);
          }
          pos.append(String(i+1).padStart(2,'0'));
          if(typeof entry.avatar_url==='string'&&/^\/v1\/ranking\/avatar\/[A-Za-z0-9_-]{1,96}$/.test(entry.avatar_url)){
            const avatar=document.createElement('img');avatar.className='kiosk-avatar';avatar.alt='';avatar.referrerPolicy='no-referrer';
            avatar.addEventListener('error',()=>avatar.remove(),{once:true});avatar.src=entry.avatar_url;person.append(avatar);
          }
          person.append(String(entry.display_name));points.textContent=String(entry.points);row.append(pos,person,points);list.append(row);
        }
        region.classList.toggle('rank-results',!!list.children.length);
        region.replaceChildren(list.children.length?list:document.createTextNode('Ainda não há pontos.'));
      }catch{
        region.classList.remove('rank-results');region.textContent='Ranking indisponível agora.';
      }finally{setTimeout(refreshRanking,15000)}
    }

refreshRanking();
draw();
