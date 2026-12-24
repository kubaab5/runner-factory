/* Ads of the portals that have their own SDK: Y8 and GamePix. The script tag is put into index.html by tools/itch.mjs. */
import * as S from './sound';
declare const __PORTAL__: string;
export interface Portal { ready(): Promise<void>; lang(): string; progress(n: number): void; loaded(): void; interstitial(): void; reward(): Promise<boolean> }
type Any = any; // the SDKs ship no types
const w = window as Any;
let hold: (on: boolean) => void = () => {};
/** the game gives a way to stand still; the sound is muted here */
export const onHold = (f: (on: boolean) => void) => (hold = f);
const still = (on: boolean) => { hold(on); S.block('ad', on); };
const within = <R>(p: Promise<R>, ms: number, other: R) => Promise.race([p, new Promise<R>((r) => setTimeout(() => r(other), ms))]);

function y8(): Portal {
  let sdk: Any = null;
  const up = new Promise<void>((done) => {
    const c = w.Y8C ?? {}; if (!c.app) return done();
    const go = () => { try { if (sdk) return; sdk = w.y8.sdk(); sdk.init({ appId: c.app, autoLogin: true }, { gameId: c.game, preloadAdBreaks: 'on', sound: 'on', onReady: () => {} }); } catch { sdk = null; } done(); };
    window.addEventListener('y8sdk.ready', go); document.addEventListener('y8sdk.ready', go); w.y8?.emitReadyEvent?.();
  });
  return {
    ready: () => within(up, 2500, undefined), lang: () => 'en', progress() {}, loaded() {},
    interstitial() { if (!sdk) return; try { Promise.resolve(sdk.showAd({ type: 'next', name: 'after-run', beforeAd: () => still(true), afterAd: () => still(false) })).catch(() => still(false)); } catch { still(false); } },
    // no ad to show: the player still gets the second chance
    reward: () => !sdk ? Promise.resolve(true) : new Promise((done) => {
      let end = false, shown = false; const fin = (r: boolean) => { if (end) return; end = true; still(false); done(r); };
      setTimeout(() => !shown && fin(true), 5000);
      try { Promise.resolve(sdk.showAd({ type: 'reward', name: 'second-chance', beforeReward: (show: () => void) => { if (!end) { shown = true; show(); } }, beforeAd: () => still(true), afterAd: () => still(false), adViewed: () => fin(true), adDismissed: () => fin(false), adBreakDone: (i: Any) => fin(!['dismissed', 'ignored'].includes(i?.breakStatus)) })).catch(() => fin(true)); } catch { fin(true); }
    }),
  };
}
function gamepix(): Portal {
  const g = w.GamePix; let on = false;
  try { g?.events?.on('pause', () => still(true)); g?.events?.on('resume', () => still(false)); } catch { /* the game goes on without the SDK */ }
  return {
    ready: async () => {}, lang: () => { try { return g?.lang?.() ?? 'en'; } catch { return 'en'; } },
    progress(n) { try { g?.lifecycle?.loading(Math.round(n)); } catch { /* same */ } }, loaded() { try { Promise.resolve(g?.lifecycle?.loaded()).then(() => (on = !!g)).catch(() => {}); } catch { /* same */ } },
    interstitial() { if (on) try { Promise.resolve(g.ads.interstitial()).catch(() => still(false)); } catch { still(false); } },
    async reward() { if (!on) return true; try { return !!(await g.ads.reward())?.success; } catch { still(false); return false; } },
  };
}
export const portal: Portal | null = __PORTAL__ === 'y8' ? y8() : __PORTAL__ === 'gamepix' ? gamepix() : null;
