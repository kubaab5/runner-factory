import { setNameLang } from './core/beast';
const ru = {
  title1: 'КАРАКУЛИ', track: 'Трасса', s1: 'Нарисуй тело одной линией', s2: 'Теперь лапы: каждая линия — отдельная лапа', s3: 'Линия вверх станет крылом. Готов? Жми «Оживить»', ink: 'Чернила кончились! Оживляй',
  go: 'ОЖИВИТЬ!', undo: 'Назад', clear: 'Стереть', dice: 'Случайный', zoo: 'Мои звери', speed: 'Скорость', climb: 'Лазанье', fly: 'Полёт', run: 'НА СТАРТ!', redrawB: 'Перерисовать',
  pad: 'Рисуй новые лапы прямо на бегу', stuck: 'Застрял! Нарисуй другие лапы', tunnel: 'Низкий потолок! Нужны короткие лапы', wall: 'Впереди подъём! Нужны длинные лапы', gap: 'Яма! Разгоняйся, крылья помогут',
  p: ['', '1-е место!', '2-е место', '3-е место', '4-е место'], won: 'Дорога дальше открыта', lost: 'Нужно войти в двойку. Попробуй другие лапы', next: 'Дальше', again: 'Ещё раз', other: 'Новый зверь', share: 'Вызвать друга', card: 'Открытка', x2: 'Монеты x2', time: 'Время', sec: 'с', coins: 'монет',
  copied: 'Ссылка скопирована. Отправь другу!', noCoins: 'Не хватает монет', adEarly: 'Реклама закрыта раньше: без награды', from: 'бросает тебе вызов!', beat: 'Нарисуй зверя, который его обгонит', duelWin: 'Ты обогнал друга!', duelLose: 'Друг быстрее. Перерисуй!', free: 'Открыть за рекламу', pause: 'Пауза', resume: 'Продолжить', sign: 'Войти',
  shareText: (n: string, t: string) => `Я нарисовал зверя «${n}», он пробежал трассу за ${t} с. Нарисуй своего и обгони!`,
  yell: ['ААА!', 'Ой-ой!', 'Мама!', 'Уиии!'], push: ['Пропусти!', 'Лапы, лапы!', 'Я быстрый!', 'Кто меня рисовал?!', 'Фух...'], go3: ['3', '2', '1', 'БЕГИ!'], empty: 'Тут будут твои звери',
};
type T = typeof ru;
const en: T = {
  title1: 'SCRAWLY', track: 'Track', s1: 'Draw a body with one line', s2: 'Now the legs: each line is one leg', s3: 'A line going up becomes a wing. Ready? Bring it to life', ink: 'Out of ink! Bring it to life',
  go: 'BRING IT TO LIFE!', undo: 'Undo', clear: 'Clear', dice: 'Random', zoo: 'My beasts', speed: 'Speed', climb: 'Climbing', fly: 'Flying', run: 'RACE!', redrawB: 'Redraw',
  pad: 'Draw new legs while running', stuck: 'Stuck! Draw different legs', tunnel: 'Low ceiling! Short legs needed', wall: 'Steep climb ahead! Long legs needed', gap: 'A pit! Speed up, wings help',
  p: ['', '1st place!', '2nd place', '3rd place', '4th place'], won: 'The next track is open', lost: 'Finish in the top two. Try other legs', next: 'Next', again: 'Again', other: 'New beast', share: 'Challenge a friend', card: 'Postcard', x2: 'Coins x2', time: 'Time', sec: 's', coins: 'coins',
  copied: 'Link copied. Send it to a friend!', noCoins: 'Not enough coins', adEarly: 'Ad closed early: no reward', from: 'challenges you!', beat: 'Draw a beast that outruns it', duelWin: 'You beat your friend!', duelLose: 'Your friend is faster. Redraw!', free: 'Unlock with an ad', pause: 'Pause', resume: 'Resume', sign: 'Sign in',
  shareText: (n: string, t: string) => `I drew a beast called "${n}" and it ran the track in ${t} s. Draw yours and outrun it!`,
  yell: ['AAAH!', 'Uh-oh!', 'Mommy!', 'Wheee!'], push: ['Move!', 'Legs, legs!', 'I am speed!', 'Who drew me?!', 'Phew...'], go3: ['3', '2', '1', 'RUN!'], empty: 'Your beasts will live here',
};
export let t: T = en;
export let lang: 'ru' | 'en' = 'en';
export function setLang(l: string) { lang = /^(ru|ky|kk|uk|be|uz|tg)/i.test(l) ? 'ru' : 'en'; t = lang === 'ru' ? ru : en; setNameLang(lang); document.documentElement.lang = lang; }
