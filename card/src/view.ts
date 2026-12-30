import {currentLanguage,currentLocale} from './i18n';
import type {Advice,Home,Text,View} from './types';

const record=(x:unknown):x is Record<string,unknown>=>!!x&&typeof x==='object'&&!Array.isArray(x);
const text=(x:unknown):x is Text=>record(x)&&typeof x.fr==='string'&&typeof x.en==='string';
const isAdvice=(x:unknown):x is Advice=>record(x)&&text(x.title)&&text(x.line)&&text(x.kicker)&&typeof x.mood==='string'&&typeof x.gesture==='string';
/** A room this card can show: the version 2 of the integration's view. */
export function isView(x:unknown):x is View {
  return record(x)&&x.version===2&&typeof x.entry_id==='string'&&typeof x.title==='string'&&typeof x.computed_at==='string'&&Number.isFinite(Date.parse(x.computed_at))
    &&record(x.level)&&text(x.level.state)&&record(x.level.parts)&&isAdvice(x.advice)&&record(x.openings)&&record(x.humidity)&&record(x.today);
}
export const isHomeSynthesis=(x:unknown):x is Home=>record(x)&&(x.advice===null||isAdvice(x.advice));
/** The engine's sentence in the language of the person reading it. */
export const say=(x:Text|null|undefined):string=>x?(currentLanguage()==='fr'?x.fr:x.en):'';
/** « 21,5 » in French, « 21.5 » in English. */
export const number=(v:number,digits=1):string=>new Intl.NumberFormat(currentLocale(),{maximumFractionDigits:digits}).format(v);
/** What asks for a gesture now (engine/verdict.py ACTING). */
export const acting=(a:Advice|null|undefined):boolean=>!!a&&['open','close','hood','purify'].includes(a.gesture);
