// One lazy, retained rendering context. Parent owns persistence and updates.
export function createStudioHost({getState,commit,notice,navigate,openActivity}){
 const panel=document.createElement('section');panel.id='studio-host';panel.hidden=true;document.body.append(panel);
 let frame,ready,resolveReady,lastView='',desiredView='',context={},sessionPending=Promise.resolve();
 const modeFor=view=>view==='Shoot'?'shoot':['Virtual Studio','My Lighting Recipes'].includes(view)?'experiment':null;
 window.portraitStudioContext={};
 window.portraitStudioStore={
  all:async()=>structuredClone(getState().studio.recipes),
  activityIds:()=>getState().activities.map(a=>a.id),
  put:recipe=>commit(s=>{const i=s.recipes.findIndex(r=>r.id===recipe.id);if(i<0)s.recipes.push(structuredClone(recipe));else s.recipes[i]=structuredClone(recipe);}),
  remove:id=>commit(s=>{s.recipes=s.recipes.filter(r=>r.id!==id);if(s.active_recipe_id===id)s.active_recipe_id='';}),
  append:records=>commit(s=>{for(const r of records){if(s.recipes.some(x=>x.id===r.id))throw Error('Duplicate recipe ID');s.recipes.push(structuredClone(r));}})
 };
 window.portraitStudioHost={
  ready(){resolveReady?.();},
  session(configuration,mode,active){sessionPending=commit(s=>{s.last_configuration=structuredClone(configuration);s.mode=mode;s.active_recipe_id=active;s.origin_activity=context.activity||s.origin_activity||'';}).catch(e=>notice('Could not save studio session: '+e.message));return sessionPending;},
  guidance(style){const slug=style==='frontal'?'soft-frontal':style;const record=getState().lighting_styles.find(s=>s.id==='LIGHT-'+slug.toUpperCase());return record?structuredClone(record):null;},
  posing(){navigate('Posing');},
  activity(requested){const id=requested||context.activity||getState().studio.origin_activity;if(id){navigate('Develop');openActivity(id);}else navigate('Lighting Lab');},
  notify:notice
 };
 function initialize(){
  if(frame)return;
  panel.innerHTML='<p id="studio-loading" role="status">Loading Virtual Portrait Studio…</p>';
  ready=new Promise(r=>resolveReady=r);frame=document.createElement('iframe');frame.title='Virtual Portrait Studio';frame.src=new URL('./virtual-studio/index.html',import.meta.url).href;frame.setAttribute('allow','fullscreen');panel.append(frame);
  frame.addEventListener('load',()=>{setTimeout(()=>{if(!frame.contentWindow.studioIntegration){panel.querySelector('#studio-loading').textContent='Studio is still loading. If assets are unavailable, reconnect and reopen the app. Your records are retained.';}},12000);});
 }
 async function show(view,options={}){
  desiredView=view;
  const visible=['Virtual Studio','Shoot'].includes(view);
  panel.hidden=!visible;document.body.classList.toggle('studio-page',visible);document.body.classList.remove('studio-nav-open');
  if(!visible){frame?.contentWindow.studioIntegration?.suspend();lastView='';return;}
  initialize();await ready;if(desiredView!==view)return;
  panel.querySelector('#studio-loading').hidden=true;
  const api=frame.contentWindow.studioIntegration;
  api.resume();
  if(options.style||options.activity)context={...options};
  window.portraitStudioContext=context;
  if(lastView!==view||view==='My Lighting Recipes'||Object.keys(options).length){await api.open({...options,mode:options.mode||modeFor(view),library:options.library??false,session:getState().studio});lastView=view;}
 }
 return {
  show:(...args)=>show(...args).catch(e=>notice('Studio unavailable: '+e.message)),
  open:options=>{options={...options,mode:options.mode==='learn'?'experiment':options.mode};context={...options};window.portraitStudioContext=context;const destination=options.mode==='shoot'?'Shoot':'Virtual Studio';navigate(destination);return show(destination,options);},
  hasUnsaved:()=>Boolean(frame?.contentWindow.studioIntegration?.hasUnsaved()),
  async flush(){await frame?.contentWindow.studioIntegration?.flush();await sessionPending;},
  async refresh(){await frame?.contentWindow.studioIntegration?.refresh(getState().studio);},
 };
}
