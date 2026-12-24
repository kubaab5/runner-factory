import { mkdtemp, readFile, rm } from 'node:fs/promises';
import os from 'node:os'; import path from 'node:path';
import { Actor, log } from 'apify';
import { edit, InputError } from './edit.js';

await Actor.init(); const dir = await mkdtemp(path.join(os.tmpdir(), 'edit-'));
try {
  const r = await edit((await Actor.getInput()) ?? {}, dir, (m) => { log.info(m); void Actor.setStatusMessage(m); });
  const store = await Actor.openKeyValueStore(); await store.setValue('video.mp4', await readFile(r.file), { contentType: 'video/mp4' }); await store.setValue('thumbnail.jpg', await readFile(r.thumb), { contentType: 'image/jpeg' });
  const item = { videoUrl: store.getPublicUrl('video.mp4'), thumbnailUrl: store.getPublicUrl('thumbnail.jpg'), durationSeconds: +r.duration.toFixed(2), width: r.width, height: r.height, sizeMb: +(r.bytes / 1048576).toFixed(2), clips: r.clips };
  await Actor.pushData(item); await Actor.setValue('OUTPUT', item);
  // paid per started minute of finished video; a failed run costs nothing
  await Actor.charge({ eventName: 'output-minute', count: Math.max(1, Math.ceil(r.duration / 60 - 0.02)) });
  await rm(dir, { recursive: true, force: true }); await Actor.exit(`Done: ${item.durationSeconds} s, ${r.width}x${r.height}`);
} catch (e) {
  await rm(dir, { recursive: true, force: true }); if (!(e instanceof InputError)) log.exception(e, 'Failed'); await Actor.fail(e instanceof InputError ? e.message : 'The video could not be rendered. See the log for details.');
}
