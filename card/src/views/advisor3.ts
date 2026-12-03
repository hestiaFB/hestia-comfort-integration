import {html,nothing,type TemplateResult} from 'lit';
import {INSIGHT_GROUPS,type Level,type InsightGroup} from '../types';
import {icon} from '../ui/icons';
import {t,tx} from '../i18n';

/** The 3.0 advisor's decision for the room, as the HA de test publishes it (`sensor.conseil_3_<pièce>`), read by the card
 *  in place of the 2.1 advice: the banner, « À savoir » and « Pourquoi ? » (PASSAGE-CONFORT-3.md, the bridge of 1 November).
 *  The measures, tiles and modules stay the 2.1 view's. */
export interface Advisor3 {
  title:string;
  attributes:Record<string,unknown>;
  /** « Ce conseil ne va pas »: sends the household's opinion. */
  send?:(kind:string)=>void;
  /** What the last opinion sent answered, shown in place of the buttons. */
  said?:string;
}
interface Slide3 {title:string;line:string;disk:string;level:Level;pill:string;learned?:string;cap?:string;night?:string;when?:string}
/** A slot's gesture is said for its slot (advisor/slots.py), never « Maintenant » above « vers 15 h ». */
const SLOTS:Record<string,string>={matin:'Ce matin',apres_midi:'Cet après-midi',soir:'Ce soir',nuit:'Cette nuit'};

const str=(x:unknown)=>typeof x==='string'?x:'';
const list=(x:unknown)=>Array.isArray(x)?x.filter((i):i is string=>typeof i==='string'):[];
/** The icon of each gesture, as the 2.1 banner draws its disk. */
const DISKS:Record<string,string>={nothing:'check',open:'open',open_more:'air',close:'shut',boost:'vmc',boost_off:'vmc',purify:'fan',
  purify_off:'fan',shutter_close:'window',shutter_open:'window',heat_on:'flame',heat_to:'flame',heat_stop:'flame',keep:'open'};
/** How sure the effect the gesture rests on is (advisor/proof.py), said under the gesture. */
const PROOF:Record<string,string>={proven:'effet avéré dans cette pièce',reinforced:'effet probable',supposed:'effet supposé'};
/** Why the banner says what it says: the rule, in a plain sentence. */
const RULES:Record<string,string>={nothing:'Aucun geste ne ferait mieux : la pièce va bien comme elle est.',
  insignificant:'Un geste changerait trop peu pour valoir la peine.',kept:'Le conseil précédent reste le meilleur.',
  unproven:'Un geste aiderait peut-être, mais son effet n’est pas encore prouvé dans cette pièce : il est à essayer.',
  best:'C’est le geste qui aide le plus, comparé à ne rien faire.',safety:'Une règle de sécurité impose ce geste.',
  overheat:'La pièce dépasse sa consigne depuis un moment : c’est une mesure, pas une prévision.',
  stale:'Le CO₂ mesuré est trop haut : l’air est à renouveler. C’est une mesure, pas une prévision.',
  doubtful:'Une mesure semble fausse : pas de conseil tant qu’elle l’est.',
  waiting:'Le moteur de conseil redémarre ; il reprend la pièce dès son premier passage.',
  creneau:'C’est le meilleur moment de ce créneau, choisi à son début : il ne changera plus d’ici là.',
  urgent:'Une mesure est trop haute : à faire maintenant. C’est une mesure, pas une prévision.'};
const LIMITS:Record<string,string>={rain:'il pleut',rain_soon:'la pluie pourrait arriver',rain_maybe:'la pluie pourrait arriver : pas de nouvelle aération',gusts:'rafales de vent',vigilance:'vigilance météo',
  away:'la maison est en mode absence',frost:'le gel est annoncé'};
const SOURCES:Record<string,string>={co2:'CO₂',voc:'COV',particles:'particules',humidity:'humidité'};

/** The room asleep (advice.py `reveil`): its waking hour, « 7 h » or « 6 h 45 »; nothing by day. */
export function wake3(a:Record<string,unknown>):string|undefined{
  const at=a.nuit===true?Date.parse(str(a.reveil)):NaN;if(Number.isNaN(at))return undefined;
  const d=new Date(at),h=d.getHours(),m=d.getMinutes();return m?`${h} h ${String(m).padStart(2,'0')}`:`${h} h`;
}

