export {validateBackup, validateConfiguration} from './recipe-validation.js';
export async function openRecipes() {
 if(window.parent===window || !window.parent.portraitStudioStore) throw new Error('Open Virtual Studio from Portrait Relaunch.');
 return window.parent.portraitStudioStore;
}
