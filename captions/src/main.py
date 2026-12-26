import asyncio, math, os, shutil, tempfile
from apify import Actor
import engine as e

async def main():
    async with Actor:
        inp = await Actor.get_input() or {}; urls = [u.get('url', '') if isinstance(u, dict) else str(u) for u in (inp.get('files') or [])]; urls = [u.strip() for u in urls if u and u.strip()]
        if not urls: await Actor.fail(status_message='Add at least one link to an audio or video file'); return
        look = dict(style=inp.get('style', 'pop'), color=inp.get('textColor') or '#FFFFFF', accent=inp.get('highlightColor') or '#FFE600', pos=inp.get('position', 'bottom'), per=int(inp.get('wordsPerCaption') or 0)); want = inp.get('captionedVideo', False); store = await Actor.open_key_value_store(); good = 0; loop = asyncio.get_running_loop(); said = [0.0]
        try: e.ass([], 720, 1280, **look)
        except e.InputError as x: await Actor.fail(status_message=str(x)); return
        for n, u in enumerate(urls[:50], 1):
            d = tempfile.mkdtemp(); tag = f'{n:02d}'; label = f'File {n} of {len(urls[:50])}'
            def tell(what, total):
                def f(t):
                    if loop.time() - said[0] > 5: said[0] = loop.time(); asyncio.run_coroutine_threadsafe(Actor.set_status_message(f'{label}: {what} {min(99, int(100 * t / max(total, 1)))}%'), loop)
                return f
            try:
                await Actor.set_status_message(f'{label}: downloading'); p = await asyncio.to_thread(e.fetch, u, os.path.join(d, 'in')); i = await asyncio.to_thread(e.probe, p)
                if i['duration'] > 4 * 3600: raise e.InputError('The file is longer than 4 hours')
                mins = max(1, math.ceil(i['duration'] / 60 - .02)); cm = Actor.get_charging_manager(); need = ['transcribed-minute'] + (['captioned-minute'] if want and i['video'] else [])
                if any((q := cm.calculate_max_event_charge_count_within_limit(k)) is not None and q < mins for k in need): raise e.InputError('The maximum cost of this run is too low for this file')
                words = await asyncio.to_thread(e.transcribe, p, tell('listening', i['duration'])); row = dict(file=u, durationSeconds=round(i['duration'], 2), text=e.text(words), wordCount=len(words))
                if not words: row['note'] = 'No speech was found'
                async def put(name, data, kind): await store.set_value(name, data, content_type=kind); return await store.get_public_url(name)
                row['srtUrl'] = await put(f'{tag}.srt', e.srt(words), 'application/x-subrip; charset=utf-8'); row['vttUrl'] = await put(f'{tag}.vtt', e.vtt(words), 'text/vtt; charset=utf-8'); row['txtUrl'] = await put(f'{tag}.txt', row['text'], 'text/plain; charset=utf-8')
                made = False
                if want and i['video'] and words:
                    out = os.path.join(d, 'out.mp4'); await asyncio.to_thread(e.burn, p, words, out, i, tell('adding captions', i['duration']), **look)
                    with open(out, 'rb') as f: row['videoUrl'] = await put(f'{tag}.mp4', f.read(), 'video/mp4')
                    made = True
                if inp.get('includeWords', True): row['words'] = words
                await Actor.push_data(row); good += 1
                # paid per started minute, only for a file that is ready
                if words: await Actor.charge(event_name='transcribed-minute', count=mins)
                if made: await Actor.charge(event_name='captioned-minute', count=mins)
            except e.InputError as x: Actor.log.warning(f'{u}: {x}'); await Actor.push_data(dict(file=u, error=str(x)))
            except Exception as x: Actor.log.exception(f'{u}: {x}'); await Actor.push_data(dict(file=u, error='This file could not be processed'))
            finally: shutil.rmtree(d, ignore_errors=True)
        if good: await Actor.set_status_message(f'Done: {good} of {len(urls[:50])} files')
        else: await Actor.fail(status_message='No file could be processed. See the error in the results.')
asyncio.run(main())
