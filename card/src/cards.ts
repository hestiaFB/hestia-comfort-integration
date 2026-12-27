// Every shape of the card, from a room's view or the home's (types.ts). Nothing is decided here: the level, the advice and
// their words come from the engine; this file only lays them out.
import {html,nothing,type TemplateResult} from 'lit';
import {currentLanguage,currentLocale,t} from './i18n';
import {acting,number,say} from './view';
import {absent,type Room} from './home-feed';
import {band,bars,head,hours,letter,line,lines,measure,picture,section,shares,state,strip,type Piece} from './parts';
import {icon} from './ui/icons';
import type {Advice,Home,NightLine,Section,View,Week} from './types';

/** What a card can do besides showing: « C'est voulu », opening a room, unfolding the list. */
export interface Acts {wanted?:(a:Advice)=>void;noted:string|null;open?:(entry:string)=>void;all:boolean;unfold:()=>void}

/** « 11 h 40 », « 11:40 AM ». */
export function clock(iso:string):string {
  const d=new Date(iso);
  return currentLanguage()==='fr'?`${d.getHours()} h ${String(d.getMinutes()).padStart(2,'0')}`:d.toLocaleTimeString(currentLocale(),{hour:'numeric',minute:'2-digit'});
}
const sameDay=(a:Date,b:Date)=>a.toDateString()===b.toDateString();
function since(iso:string,now:Date):string {
  const d=new Date(iso);
  if(sameDay(d,now))return t('depuis {hour}',{hour:clock(iso)});
  return t('depuis {day}',{day:sameDay(d,new Date(now.getTime()-864e5))?t('hier'):d.toLocaleDateString(currentLocale(),{day:'numeric',month:'long'})});
}
const weekday=(day:string)=>new Date(day+'T12:00:00').toLocaleDateString(currentLocale(),{weekday:'short'});
const noted=(a:Advice,acts:Acts)=>acts.noted!==null&&acts.noted===a.room+a.subject;
const banner=(a:Advice,where:string|null,acts:Acts)=>band(a,where,acts.wanted&&a.room?()=>acts.wanted!(a):undefined,noted(a,acts));
const tone=(a:Advice|null)=>!a||a.mood==='neutral'?'neutral':a.mood==='calm'?'ok':a.mood;
/** The room the advice is about, when it is another one of the same air. */
const elsewhere=(v:View)=>v.volume.find(p=>p.entry_id===v.advice.room)?.title??null;
/** The card's frame, tinted by the advice's mood. */
const card=(mood:string,body:unknown)=>html`<ha-card class="carte" data-c=${mood}>${body}</ha-card>`;
const small=(mood:string,body:unknown)=>html`<ha-card class="carte mini" data-c=${mood}><div class="un">${body}</div></ha-card>`;

// ---- One room ----

