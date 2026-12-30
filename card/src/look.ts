// What each shape of the card can show, hide or arrange: one list of settings, read by the card, by its editor and when a
// saved card is cleaned. Everything is optional: a card without a setting shows what it always did.
import type {Config,Format} from './types';

export const HOME_SECTIONS=['rooms','nights','week'] as const;
export const ROOM_SECTIONS=['why','night','today','week','know'] as const;
export const MEASURES=['temperature','humidity','co2','pm25','voc'] as const;
const AIR=['co2','pm25','voc'];

export const NO_AIR:readonly Format[]=['temperature','humidity'];

/** Lists to tick and to put in order. */
export const LISTS=['sections','folded','measures','night_parts','today_parts','week_parts','know_parts','mini_values'] as const;
/** One value among some; the first one is the default. */
export const CHOICES={hero_temperature:['outdoor','home','heated','none'],measure_style:['rings','scales','figures'],rooms_shown:['auto','all','uncomfortable'],rooms_order:['level','name'],room_value:['measure','temperature','week'],nights_style:['last','seven'],
  /** « Tamisées » (27 December): the same meanings, softer; written only when chosen. */
  couleurs:['normales','tamisees']} as const;
/** On unless switched off. */
export const TOGGLES=['show_level','show_temperature','show_range','show_calm','show_title','night_first','mini_words'] as const;
export type ListKey=typeof LISTS[number];
export type ChoiceKey=keyof typeof CHOICES;
export type ToggleKey=typeof TOGGLES[number];
export type Look=Record<ListKey,string[]>&{[K in ChoiceKey]:typeof CHOICES[K][number]}&Record<ToggleKey,boolean>&{rooms_hidden:string[]};
export const LOOK_KEYS:readonly string[]=[...LISTS,...Object.keys(CHOICES),...TOGGLES,'rooms_hidden'];

/** What a list can hold on this shape, in its natural order. */
export function known(format:Format,key:ListKey):readonly string[] {
  const home=format.startsWith('home');
  switch(key){
    case 'sections':case 'folded':return home?HOME_SECTIONS:ROOM_SECTIONS;
    case 'measures':return format==='air'?AIR:MEASURES;
    case 'night_parts':return ['note','strip','seven'];
    case 'today_parts':return ['strip','range','shares'];
    case 'week_parts':return home?['note','shares','rooms']:['note','shares','days'];
    case 'know_parts':return ['humidity','windows','outdoor','vmc','volume'];
    case 'mini_values':return home?['outdoor','home','heated','week']:['temperature','humidity','co2','week','night'];
  }
}
function usual(format:Format,key:ListKey):readonly string[] {
  switch(key){
    // A complete card opens on what matters now; a tile that unfolds shows its parts as one line each.
    case 'folded':return known(format,key).filter(x=>format==='tile'||format==='home_tile'||(x!=='why'&&x!=='rooms'));
    case 'night_parts':return ['note','strip'];
    case 'today_parts':return ['strip'];
    case 'week_parts':return format==='week'?['note','days']:['note','shares'];
    case 'mini_values':return format==='home_mini'?['outdoor']:['temperature'];
    default:return known(format,key);
  }
}
/** The shape as it is when nothing is chosen. */
export function plain(format:Format):Look {
  const look:Record<string,unknown>={rooms_hidden:[]};
  for(const key of LISTS)look[key]=[...usual(format,key)];
  for(const key of Object.keys(CHOICES) as ChoiceKey[])look[key]=CHOICES[key][0];
  for(const key of TOGGLES)look[key]=true;
  if(format==='home_list')look.rooms_shown='all';
  // The rings are for the air only.
  if(NO_AIR.includes(format))look.measure_style='scales';
  return look as unknown as Look;
}
/** A card's settings, the default ones for what it does not say. */
export function lookOf(config:Partial<Config>&{format:Format}):Look {
  const look=plain(config.format) as unknown as Record<string,unknown>;
  for(const key of LOOK_KEYS){const value=(config as unknown as Record<string,unknown>)[key];if(value!==undefined)look[key]=value;}
  return look as unknown as Look;
}
/** Drops what this shape does not know: a setting of 3.x, a typo in the YAML. An empty list means « the usual », except
 *  for the parts folded at first and the figures of a line: none is a choice. */
export function cleanLook(config:Record<string,unknown>,format:Format){
  for(const key of LISTS){
    const value=config[key];if(value===undefined)continue;
    const kept=Array.isArray(value)?[...new Set(value)].filter(x=>known(format,key).includes(x)):null;
    if(kept&&(kept.length||((key==='mini_values'||key==='folded')&&!(value as unknown[]).length)))config[key]=kept;else delete config[key];
  }
  for(const key of Object.keys(CHOICES) as ChoiceKey[])if(!(CHOICES[key] as readonly unknown[]).includes(config[key]))delete config[key];
  for(const key of TOGGLES)if(typeof config[key]!=='boolean')delete config[key];
  const hidden=Array.isArray(config.rooms_hidden)?config.rooms_hidden.filter(x=>typeof x==='string'):[];
  if(hidden.length)config.rooms_hidden=hidden;else delete config.rooms_hidden;
}
/** Leaves out what is only the default, so that the YAML stays short. */
export function dropPlain(config:Record<string,unknown>,format:Format){
  const look=plain(format) as unknown as Record<string,unknown>;
  for(const key of LOOK_KEYS)if(config[key]!==undefined&&JSON.stringify(config[key])===JSON.stringify(look[key]))delete config[key];
}
/** A list after a tick: what was just ticked goes to its natural place, what was arranged by hand stays. */
export function placed(before:readonly string[],after:readonly string[],order:readonly string[]):string[] {
  const out=after.filter(x=>before.includes(x));
  for(const x of after.filter(x=>!before.includes(x))){let at=out.length;while(at>0&&order.indexOf(out[at-1])>order.indexOf(x))at--;out.splice(at,0,x);}
  return out;
}