/** The minutes left before shutting, from the time the engine gave: the card counts down between two of its steps. */
export function countdown(a:Record<string,unknown>,now=Date.now()):string|null{
  const at=str(a.refermer_a);if(!at)return null;
  const left=Math.ceil((Date.parse(at)-now)/60000);
  return left>0?`Laissez ouvert encore ${left} min`:'Refermez';
}

/** The colour and the pill, the charter's meanings on the family the engine says (room/advice.py `famille`, moteur 3.18.0,
 *  niak-comfort/docs/ETAT-DES-LIEUX-MOTEUR.md): blue, nothing to do (« Tout va bien », « Au mieux », an airing « En cours »);
 *  green, a slot's good moment to seize (« Bon moment »); orange, a gesture that matters now (« À faire »: an urgency, or
 *  shutting what is open); red, a warning (« Attention »); grey when the card cannot tell. Frank, 16 November: one family,
 *  one colour, one pill — orange stays rare, so it means it. Before 3.18.0, from the gesture: orange for a gesture, red for
 *  safety, green for one to try, blue otherwise. */
export function level3(x:Advisor3):{level:Level;pill:string}{
  const a=x.attributes,rule=str(a.regle),gesture=str(a.geste)||'nothing',family=str(a.famille);
  if(rule==='doubtful')return {level:'neutral',pill:'À vérifier'};
  if(rule==='waiting')return {level:'neutral',pill:a.manque?'À vérifier':'Démarrage'};
  if(family){
    if(family==='securite')return {level:'urgent',pill:'Attention'};
    if(family==='urgence')return {level:'action',pill:'À faire'};
    if(family==='creneau')return {level:'benefit',pill:'Bon moment'};
    // An urgency left unfollowed, its measure still high: still worth doing, without hurry (moteur 3.23.2).
    if(family==='rappel')return {level:'action',pill:'Toujours utile'};
    // Shutting now, or the countdown over between two steps of the engine (`countdown`): « Refermez » is to do now.
    if(family==='reponse'&&gesture!=='nothing')
      return gesture==='close'&&(!a.apres||countdown(a)==='Refermez')?{level:'action',pill:'À faire'}:{level:'calm',pill:'En cours'};
    return {level:'calm',pill:a.hors_plage===true?'Au mieux':'Tout va bien'};
  }
  if(rule==='safety')return {level:'urgent',pill:'Attention'};
  // « Laissez ouvert »: the gesture is done, nothing more to do (advisor/decide.py `keep`).
  if(gesture==='keep')return {level:'calm',pill:'Au mieux'};
  if(gesture!=='nothing')return {level:'action',pill:'Geste conseillé'};
  if(str(a.a_essayer))return {level:'benefit',pill:'À saisir'};
  // Read on the measures by the engine (room/advice.py `hors_plage`, 9 November); the line only for an older engine.
  if(typeof a.hors_plage==='boolean')return {level:'calm',pill:a.hors_plage?'Au mieux':'Tout va bien'};
  return {level:'calm',pill:['insignificant','unproven'].includes(rule)||beyond(a)?'Au mieux':'Tout va bien'};
}
/** « Rien à faire » while a measure stays out of its range or mark: the engine's line says so (advisor/words.py). */
const beyond=(a:Record<string,unknown>)=>/aucun geste ne ferait vraiment mieux|rien de mieux à faire pour l’instant|rien de mieux à faire pour l'instant|^(Ouverte ou fermée|Ouverte|Fermée) :/i.test(str(a.phrase));

/** The pictogram of a gesture to try, from its first words (« Aérez 20 min », « Lancez la VMC »…). */
const TRY_DISKS:[RegExp,string][]=[[/^(Aérez|Ouvrez|Entrouvrez)/i,'open'],[/VMC/i,'vmc'],[/purificateur/i,'fan'],[/chauff|poêle|radiateur/i,'flame'],[/volet/i,'window'],[/^(Fermez|Refermez)/i,'shut']];
/** « À essayer — Aérez 20 min : 60 % d'humidité à 20 h 45 au lieu de 66 %, sans doute » (advisor/words.py) as a banner:
 *  nothing else to do, so the trial is the advice (5 November: the banner said « Rien à faire » under « À saisir »). */
