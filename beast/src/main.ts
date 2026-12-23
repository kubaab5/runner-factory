import './style.css';
import { loadSave } from './core/save';
import { setLang } from './i18n';
import { bridge, initBridge } from './platform/bridge';
(async () => {
  await initBridge();
  setLang(new URLSearchParams(location.search).get('lang') ?? bridge()?.platform.language ?? navigator.language);
  const progress = (n: number) => (bridge() as unknown as { setGameLoadingProgress?(n: number): void } | undefined)?.setGameLoadingProgress?.(n);
  progress(20);
  await loadSave();
  progress(50);
  const { startApp } = await import('./app');
  progress(100);
  await startApp();
})();
