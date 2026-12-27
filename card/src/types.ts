import {fr,t} from './i18n';
import {cleanLook,type Look} from './look';

/** A sentence as the engine writes it, in every language (engine/words.py `both`). */
export type Text={fr:string;en:string};
export type Mood='calm'|'benefit'|'action'|'urgent'|'neutral';
export type Subject='nothing'|'rain'|'gust'|'forgotten'|'air'|'smoke'|'airing';
/** The one advice of a room or of the home (engine/house.py `advice`). `place` is the home's only: the air it is about. */
/** The measure an advice is about, judged by the engine (engine/house.py `about`). */
export interface About extends Part {key:PartKey;room:string;asleep:boolean}
export interface Advice {rank:number;subject:Subject;gesture:string;mood:Mood;title:Text;line:Text;room:string|null;kicker:Text;note:Text|null;wanted:boolean;about?:About|null;place?:string|null}
export interface Part {level:number;value:number;side?:'cold'|'hot'|'humid'|'dry'|null;usual?:number;trend?:'up'|'down'|null}
export type PartKey='temperature'|'co2'|'pm25'|'voc'|'humidity';
export interface Level {level:number|null;word:string|null;cause:string|null;parts:Partial<Record<PartKey,Part>>;unmeasured:string[];why:string|null;nobody?:boolean;state:Text;measure:Text|null}
export interface NightLine {day:string;letter:string;cause:string|null;strong:boolean;temperature:number|null;co2:number|null}
export interface Night extends NightLine {strip:string;from:string;to:string;words:[Text,Text|null]}
export interface Week {letter:string;score:number;shares:number[];hours:number;words:[Text,Text|null];days?:{day:string;strip:string}[]}
/** A room as its coordinator describes it (coordinator.py), version 2. */
export interface View {
  version:2;entry_id:string;title:string;computed_at:string;area_id:string|null;volume:{entry_id:string;title:string}[];volume_name:string|null;unit:string;
  bedroom:boolean;heated:boolean;asleep:boolean;level:Level;advice:Advice;today:{strip:string;low:number|null;high:number|null};
  night:Night|null;nights:NightLine[];week:Week|null;humidity:{value:number|null;label:string|null};
  openings:{total:number;open:string[];since:string|null;list?:{entity_id:string;name:string;open:boolean}[]};
  /** What each measure comes from, and the room's own sensors: what a tap opens. */ observations?:Partial<Record<string,{unit?:string|null;source?:string|null}>>;entities?:{level?:string;night?:string};
  outdoor:number|null;missing:string[];starting:boolean;vmc:{slow:boolean;fast:boolean|null;running?:boolean};
  floor?:{floor_id:string|null;name:string;level:number|null}|null;
}
/** A room of the home feed that does not answer. */
export interface Absent {version:2;entry_id:string;title:string;unavailable:true}
export interface Home {advice:Advice|null;week:Week|null}

export type Unsubscribe=()=>Promise<void>|void;
export interface Connection {
  subscribeMessage<T>(callback:(event:T)=>void,message:Record<string,unknown>):Promise<Unsubscribe>;
  sendMessagePromise?<T>(message:Record<string,unknown>):Promise<T>;
}
export interface HomeAssistant {
  connection:Connection;user?:{is_admin:boolean};themes?:{darkMode?:boolean};language?:string;
  callWS<T>(message:Record<string,unknown>):Promise<T>;
}
export interface Entry {entry_id:string;title:string;area_id:string|null;volume?:string[];volume_name?:string|null}

/** One card, one setting for its shape. The names of 3.x are kept, so that no dashboard moves. */
export const FORMATS=['home','full','home_tile','tile','measures','temperature','humidity','air','today','night','week','know','home_list','nights','home_week','mini','alert','home_mini','home_alert'] as const;
export type Format=typeof FORMATS[number];
export type Kind='large'|'piece'|'small';
export const KINDS:Record<Kind,Format[]>={large:['home','full','home_tile','tile'],piece:['measures','temperature','humidity','air','today','night','week','know','home_list','nights','home_week'],small:['mini','alert','home_mini','home_alert']};
export const kindOf=(f:Format):Kind=>(Object.keys(KINDS) as Kind[]).find(k=>KINDS[k].includes(f))!;
/** The formats fed by the whole home: no room to choose. « Nuits » shows every bedroom unless one is chosen. */
export const isHome=(f:Format,entry?:string)=>f.startsWith('home')||(f==='nights'&&!entry);
/** The 3.x formats that are gone, and what stands in their place. */
const REPLACED:Record<string,Format>={intermediate:'tile',feel:'temperature',openings:'know',heating:'tile',devices:'know',horizon:'tile'};
/** The home card's own names (hestia-comfort-home-card, no longer offered). */
const HOME_NAMES:Record<string,Format>={full:'home',tile:'home_tile',list:'home_list',mini:'home_mini',alert:'home_alert'};

