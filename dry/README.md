# Stay Dry / Сухим не выйдешь (1.0.0)
3D-хоррор от первого лица: перейти затопленный бассейн по бортикам. Своя версия жанра "poolrooms obby" (ориентир: DONT SLIP в Roblox); название, монстр, залы, графика и звук свои.
- `node tools/level.mjs` строит здание из блоков → `data/level.txt`, `public/level.json`. Менял уровень → перезапечь свет.
- `tools/bake.c`: трассировка света (`./bake level.txt hq 96 8`, ~35 мин на 2 ядрах) → `python3 tools/pack.py`.
- `python3 tools/sculpt.py`: модели Спасателя → `public/guard.json`.
- `node tools/bot.mjs`: бот проходит все залы реальной физикой. `node tools/ui.mjs [dist]`: кнопки, пауза, смерть, касания. `./shot.sh имя:зал:x:y:d:yaw:pitch`: снимки.
- `npm run build` → `staydry.zip` для Playgama. Реклама: `room_end` (вход в безопасный коридор, возврат к началу зала), rewarded `continue`.