export function trial3(a:Record<string,unknown>):{title:string;line:string;disk:string}|null{
  const text=str(a.a_essayer).replace(/^À essayer\s*[—:–-]\s*/,'');
  if(!text||(str(a.geste)||'nothing')!=='nothing')return null;
  const k=text.indexOf(' : '),title=k>0?text.slice(0,k):text;
  return {title,line:k>0?text.slice(k+3):'',disk:TRY_DISKS.find(([re])=>re.test(title))?.[1]??'spark'};
}

export function slides3(x:Advisor3):Slide3[]{
  const a=x.attributes,gesture=str(a.geste)||'nothing',{level,pill}=level3(x),tried=level==='benefit'?trial3(a):null;
  const night=wake3(a),when=str(a.famille)==='creneau'?SLOTS[str(a.creneau)]:undefined;
  if(tried)return [{...tried,level,pill,cap:'À essayer',night}];
  const proof=gesture!=='nothing'&&!['safety','overheat','stale'].includes(str(a.regle))?PROOF[str(a.preuve)]:undefined;
  // « Optimisé par l'apprentissage » only for an effect this room has shown: a probable one is said « sans doute » in the line
  // (Chambre P, 3 November: the flask over a window it had never seen open).
  return [{title:countdown(a)??x.title,line:str(a.phrase),disk:str(a.regle)==='safety'?'rain':str(a.regle)==='waiting'?'clock':DISKS[gesture]??'check',level,pill,
    learned:str(a.preuve)==='proven'?proof:undefined,night,when}];
}

/** « À savoir » from the 3.0 decision: what to try and the night first, then what is worth watching, then the passive advice.
 *  The card keeps the headings its settings tick, and so many lines at most, the first headings first. */
export function factBox3(x:Advisor3,o:{show?:boolean;groups?:readonly InsightGroup[];max?:number}={}):TemplateResult|typeof nothing{
  if(o.show===false)return nothing;
  const a=x.attributes,doubts=typeof a.douteuses==='string'?[a.douteuses]:[],kept=new Set<string>(o.groups??INSIGHT_GROUPS);
  const aside=a.pas_maintenant&&typeof a.pas_maintenant==='object'?Object.entries(a.pas_maintenant as Record<string,string>):[];
  let left=o.max??8;
  const groups=[
    {id:'gesture',ic:'hand',title:'Pour le geste',lines:[str(a.a_essayer),str(a.cette_nuit),...aside.map(([what,until])=>`Mis de côté jusqu’à ${until} : ${what}`)].filter(Boolean)},
    {id:'watch',ic:'eye',title:'À surveiller',lines:doubts},
    // « Cette nuit, pensez à… » is a gesture: said once, under « Pour le geste ».
    {id:'know',ic:'info',title:'Bon à savoir',lines:list(a.bon_a_savoir).filter(l=>l!==str(a.cette_nuit))},
  ].filter(g=>kept.has(g.id)).map(g=>{const lines=g.lines.slice(0,Math.max(0,left));left-=lines.length;return {...g,lines};}).filter(g=>g.lines.length);
  return groups.length?html`<div class="nc-facts"><div class="nw-label">À savoir</div><div class="nc-facts-box nw-glass">${groups.map(g=>html`<section class="nc-facts-g" data-group=${g.id}>
    <h4>${icon(g.ic)}${g.title}</h4><ul>${g.lines.map(l=>html`<li>${icon(g.ic)}<span>${l}</span></li>`)}</ul></section>`)}</div></div>`:nothing;
}

interface DayRow {when:number;at:string;ic:string;kind:string;text:string;note?:string|TemplateResult}
const clock=(ms:number)=>{const d=new Date(ms),h=d.getHours(),m=d.getMinutes();return m?`${h} h ${String(m).padStart(2,'0')}`:`${h} h`;};
/** « Maintenant, puis » (Frank, 17 November): under the advice, the room's day — what was done, with what it did, what was
 *  missed, without reproach, then what comes, hour by hour: the gestures the later slots will likely ask and what « À
 *  venir » said (the heating, the rain). Two past lines at most, three to come. */
