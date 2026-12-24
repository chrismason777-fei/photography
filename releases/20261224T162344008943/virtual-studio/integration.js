import {installWorkspace} from './workspace.js';
import {referenceFigure,installPhotoViewer} from '../references.js';
const esc=value=>String(value??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
export function installIntegration(api){
 const host=window.parent.portraitStudioHost;if(!host){document.querySelector('#status').textContent='Open the studio from Portrait Relaunch.';return;}
 let timer,restoring=false,initialized=false,mode='learn',pending=Promise.resolve();
 const modeName=()=>document.body.dataset.mode||'learn';
 async function flush(){clearTimeout(timer);if(!initialized||restoring)return;mode=modeName();pending=host.session(api.capture(),mode,api.companion?.activeId()||'');await pending;}
 function guidance(){
  const style=document.querySelector('#preset').value,s=host.guidance(style),target=document.querySelector('#reference-content');if(!s)return;
  target.innerHTML=`${referenceFigure('lighting',s.id,esc,true)}<div><p><strong>Live virtual portrait:</strong> generated below from the 3D scene. The approved AI reference is an illustrative target, not evidence of renderer accuracy.</p><p><strong>Observe:</strong> ${esc(s.recognition)}</p><button id="open-linked-exercise">Open practical curriculum activity</button><details><summary>Home / professional studio guidance and physical exercises</summary><p>${esc(s.troubleshooting)}</p><div class="physical-guidance">${['home','studio'].map(k=>`<section><h3>${k==='home'?'Home · one flash, stand and softbox':'Professional studio · one strobe, stand and modifier'}</h3>${Object.entries(s[k]).map(([key,v])=>`<h4>${esc(key.replaceAll('_',' '))}</h4><p>${esc(Array.isArray(v)?v.join('\n'):v)}</p>`).join('')}</section>`).join('')}</div>${s.exercises.map(x=>`<p><strong>${esc(x.stage)}</strong><br>${esc(Array.isArray(x.instructions)?x.instructions.join('\n'):x.instructions)}</p>`).join('')}<p>Simulated relative power is not a speedlight fraction or studio-strobe setting. Recalibrate physical exposure.</p></details></div>`;
  document.querySelector('#open-linked-exercise').onclick=()=>window.parent.portraitStudioHost.activity('P03-MC-'+(style==='frontal'?'SOFT-FRONTAL':style.toUpperCase()));
 }
 document.querySelector('#preset').addEventListener('change',guidance);guidance();installPhotoViewer();
 document.querySelector('#open-posing').onclick=async()=>{if(api.companion?.hasUnsaved())return host.notify('Save or close the studio form first.');await flush();host.posing();};
 document.querySelector('#return-context').onclick=async()=>{await flush();host.activity();};
 document.addEventListener('studio-recipe-change',()=>{if(initialized){clearTimeout(timer);timer=setTimeout(()=>flush().catch(e=>host.notify(e.message)),650);}});
 document.addEventListener('studio-change',()=>{if(!restoring&&initialized){clearTimeout(timer);timer=setTimeout(()=>flush().catch(e=>host.notify(e.message)),650);}});
 document.querySelector('.mode-bar').addEventListener('click',()=>{if(initialized){mode=modeName();document.querySelector('#curriculum-reference').open=false;clearTimeout(timer);timer=setTimeout(()=>flush().catch(e=>host.notify(e.message)),100);}});
 window.studioIntegration={
  async open(options){restoring=true;try{
   if(!initialized){if(options.session.last_configuration)api.apply(options.session.last_configuration);api.companion?.setActive(options.session.active_recipe_id);mode=options.session.mode;initialized=true;}
   if(options.style){api.preset(options.style==='soft-frontal'?'frontal':options.style);api.companion?.setActive('');}
   api.companion?.mode(options.mode||mode);mode=options.mode||mode;
   if(options.recipe){const r=(await window.parent.portraitStudioStore.all()).find(r=>r.id===options.recipe);if(r){api.apply(r.configuration);api.companion?.setActive(r.id);}}
   document.querySelector('#return-context').hidden=!(options.activity||options.session.origin_activity);
   guidance();document.querySelector('#curriculum-reference').open=false;
  }finally{restoring=false;}await flush();if(options.library)document.querySelector('#recipe-library').click();
  },
  suspend(){clearTimeout(timer);flush().catch(e=>host.notify(e.message));api.suspend();},resume:api.resume,
  hasUnsaved:()=>api.companion?.hasUnsaved()||false,flush,
  async refresh(session){restoring=true;try{await api.companion?.refresh();if(session){if(session.last_configuration)api.apply(session.last_configuration);api.companion?.setActive(session.active_recipe_id);mode=session.mode;api.companion?.mode(mode);guidance();}}finally{restoring=false;}},
 };
 const readinessTimeout=setTimeout(()=>{document.querySelector('#offline-state').textContent='Offline readiness unconfirmed. Keep a connection until assets finish downloading.';},8000);
 const applicationRoot=new URL('../../../',import.meta.url);
 async function checkOffline(){
  try{
   const registration=await navigator.serviceWorker?.getRegistration(applicationRoot);
   if(!registration?.active||registration.scope!==applicationRoot.href)return;
   const channel=new MessageChannel;
   channel.port1.onmessage=e=>{clearTimeout(readinessTimeout);document.querySelector('#offline-state').textContent=e.data.ready&&e.data.build==='20261224T162344008943'?'Studio assets cached for offline use.':'Offline assets incomplete or awaiting this version. Reconnect and finish the application update.';channel.port1.close();};
   registration.active.postMessage({type:'READY'},[channel.port2]);
  }catch{document.querySelector('#offline-state').textContent='Offline availability not confirmed.';}
 }
 navigator.serviceWorker?.addEventListener('controllerchange',checkOffline);window.addEventListener('online',checkOffline);checkOffline();

 installWorkspace();
 host.ready();
}
