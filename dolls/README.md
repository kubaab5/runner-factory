# They Stand Still / Они стоят (1.0.3)
Браузерный хоррор от третьего лица: ателье во тьме, фонарик, фарфоровые манекены. Они идут, только пока на них не светит фонарь. Красная нить ведёт к ключу, пять ключей открывают дверь. Каждая ночь: новая планировка, дом больше, манекенов больше (ночь 1: два, с ночи 3: четыре).
- `src/house.ts`: дом из числа (коридоры, комнаты, двери, мебель), карта ходьбы, видимость комнат через двери. `src/furn.ts`: мебель. `src/doll.ts`: позы и шаг. `src/main.ts`: игра. Свет: `lit()` в main.ts, походка с обратной кинематикой: `gait()` в doll.ts.
- Правило охоты: в луче стоят, вне луча идут и набирают скорость, луч сбрасывает её (`herd()`). С 1.0.3 идёт любая кукла, которую осветили и от которой отвернулись (`rouse()`); одновременно ходят `room()`, новая сменяет самую дальнюю. Проверка: `node tools/follow.mjs`.
- `python3 tools/sculpt.py` тела, `python3 tools/textures.py` текстуры, `python3 tools/audio.py <@fastmotion/sfx>/sounds` звук (исходники CC0, остальное синтез).
- `./shot.sh "имя|js"` снимки, `node tools/bot.mjs 8 1 turn|blind` робот играет, `node tools/ui.mjs` экраны.
- itch: `PREVIEW=1 ITCH=1 npx vite build && node tools/itch.mjs public` → `dist-itch`. Y8: `PREVIEW=1 PORTAL=y8 npx vite build && PORTAL=y8 Y8_APP= Y8_GAME= node tools/itch.mjs public`.
- Playgama: `npx vite build`, zip папки `dist`. Проверка рекламы, награды и сохранений: `node tools/portal.mjs`. Опубликовано 25.12.2026 (1.0.2): https://playgama.ai/play/sxfnoiem64stbn. На itch и Playgama 1.0.3, на Y8 пока старая сборка (архив для замены: they-stand-still-y8-1.0.3.zip).