export const PRESSES=['toggle','popup','page','none'] as const;
export type Press=typeof PRESSES[number];
/** A tile unfolds in place, as Hestia Weather's. */
export const unfolds=(f:Format)=>f==='tile'||f==='home_tile';

export interface Config extends Partial<Look> {
  type:string;entry_id?:string;title?:string;format:Format;theme?:'auto'|'light'|'dark';
  tap_action?:Press;hold_action?:Press;hold_path?:string;animations?:boolean;
}
export type Input=Omit<Partial<Config>,'format'>&{format?:string};
/** The settings of before that no longer mean anything: dropped, so that a card saved again stays short. */
const GONE=['conseil','modules','show_scale','show_measures','show_details','measures_open','details_open','rotate','banner_blocks','scale_marks','tile_chips','tile_blocks',
  'now_blocks','show_horizon','horizon_mode','horizon_subjects','show_insights','insight_topics','insight_groups','insight_max','detail_rows','piece_style','rooms_open','show_rooms',
  'more_open','list_order','period','glass_effect'];

export function cleanConfig(input:Input|undefined,home=false):Config {
  if(!input||typeof input!=='object')throw new Error(t('Réglages de la carte invalides.'));
  for(const key of ['entry_id','title','hold_path'] as const)if(input[key]!==undefined&&typeof input[key]!=='string')throw new Error(t('Réglage « {name} » invalide.',{name:key}));
  const asked=input.format??(home?'full':'home'),named=(home&&HOME_NAMES[asked])||REPLACED[asked]||asked;
  if(!FORMATS.includes(named as Format))throw new Error(t('Format de carte inconnu.'));
  const format=named as Format;
  const next:Record<string,unknown>={...input,type:'custom:hestia-comfort-card',format};
  for(const key of GONE)delete next[key];
  for(const key of ['tap_action','hold_action'] as const)if(!PRESSES.includes(input[key] as Press)||(input[key]==='toggle'&&(key==='hold_action'||!unfolds(format))))delete next[key];
  cleanLook(next,format);
  return next as unknown as Config;
}
/** What a tap and a long press do. The complete cards already show everything: nothing by default. A tile
 *  unfolds on a tap and opens the complete card on a long press. */
export function pressOf(c:Config,press:'tap'|'hold'):Press {
  const set=press==='tap'?c.tap_action:c.hold_action,complete=c.format==='home'||c.format==='full';
  if(set==='page'&&!c.hold_path)return 'none';
  if(unfolds(c.format))return set??(press==='hold'?'popup':'toggle');
  return set??(complete||press==='hold'?'none':'popup');
}

/** The review card (review-card.ts): a title and its format, « summary » unless « full » is chosen. */
export type ReviewFormat='summary'|'full';
/** `entry_id`: one room's review, instead of the whole home's. */
export interface ReviewConfig {type:'custom:hestia-comfort-review-card';title?:string;format?:ReviewFormat;entry_id?:string;couleurs?:'tamisees'}
export function cleanReviewConfig(input:ReviewConfig):ReviewConfig {
  if(!input||input.type!=='custom:hestia-comfort-review-card')throw new Error(t('Type de carte Hestia Confort · bilan invalide.'));
  const config:ReviewConfig={type:input.type,format:input.format==='full'?'full':'summary'};
  if(typeof input.title==='string'&&input.title.trim())config.title=input.title.trim();
  if(typeof input.entry_id==='string'&&input.entry_id)config.entry_id=input.entry_id;
  if(input.couleurs==='tamisees')config.couleurs='tamisees';
  return config;
}
/** Why the card shows nothing, by the error's code: a title and what to do. */
export const PROBLEMS:Record<string,[string,string]>={
  choose_entry:[fr('Choisissez une pièce'),fr('Ouvrez les réglages de cette carte et choisissez sa pièce.')],
  not_configured:[fr('Ajoutez une première pièce'),fr('Ouvrez Hestia Confort dans le menu de Home Assistant pour la configurer.')],
  not_found:[fr('Pièce introuvable'),fr('Elle a été supprimée ou n’est pas chargée. Choisissez-en une autre dans les réglages de la carte.')],
  version:[fr('Carte et intégration de versions différentes'),fr('Rechargez la page. Si rien ne change, redémarrez Home Assistant.')],
  unavailable:[fr('Pas de conseil pour le moment'),fr('La pièce ne répond pas. Vérifiez Hestia Confort dans les intégrations.')],
  reload:[fr('Un instant'),fr('Les réglages ont changé, la pièce se recharge.')],
  connection:[fr('Connexion perdue'),fr('La carte réessaie toute seule.')],
};
