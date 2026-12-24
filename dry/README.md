# Stay Dry / Сухим не выйдешь (2.0.0)
3D-хоррор от третьего лица: один затопленный зал 140×140 м, пять вентилей, ворота. Змей длиной около 60 м ползает медленно, пока игрок не коснулся воды, потом несётся до 23 м/с. Раз в 24–38 с по залу идёт большая волна. Ориентир: DONT SLIP в Roblox; название, чудище, карта, графика и звук свои.
- `node tools/level.mjs` строит карту → `data/level.txt`, `public/level.json`, `data/route.json`. Менял карту → перезапечь свет.
- `gcc -O3 -march=native -ffast-math -fopenmp tools/bake.c -o data/bake -lm`; в `data`: `./bake level.txt hq 56 .85 > hq/sizes.txt` (около 10–20 мин на 2 ядрах; быстрый вариант `lo 6 .6`, 20 с) → `python3 tools/pack.py hq`.
- `python3 tools/sculpt.py`: голова, челюсть, лапа и герой → `public/bodies.json`. Тело змея строится в `src/beast.ts`.
- `./bot.sh edges` проходит каждую тропу в обе стороны, `./bot.sh run 5` играет целиком, `./bot.sh fall 0.8` меряет выживание после падения (аргумент: реакция в секундах).
- `node tools/ui.mjs [папка]`: меню, пауза, смерть, победа, телефон. `node tools/prof.mjs`: цена кадра. `./shot.sh "имя|x|y|z|поворот|наклон|js"`: снимки.
- `npm run build` → `staydry.zip` для Playgama. Реклама: `room_end`, rewarded `continue`.
