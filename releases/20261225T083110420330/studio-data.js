import {validateBackup,validateConfiguration} from './virtual-studio/recipe-validation.js';
export function extendState(state){
 if(![1,2].includes(state.schema_version))throw Error('Unsupported data schema.');
 state.image_reviews ||= [];
 state.studio ||= {schema_version:1,recipes:[],last_configuration:null,mode:'learn',active_recipe_id:'',origin_activity:''};
 state.schema_version=2;
 return state;
}
export function validateStudio(state){
 const studio=state.studio;if(studio===undefined&&state.schema_version===1)return;
 if(!studio||studio.schema_version!==1)throw Error('Invalid virtual studio schema');
 validateBackup({format:'virtual-studio-recipes',schemaVersion:1,recipes:studio.recipes});
 for(const r of studio.recipes)if(r.activity_ids!==undefined&&(!Array.isArray(r.activity_ids)||r.activity_ids.some(id=>!state.activities.some(a=>a.id===id))))throw Error('Unknown linked recipe activity');
 if(studio.last_configuration!==null)validateConfiguration(studio.last_configuration);
 if(!['learn','experiment','shoot'].includes(studio.mode)||typeof studio.active_recipe_id!=='string'||typeof studio.origin_activity!=='string')throw Error('Invalid studio session');
}