export function day3(a:Record<string,unknown>,events:{when:number;at:string;ic:string;text:string;note?:string|TemplateResult}[]=[],now=Date.now()):TemplateResult|typeof nothing{
  const items:DayRow[]=(Array.isArray(a.journee)?a.journee:[]).flatMap((x:unknown)=>{
    const r=x as Record<string,unknown>,when=Date.parse(str(r.heure));
    return Number.isNaN(when)?[]:[{when,at:clock(when),ic:str(r.genre)==='fait'?'check':'open',kind:str(r.genre),text:str(r.titre),note:str(r.detail)||undefined}];});
  const past=items.filter(i=>i.when<=now).slice(-2);
  const next=[...items.filter(i=>i.when>now),...events.filter(e=>e.when>now).map(e=>({...e,kind:e.ic==='heat'?'heat':e.ic==='rain'?'rain':e.ic==='sun'?'sun':'info'}))]
    .sort((x,y)=>x.when-y.when).slice(0,3);
  const rows=[...past,...next];
  return rows.length?html`<div class="nc-day"><div class="nc-day-h">${t('Aujourd’hui')}</div>${rows.map(r=>html`<div class="nc-day-r" data-k=${r.kind}>
    <span class="nc-day-t">${r.at}</span><span class="nc-day-d">${icon(r.ic)}</span><span class="nc-day-s"><b>${tx(r.text)}</b>${r.note?html` · ${typeof r.note==='string'?tx(r.note):r.note}`:nothing}</span></div>`)}</div>`:nothing;
}

const OPINIONS:[string,string][]=[['faux','Faux'],['inutile','Inutile'],['pas_maintenant','Pas maintenant']];

/** « Pourquoi ? » from the 3.0 decision: the rule, the scenarios compared, what holds back, the source seen, the proof. */
export function why3(x:Advisor3):TemplateResult{
  const a=x.attributes,{pill}=level3(x),rule=str(a.regle),limit=LIMITS[str(a.interdit)];
  const sources=a.sources&&typeof a.sources==='object'?Object.keys(a.sources as object).map(k=>SOURCES[k]??k):[];
  const row=(ic:string,label:string,text:string)=>html`<div class="nc-why-row">${icon(ic)}<span>${label}</span><b>${text}</b></div>`;
  const asked=str(a.geste)!=='nothing'||!!str(a.a_essayer);
  const said=pill==='Au mieux'&&str(a.geste||'nothing')==='nothing'&&!['safety','doubtful','waiting'].includes(rule)?'Une mesure sort de votre plage ou de son repère, mais aucun geste ne ferait mieux pour l’instant.':RULES[rule]??'';
  return html`<p class="nc-why-head"><b>Pourquoi « ${pill} » ?</b> ${said}</p>
    ${list(a.pourquoi).map(l=>row('clock','Scénario',l))}
    ${limit?row('alert','Ce qui limite',limit):nothing}
    ${wake3(a)?row('moon','Nuit',`pas d’aération proposée avant ${wake3(a)} ; une fenêtre ouverte ou un appareil allumé restent signalés`):nothing}
    ${sources.length?row('spark','Source en cours',sources.join(', ')+' : plus que d’habitude'):nothing}
    ${str(a.preuve)&&str(a.geste)!=='nothing'?row('flask','Preuve',PROOF[str(a.preuve)]??str(a.preuve)):nothing}
    ${x.send?html`<div class="nc-why-row nc-opinion">${icon('ask')}<span>Ce conseil ne va pas</span>${x.said?html`<b>${x.said}</b>`
      :html`<b>${OPINIONS.filter(([k])=>k!=='pas_maintenant'||(asked&&rule!=='safety')).map(([k,label])=>html`<button type="button" class="nw-badge" @click=${(e:Event)=>{e.stopPropagation();x.send!(k);}}>${label}</button>`)}</b>`}</div>`:nothing}`;
}
