const root = new URL('../../', import.meta.url);
const installedBuild = '__BUILD__';

export async function setupRelease() {
  const status = document.getElementById('update-status');
  async function check(manual = false) {
    try {
      const response = await fetch(new URL('version.json?check=' + Date.now(), root), { cache: 'no-store' });
      if (!response.ok) throw new Error('Unavailable');
      const release = await response.json();
      if (release.build === installedBuild) {
        if (manual) status.textContent = 'Latest version is running.';
        return;
      }
      status.replaceChildren(document.createTextNode('An update is available. '));
      const link = document.createElement('a');
      link.textContent = 'Open version ' + release.version;
      const destination = new URL(release.entry, root);
      if (destination.origin !== root.origin || !destination.href.startsWith(root.href)) throw new Error('Invalid release URL');
      link.href = destination.href;
      status.append(link);
    } catch {
      if (manual) status.textContent = 'Unable to check while offline. You can continue using this version.';
    }
  }
  document.getElementById('check-update').onclick = () => check(true);
  if ('serviceWorker' in navigator && window.isSecureContext) {
    try {
      await navigator.serviceWorker.register(new URL('sw.js', root), { updateViaCache: 'none' });
    } catch {
      status.textContent = 'Offline installation unavailable.';
    }
  }
  await check();
}