const range=(v:View)=>v.today.low==null||v.today.high==null?'':t('{low} à {high} °C',{low:number(v.today.low),high:number(v.today.high)});
const temperatureOf=(v:View)=>v.level.parts.temperature?.value??null;
/** The room's measures on their scales, the one that makes the level first. */
function why(v:View):Piece {
  const keys=(['co2','pm25','temperature','humidity','voc'] as const).filter(k=>v.level.parts[k]).sort((a,b)=>v.level.parts[b]!.level-v.level.parts[a]!.level);
  // A room that is not heated has no level: no scale to compare it with.
  if(!keys.length||!v.heated)return nothing;
  const several=keys.length>1;
  const missing=v.level.unmeasured.includes('air')?t('L’air n’est pas mesuré.'):v.level.unmeasured.includes('temperature')?t('La température n’est pas mesurée.'):'';
  return section(t('Pourquoi'),several?t('la moins bonne compte'):'',html`${keys.map(k=>measure(k,v))}${missing?html`<p class="nw-say">${missing}</p>`:nothing}`);
}
function night(v:View):Piece {
  const n=v.night;if(!n)return nothing;
  const at=(x:string)=>{const [h,m]=x.split(':').map(Number);return clock(new Date(2026,0,1,h,m).toISOString()).replace(/ h 00$/,' h');};
  return section(t('La nuit dernière'),t('{from} à {to}',{from:at(n.from),to:at(n.to)}),html`<div class="avec">${letter(n.letter)}<p><b>${say(n.words[0])}</b>${n.words[1]?html`<small>${say(n.words[1])}</small>`:nothing}</p></div>
    ${strip(n.strip,say(n.words[0]))}`);
}
function today(v:View,now:Date):Piece {
  if(!v.heated||!/\d/.test(v.today.strip))return nothing;
  return section(t('Aujourd’hui'),t('jusqu’à {hour}',{hour:clock(now.toISOString())}),html`${strip(v.today.strip,t('Niveau de confort de la journée'))}${hours()}`);
}
function humidity(v:View):Piece {
  // On its scale in « Pourquoi »; a room without a level has no scale.
  const h=v.humidity;if(h.value==null||(v.heated&&v.level.parts.humidity))return nothing;
  const words:Record<string,string>={very_dry:t('air très sec'),dry:t('air sec'),slightly_dry:t('air un peu sec'),normal:t('normale'),slightly_humid:t('un peu élevée'),humid:t('élevée'),very_humid:t('très élevée')};
  return line(icon('drop'),t('Humidité'),(h.label&&words[h.label])||'',number(h.value,0)+' %');
}
function windows(v:View,now:Date):Piece {
  const o=v.openings,open=o.open.length;if(!o.total)return nothing;
  const when=o.since?since(o.since,now):'';
  const said=open?`${o.open.join(', ')} · ${when}`:o.total>1?t('fermées {since}',{since:when}):t('fermée {since}',{since:when});
  return line(icon('window'),o.total>1?t('Fenêtres'):t('Fenêtre'),said.replace(/ · $/,'').trim(),open?t('{n} sur {total}',{n:open,total:o.total}):'');
}
function know(v:View,now:Date):Piece {
  const list=[humidity(v),windows(v,now),v.outdoor==null?nothing:line(icon('temp'),t('Dehors'),'',number(v.outdoor)+' °C'),
    v.vmc.slow||v.vmc.fast||v.vmc.running?line(icon('vmc'),t('Ventilation'),v.vmc.running?t('en marche'):v.vmc.fast?t('à faire tourner vite'):t('à faire tourner'),''):nothing,
    v.volume.length?line(icon('link'),t('Même air que'),v.volume.map(p=>p.title).join(', ')):nothing].filter((x):x is TemplateResult=>x!==nothing);
  return list.length?section(t('À savoir'),'',lines(list)):nothing;
}
/** The room's last seven days, a strip a day. */
function weekStrips(v:View):Piece {
  const w=v.week;if(!w?.days)return nothing;
  return section(t('Cette semaine'),'',html`<div class="avec">${letter(w.letter)}<p><b>${say(w.words[0])}</b>${w.words[1]?html`<small>${say(w.words[1])}</small>`:nothing}</p></div>
    <div class="semaine">${w.days.map(d=>html`<span>${weekday(d.day)}</span>${strip(d.strip,weekday(d.day),true)}`)}<span></span>${hours()}</div>`);
}
export function room(v:View,title:string,sections:Section[],acts:Acts,now:Date):TemplateResult {
  const parts:Record<string,()=>Piece>={why:()=>why(v),night:()=>night(v),today:()=>today(v,now),week:()=>weekStrips(v),know:()=>know(v,now)};
  // In the morning, a bedroom's night comes first: that is when it is read.
  const order=v.night&&now.getHours()<12&&sections.includes('night')?(['night',...sections.filter(s=>s!=='night')] as Section[]):sections;
  return card(tone(v.advice),html`${head(title,state(v.level),temperatureOf(v),range(v))}${banner(v.advice,elsewhere(v),acts)}${order.map(s=>parts[s]?.()??nothing)}`);
}
/** The one line under a room's name: the gesture when there is one, else its state. */
const saidOf=(v:View)=>acting(v.advice)&&(!v.advice.room||v.advice.room===v.entry_id)?`${say(v.advice.title)} · ${say(v.level.state)}`:say(v.level.state);
export const tile=(v:View,title:string,acts:Acts)=>card(tone(v.advice),html`${head(title,state(v.level),temperatureOf(v),v.level.cause&&!['cold','hot'].includes(v.level.cause)?say(v.level.measure):range(v))}${banner(v.advice,elsewhere(v),acts)}`);
export const mini=(v:View,title:string)=>small(tone(v.advice),html`${bars(v.level.level)}<p><b>${title}</b><small>${saidOf(v)}</small></p><span class="val">${temperatureOf(v)==null?'':number(temperatureOf(v)!)+' °C'}</span>`);
const warning=(a:Advice,where:string)=>small(tone(a),html`${icon(picture(a),'grand')}<p><b>${say(a.title)}</b><small>${where} · ${say(a.line)}</small></p>`);
export const alert=(v:View,title:string)=>acting(v.advice)?warning(v.advice,title):null;
/** The measures of the air, or the temperature, alone. */
export function measures(v:View,title:string,which:'air'|'temperature'):TemplateResult {
  const list=(which==='air'?(['co2','pm25','voc'] as const):(['temperature'] as const)).map(k=>measure(k,v)).filter(x=>x!==nothing);
  return card('neutral',section(which==='air'?t('Air'):t('Température'),title,list.length?list:html`<p class="nw-say">${which==='air'?t('L’air n’est pas mesuré.'):t('La température n’est pas mesurée.')}</p>`));
}
export const week=(v:View,title:string)=>card('neutral',html`<h2 class="nw-title">${title}</h2>${v.week?weekStrips(v):html`<p class="nw-say">${t('Pas encore assez de mesures.')}</p>`}`);
/** The nights of one or several bedrooms, seven letters each. */
export function nights(rooms:View[]):TemplateResult {
  const list=rooms.filter(v=>v.nights.length);
  const seven=(l:NightLine[])=>[...l.slice(0,7)].reverse();
  return card('neutral',section(t('Nuits'),t('cette semaine'),list.length?list.map(v=>html`<div class="chambre"><p><b>${v.title}</b></p><div class="sept">${seven(v.nights).map(n=>html`<span>${letter(n.letter)}${weekday(n.day)}</span>`)}</div></div>`)
    :html`<p class="nw-say">${t('Pas encore de nuit mesurée dans une chambre.')}</p>`));
}

