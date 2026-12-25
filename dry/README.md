# Stay Dry / Сухим не выйдешь (3.0.0)
3D-хоррор от третьего лица: один затопленный зал 140×140 м, пять вентилей, ворота. Утопленник: огромное человеческое лицо, волосы, длинное тело и 14 рук; ползает медленно, пока игрок не коснулся воды, потом несётся до 23 м/с. Раз в 24–38 с по залу идёт большая волна. Ориентир: DONT SLIP в Roblox; название, чудище, карта, графика и звук свои.
- `node tools/level.mjs` строит карту → `data/level.txt`, `public/level.json`, `data/route.json`. Менял карту → перезапечь свет.
- `gcc -O3 -march=native -ffast-math -fopenmp tools/bake.c -o data/bake -lm`; в `data`: `./bake level.txt hq2 40 1.7 > hq2/sizes.txt` (около 7 мин) → `python3 tools/pack.py hq2`.
- `python3 tools/textures.py`: бетон, плитка, ржавчина, пена. `python3 tools/sculpt.py [beast|man]`: лицо, руки, герой → `public/bodies.json`.
- `src/sim.ts`: волны вокруг игрока (сетка 192×192, 25 см, отражения от стен, пена); `src/drift.ts`: плавающие бочки и доски; `src/post.ts`: контактные тени, свечение, плёнка; `src/man.ts`: шаг с обратной кинематикой; `src/beast.ts`: лицо, волосы, руки, тело.
- `./bot.sh edges` проходит каждую тропу в обе стороны, `./bot.sh run 5` играет целиком, `./bot.sh fall 0.8` меряет выживание после падения (аргумент: реакция в секундах).
- `node tools/ui.mjs [папка]`: меню, пауза, смерть, победа, телефон. `node tools/prof.mjs`: цена кадра, `node tools/cpu.mjs`: нагрузка на процессор. `./look3.sh "имя|x|y|z|поворот|наклон|js"`: снимки.
- `npm run build` → `staydry.zip` для Playgama. Реклама: `room_end`, rewarded `continue`.
- Звук: `python3 tools/audio.py <npm @fastmotion/sfx>/sounds` → `public/snd/*.mp3` (исходники CC0). Обложки: `store/`. Playgama: игра `cmy1dcubj2nvfpq0hbb7q3wqb`, 3.1.1 опубликована 25.12: https://playgama.ai/play/3767wlpprswxlq; проверка рекламы и сохранений: `node tools/portal.mjs`.
