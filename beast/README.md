# Scrawly / Каракули (1.0.0)
Рисуешь зверя линиями: первая линия — тело, следующие — лапы, вверх — крылья. Он оживает и бежит гонку, лапы можно перерисовать на бегу.

- Рисунок помещается в ссылку (`encode`/`decode` в `src/core/beast.ts`): друг открывает её и бежит против твоего зверя. На Playgama и CrazyGames ссылка идёт через `?payload=`. После публикации вписать адреса игры в `PORTAL_URL` (`src/app.ts`), до этого кнопка «Вызвать друга» там скрыта.
- Реклама: interstitial `race_end` между гонками и на паузе; rewarded `coins_x2`, `unlock`.
- `npm run build` → `scrawly.zip` для Playgama. `SINGLE=1 npx vite build` → `dist-single` для CrazyGames. Обложки: `store/`.
- `./sim.sh 1,2,3 60` — гонки без графики (все соперники должны дойти). `scripts/legs.ts` — баланс формы лап.
- `./playit.sh m 390 844 1` — прохождение в браузере со снимками. `./film.sh cat duck potato` — вертикальные ролики прямо из игры (нужен `PREVIEW=1 npx vite build`). Новый ролик = новая запись в `CLIPS` в `scripts/film.mjs`.