// ---- The home ----

const alive=(rooms:Room[])=>rooms.filter((r):r is View=>!absent(r));
/** The least comfortable first; the rooms without a level last. */
const sorted=(rooms:Room[])=>[...rooms].sort((a,b)=>weight(b)-weight(a)||a.title.localeCompare(b.title));
/** A room where nobody is comes after the others of the same level. */
const weight=(r:Room)=>absent(r)?-2:(acting(r.advice)&&r.advice.room===r.entry_id?10:0)+(r.level.level??-1)-(r.level.nobody?.5:0);
const SHOWN=3;
function row(r:Room,acts:Acts):TemplateResult {
  const body=absent(r)?line(bars(null),r.title,t('ne répond pas')):line(bars(r.level.level),r.title,saidOf(r),say(r.level.measure));
  return absent(r)||!acts.open?body:html`<button type="button" class="piece" @click=${()=>acts.open!(r.entry_id)}>${body}</button>`;
}
/** Every room that is not comfortable, and three at least; the comfortable ones left over behind one line. */
function rows(rooms:Room[],acts:Acts):Piece {
  const list=sorted(rooms),kept=acts.all?list.length:Math.max(SHOWN,list.filter(r=>!absent(r)&&weight(r)>0).length);
  const quiet=list.slice(kept).filter(r=>!absent(r)&&r.level.level===0),shown=quiet.length>1?list.filter(r=>!quiet.includes(r)):list;
  return html`${lines(shown.map(r=>row(r,acts)))}${quiet.length>1?html`<button type="button" class="reste" @click=${acts.unfold}>${t('Et {n} pièces confortables',{n:quiet.length})}${icon('chevron')}</button>`:nothing}`;
}
function lastNights(rooms:Room[]):Piece {
  const list=alive(rooms).filter(v=>v.night);
  return list.length?section(t('La nuit dernière'),'',lines(list.map(v=>line(letter(v.night!.letter,true),v.title,[say(v.night!.words[0]),v.night!.words[1]&&v.night!.cause?say(v.night!.words[1]):''].filter(Boolean).join('. ').replace('..','.'))))):nothing;
}
const homeWeek=(w:Week|null):Piece=>w?section(t('Cette semaine'),'',html`<div class="avec">${letter(w.letter)}<p><b>${say(w.words[0])}</b>${w.words[1]?html`<small>${say(w.words[1])}</small>`:nothing}</p></div>${shares(w.shares)}`):nothing;
const outdoor=(rooms:Room[])=>alive(rooms).map(v=>v.outdoor).find(x=>x!=null)??null;
/** How many airs ask for a gesture: one line for the rooms that share one. */
const asked=(rooms:Room[])=>new Set(alive(rooms).filter(v=>acting(v.advice)).map(v=>v.advice.room??v.unit)).size;
function top(rooms:Room[],home:Home,title:string,acts:Acts):TemplateResult {
  const n=asked(rooms),a=home.advice;
  return html`${head(title,n?html`<span class="nw-chip geste">${n>1?t('{n} gestes',{n}):t('1 geste')}</span>`:nothing,outdoor(rooms),t('dehors'))}
    ${a?banner(a,a.place??null,acts):html`<p class="nw-say">${t('Aucune pièce ne répond.')}</p>`}`;
}
export function homeCard(rooms:Room[],home:Home,title:string,sections:Section[],acts:Acts):TemplateResult {
  const uncomfortable=alive(rooms).filter(v=>(v.level.level??0)>=2).length;
  const parts:Record<string,()=>Piece>={rooms:()=>section(t('Vos pièces'),uncomfortable?uncomfortable>1?t('{n} inconfortables',{n:uncomfortable}):t('1 inconfortable'):'',rows(rooms,acts)),
    nights:()=>lastNights(rooms),week:()=>homeWeek(home.week)};
  return card(tone(home.advice),html`${top(rooms,home,title,acts)}${sections.map(s=>parts[s]?.()??nothing)}`);
}
export const homeTile=(rooms:Room[],home:Home,title:string,acts:Acts)=>card(tone(home.advice),top(rooms,home,title,acts));
export const homeList=(rooms:Room[],title:string,acts:Acts)=>card('neutral',section(title,'',lines(sorted(rooms).map(r=>row(r,acts))),false));
export function homeMini(rooms:Room[],home:Home,title:string):TemplateResult {
  const a=home.advice,out=outdoor(rooms),worst=alive(rooms).reduce<number|null>((m,v)=>v.level.level==null?m:Math.max(m??0,v.level.level),null);
  const said=!a?t('Aucune pièce ne répond.'):acting(a)?[a.place,say(a.title)].filter(Boolean).join(' · '):say(a.line);
  return small(tone(a),html`${bars(worst)}<p><b>${title}</b><small>${said}</small></p><span class="val">${out==null?'':number(out)+' °C'}</span>`);
}
export const homeAlert=(home:Home)=>acting(home.advice)?warning(home.advice!,home.advice!.place??''):null;
