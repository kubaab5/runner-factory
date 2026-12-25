import asyncio, math, os, shutil, tempfile
from apify import Actor
import engine as e
EVENT = 'hundred-characters'
async def main():
    async with Actor:
        inp = await Actor.get_input() or {}; texts = [t for t in [inp.get('text')] + list(inp.get('texts') or []) if isinstance(t, str) and t.strip()][:100]
        if not texts: await Actor.fail(status_message='Add some text to read'); return
        cast = {}; fmt = inp.get('format', 'mp3'); speed = min(1.5, max(.7, float(inp.get('speed') or 1))); store = await Actor.open_key_value_store(); loop = asyncio.get_running_loop(); said = [0.0]; good = 0; cm = Actor.get_charging_manager()
        try:
            main_voice = e.voice(inp.get('voice') or 'af_heart')
            for s in inp.get('speakers') or []:
                if '=' not in str(s): raise e.InputError(f'Speaker "{str(s)[:40]}": write it as Name=voice, for example Anna=af_heart')
                n, v = str(s).split('=', 1); cast[n] = e.voice(v)
        except e.InputError as x: await Actor.fail(status_message=str(x)); return
        for n, t in enumerate(texts, 1):
            d = tempfile.mkdtemp(); tag = f'{n:03d}'; label = f'Text {n} of {len(texts)}'
            def tell(q):
                if loop.time() - said[0] > 5: said[0] = loop.time(); asyncio.run_coroutine_threadsafe(Actor.set_status_message(f'{label}: {int(100 * q)}% read'), loop)
            try:
                parts = e.script(t, main_voice, cast); size = e.size(parts); units = math.ceil(size / 100)
                if not size: raise e.InputError('There is nothing to read in this text')
                if size > 60000: raise e.InputError('The text is longer than 60,000 characters. Split it into parts.')
                left = cm.calculate_max_event_charge_count_within_limit(EVENT)
                if left is not None and left < units: await Actor.push_data(dict(text=t[:200], characters=size, error='The maximum cost of this run is too low for this text')); await Actor.set_status_message('The maximum cost of this run is reached'); break
                raw, out = os.path.join(d, 'a.raw'), os.path.join(d, 'a.' + fmt); seg, sec = await asyncio.to_thread(e.speak, parts, raw, speed, tell); await asyncio.to_thread(e.encode, raw, out, fmt)
                async def put(name, data, kind): await store.set_value(name, data, content_type=kind); return await store.get_public_url(name)
                with open(out, 'rb') as f: url = await put(f'{tag}.{fmt}', f.read(), 'audio/mpeg' if fmt == 'mp3' else 'audio/wav')
                await Actor.push_data(dict(audioUrl=url, durationSeconds=round(sec, 2), characters=size, srtUrl=await put(f'{tag}.srt', e.srt(seg), 'application/x-subrip; charset=utf-8'), vttUrl=await put(f'{tag}.vtt', e.vtt(seg), 'text/vtt; charset=utf-8'), text=t[:200], segments=seg)); good += 1
                await Actor.charge(event_name=EVENT, count=units)  # paid only when the sound is ready
            except e.InputError as x: await Actor.push_data(dict(text=t[:200], error=str(x)))
            except Exception as x: Actor.log.exception(f'text {n}: {x}'); await Actor.push_data(dict(text=t[:200], error='This text could not be read'))
            finally: shutil.rmtree(d, ignore_errors=True)
        if good: await Actor.set_status_message(f'Done: {good} of {len(texts)}')
        else: await Actor.fail(status_message='No sound was made. See the error in the results.')
asyncio.run(main())
