// Every shape of the card, from a room's view or the home's (types.ts). Nothing is decided here: the level, the advice and
// their words come from the engine; this file only lays them out.
import {html,nothing,type TemplateResult} from 'lit';
import {currentLanguage,currentLocale,t} from './i18n';
import {acting,number,say} from './view';
import {absent,type Room} from './home-feed';
import {airHead,entity,bars,crest,figure,hours,isAir,letter,line,lines,measure,nightMarks,picture,rings,section,shares,source,state,strip,type Piece,type Said,type Top} from './parts';
import {icon} from './ui/icons';
import {clockTop} from './clock';
import type {Look} from './look';
import type {Advice,Home,NightLine,PartKey,Text,View,Week} from './types';

/** What a card can do besides showing: « C'est voulu », opening a room, unfolding the list. */
export interface Acts {wanted?:(a:Advice)=>void;noted:string|null;open?:(entry:string)=>void;all:boolean;unfold:()=>void;
  /** The parts folded or opened by hand; the others are as the settings say. */ folds:Record<string,boolean>;fold:(part:string,open:boolean)=>void;
  /** The hour picked on the home's clock, and how to pick one. */ hour?:number|null;pick?:(h:number|null)=>void;
  /** The hour under the mouse. */ hovered?:number|null;peek?:(h:number|null)=>void}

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
const tone=(a:Advice|null)=>a?.mood??'neutral';
/** The room the advice is about, when it is another one of the same air. */
const elsewhere=(v:View)=>v.volume.find(p=>p.entry_id===v.advice.room)?.title??null;
/** A card without an advice of its own. */
const card=(mood:string,body:unknown)=>html`<ha-card class="carte" data-c=${mood}>${body}</ha-card>`;
/** A card that starts with its advice. `see`: its figures open their history; not on a folded tile, where a tap unfolds.
 *  « Rien à faire » can be left out, a gesture or a problem never. */
function headed(top:Top,a:Advice|null,where:string|null,of:View|undefined,look:Look,acts:Acts,see:boolean,body:unknown):TemplateResult {
  const said:Said|null=!a||(!look.show_calm&&a.subject==='nothing'&&a.gesture==='none')?null:{advice:a,where,see:see&&of&&a.about?source(of,a.about.key):undefined,unit:of?.observations?.voc?.unit??undefined,
    wanted:acts.wanted&&a.room?()=>acts.wanted!(a):undefined,noted:noted(a,acts)};
  return html`<ha-card class="carte entete">${crest(top,said,tone(a))}${body}</ha-card>`;
}
const small=(mood:string,body:unknown)=>html`<ha-card class="carte mini" data-c=${mood}><div class="un">${body}</div></ha-card>`;

// ---- One room ----

const range=(v:View)=>v.today.low==null||v.today.high==null?'':t('{low} à {high} °C',{low:number(v.today.low),high:number(v.today.high)});
const temperatureOf=(v:View)=>v.level.parts.temperature?.value??null;
/** One part of a complete card, also a card of its own: its name, a word beside it, what it holds. */
interface Block {name:string;aside?:string;brief?:string;body:unknown}
/** A part of a card, under a title that folds it; folded, `brief` says the essential beside the title. */
function inside(key:string,b:Block|null,look:Look,acts:Acts):Piece {
  if(!b)return nothing;
  const open=acts.folds[key]??!look.folded.includes(key);
  return html`<section class="sec ${open?'':'plie'}"><h3 class="t"><button type="button" class="nw-fold-head" aria-expanded=${open} @click=${()=>acts.fold(key,!open)}><b>${b.name}</b><span class="nw-sum">${(open?b.aside:b.brief)??''}</span><span class="nw-chevron">${icon('chevron')}</span></button></h3>
    ${open?html`<div class="nw-panel">${b.body}</div>`:nothing}</section>`;
}
/** A part alone on its card; `title`: whose it is, in place of the word beside its name. */
const alone=(b:Block|null,title:string,look:Look,empty:string)=>card('neutral',look.show_title
  ?section(b?.name??title,b?title:'',b?.body??html`<p class="nw-say">${empty}</p>`):b?html`<div class="nw-panel">${b.body}</div>`:html`<p class="nw-say">${empty}</p>`);
const pick=(list:string[],parts:Record<string,()=>Piece>)=>list.map(k=>parts[k]?.()??nothing).filter((x):x is TemplateResult=>x!==nothing);

/** The room's measures, always in the order chosen: what is felt, then the air. */
function measured(v:View,look:Look,acts:Acts,keys=look.measures as PartKey[],air=t('Air')):TemplateResult|null {
  const some=(list:Piece[])=>list.filter((x):x is TemplateResult=>x!==nothing);
  if(look.measure_style==='figures'||!v.heated){const list=some(keys.map(k=>figure(k,v)));return list.length?lines(list):null;}
  // The air's measures share their rings, where the first of them is; one tap shows their scales, with the limits.
  const together=look.measure_style==='rings'?keys.filter(isAir).filter(k=>v.level.parts[k]):[],flat=acts.folds.air===true,turn=()=>acts.fold('air',!flat);
  const list=some(keys.flatMap(k=>{
    if(!isAir(k)||!together.length)return [measure(k,v)];
    if(k!==together[0])return [];
    return flat?[html`<div class="mesure">${airHead(air,turn,t('voir les anneaux'))}</div>`,...together.map(x=>measure(x,v))]:[rings(together,v,air,turn)];
  }));
  return list.length?html`${list}`:null;
}
function why(v:View,look:Look,acts:Acts):Block|null {
  // A room that is not heated has no level: no scale to compare it with.
  const body=v.heated?measured(v,look,acts):null;if(!body)return null;
  const missing=v.level.unmeasured.includes('air')?t('L’air n’est pas mesuré.'):v.level.unmeasured.includes('temperature')?t('La température n’est pas mesurée.'):'';
  return {name:t('Pourquoi'),brief:say(v.level.state),aside:Object.keys(v.level.parts).length>1?t('la moins bonne compte'):'',body:html`${body}${missing?html`<p class="nw-say">${missing}</p>`:nothing}`};
}
const seven=(l:NightLine[])=>html`<div class="sept">${[...l.slice(0,7)].reverse().map(n=>html`<span>${letter(n.letter)}${weekday(n.day)}</span>`)}</div>`;
/** A note: its letter, how it went, and what goes with it. */
const note=(of:string,said:readonly [Text,Text|null],see?:string):TemplateResult=>html`<div class="avec" data-see=${see??nothing} role=${see?'button':nothing} tabindex=${see?0:nothing}>${letter(of)}<p><b>${say(said[0])}</b>${said[1]?html`<small>${say(said[1])}</small>`:nothing}</p></div>`;
function night(v:View,look:Look):Block|null {
  const n=v.night;if(!n)return null;
  const at=(x:string)=>{const [h,m]=x.split(':').map(Number);return clock(new Date(2026,0,1,h,m).toISOString()).replace(/ h 00$/,' h');};
  return {name:t('La nuit dernière'),brief:`${n.letter} · ${say(n.words[0])}`,aside:t('{from} à {to}',{from:at(n.from),to:at(n.to)}),
    body:html`<div class="suite">${pick(look.night_parts,{note:()=>note(n.letter,n.words,entity(v.entities?.night)),strip:()=>html`<div>${strip(n.strip,say(n.words[0]),false,entity(v.entities?.level))}${hours(nightMarks(n.from,n.to,at))}</div>`,seven:()=>seven(v.nights)})}</div>`};
}
/** The share of each level in a strip, in whole percents that add up to a hundred. */
export function sharesOf(slots:string):number[] {
  const counts=[0,1,2,3].map(n=>slots.split(String(n)).length-1),total=counts.reduce((a,b)=>a+b,0);if(!total)return [0,0,0,0];
  const exact=counts.map(n=>100*n/total),whole=exact.map(Math.floor);
  const order=[0,1,2,3].sort((a,b)=>(exact[b]-whole[b])-(exact[a]-whole[a]));
  for(let i=0,left=100-whole.reduce((a,b)=>a+b,0);i<left;i++)whole[order[i]]++;
  return whole;
}
function today(v:View,look:Look,now:Date):Block|null {
  if(!v.heated||!/\d/.test(v.today.strip))return null;
  return {name:t('Aujourd’hui'),brief:range(v),aside:t('jusqu’à {hour}',{hour:clock(now.toISOString())}),body:html`<div class="suite">${pick(look.today_parts,{
    strip:()=>html`<div>${strip(v.today.strip,t('Niveau de confort de la journée'),false,entity(v.entities?.level))}${hours()}</div>`,
    range:()=>range(v)?line(icon('temp'),t('Le plus bas et le plus haut'),'',range(v),'',source(v,'temperature')):nothing,shares:()=>html`<div>${shares(sharesOf(v.today.strip))}</div>`})}</div>`};
}
const weekBlock=(w:Week,look:Look,more:Record<string,()=>Piece>):Block=>({name:t('Cette semaine'),brief:`${w.letter} · ${say(w.words[0])}`,
  body:html`<div class="suite">${pick(look.week_parts,{note:()=>note(w.letter,w.words),shares:()=>html`<div>${shares(w.shares)}</div>`,...more})}</div>`});
/** The room's last seven days: the note, the share of each level, a strip a day. */
const week=(v:View,look:Look):Block|null=>v.week?weekBlock(v.week,look,{days:()=>v.week!.days?html`<div class="semaine">${v.week!.days.map(d=>html`<span>${weekday(d.day)}</span>${strip(d.strip,weekday(d.day),true,entity(v.entities?.level))}`)}<span></span>${hours()}</div>`:nothing}):null;
function humidity(v:View,shown:boolean):Piece {
  const h=v.humidity;if(h.value==null||shown)return nothing;
  const words:Record<string,string>={very_dry:t('air très sec'),dry:t('air sec'),slightly_dry:t('air un peu sec'),normal:t('normale'),slightly_humid:t('un peu élevée'),humid:t('élevée'),very_humid:t('très élevée')};
  return line(icon('drop'),t('Humidité'),(h.label&&words[h.label])||'',number(h.value,0)+' %','',source(v,'humidity'));
}
/** One window opens its own history; several unfold, a line each. */
function windows(v:View,now:Date,acts:Acts):Piece {
  const o=v.openings,open=o.open.length;if(!o.total)return nothing;
  const when=o.since?since(o.since,now):'';
  const said=open?`${o.open.join(', ')} · ${when}`:o.total>1?t('fermées {since}',{since:when}):t('fermée {since}',{since:when});
  const list=o.list??[],wide=acts.folds.windows===true,row=(see?:string)=>line(icon('window'),o.total>1?t('Fenêtres'):t('Fenêtre'),said.replace(/ · $/,'').trim(),open?t('{n} sur {total}',{n:open,total:o.total}):'','',see);
  if(list.length<2)return row(entity(list[0]?.entity_id));
  return html`<div><button type="button" class="piece" aria-expanded=${wide} @click=${()=>acts.fold('windows',!wide)}>${row()}</button>${wide?html`<div class="sous-lignes">${list.map(w=>line(html`<span></span>`,w.name,'',w.open?t('ouverte'):t('fermée'),'',entity(w.entity_id)))}</div>`:nothing}</div>`;
}
/** `beside`: the card already shows its measures, the humidity is not said twice. */
function know(v:View,look:Look,now:Date,acts:Acts,beside=false):Block|null {
  const list=pick(look.know_parts,{humidity:()=>humidity(v,beside&&v.heated&&!!v.level.parts.humidity),windows:()=>windows(v,now,acts),
    outdoor:()=>v.outdoor==null?nothing:line(icon('temp'),t('Dehors'),'',number(v.outdoor)+' °C','',source(v,'outdoor')),
    vmc:()=>v.vmc.slow||v.vmc.fast||v.vmc.running?line(icon('vmc'),t('Ventilation'),v.vmc.running?t('en marche'):v.vmc.fast?t('à faire tourner vite'):t('à faire tourner'),'','',source(v,'ventilation')):nothing,
    volume:()=>v.volume.length?line(icon('link'),t('Même air que'),v.volume.map(p=>p.title).join(', ')):nothing});
  return list.length?{name:t('À savoir'),brief:v.openings.open.length?v.openings.open.join(', '):v.openings.total?v.openings.total>1?t('fenêtres fermées'):t('fenêtre fermée'):v.outdoor==null?'':t('{v} °C dehors',{v:number(v.outdoor)}),body:lines(list)}:null;
}
function roomParts(v:View,look:Look,acts:Acts,now:Date):Piece[] {
  const shown=look.sections,parts:Record<string,()=>Block|null>={why:()=>why(v,look,acts),night:()=>night(v,look),today:()=>today(v,look,now),week:()=>week(v,look),
    know:()=>know(v,look,now,acts,shown.includes('why')&&look.measures.includes('humidity'))};
  // In the morning, a bedroom's night comes first: that is when it is read.
  const order=look.night_first&&v.night&&now.getHours()<12&&shown.includes('night')?['night',...shown.filter(s=>s!=='night')]:shown;
  return order.map(s=>inside(s,parts[s]?.()??null,look,acts));
}
/** A room's own top. Its temperature is written once: in the ring when it is what bothers, else beside the name. */
function roomCard(v:View,title:string,look:Look,acts:Acts,see:boolean,body:unknown):TemplateResult {
  const a=v.advice,degrees=temperatureOf(v),shown=a.about?.key==='temperature'&&a.about.room===v.entry_id&&(look.show_calm||a.subject!=='nothing');
  return headed({title,reading:look.show_temperature&&degrees!==null&&!shown?{value:degrees,see:see?source(v,'temperature'):undefined}:null,
    level:look.show_level?state(v.level,see?entity(v.entities?.level):undefined):nothing,aside:look.show_range?range(v):''},a,elsewhere(v),a.about?.room===v.entry_id?v:undefined,look,acts,see,body);
}
export const room=(v:View,title:string,look:Look,acts:Acts,now:Date)=>roomCard(v,title,look,acts,true,roomParts(v,look,acts,now));
/** The small bar under a tile: a tap unfolds it. */
const grip=html`<span class="poignee" aria-hidden="true"></span>`;
/** The one line under a room's name: the gesture when there is one, else its state. */
const saidOf=(v:View)=>acting(v.advice)&&(!v.advice.room||v.advice.room===v.entry_id)?`${say(v.advice.title)} · ${say(v.level.state)}`:say(v.level.state);
/** `open`: unfolded with its parts, null when it does not unfold. */
export const tile=(v:View,title:string,look:Look,acts:Acts,now:Date,open:boolean|null)=>roomCard(v,title,look,acts,open===true,html`${open===null?nothing:grip}${open?roomParts(v,look,acts,now):nothing}`);
/** One line: the bars, the words, then the figures chosen, the first one large. */
const single=(mood:string,level:number|null,title:string,said:string,values:TemplateResult[],look:Look)=>small(mood,html`${look.show_level?bars(level):nothing}<p><b>${title}</b>${look.mini_words?html`<small>${said}</small>`:nothing}</p>${values.length?html`<span class="vals">${values}</span>`:nothing}`);
const val=(x:string)=>html`<span class="val">${x}</span>`;
const graded=(of:string|undefined,when:string):Piece=>of?html`<span class="note">${letter(of,true)}<small>${when}</small></span>`:nothing;
export function mini(v:View,title:string,look:Look):TemplateResult {
  const p=v.level.parts,degrees=temperatureOf(v);
  return single(tone(v.advice),v.level.level,title,saidOf(v),pick(look.mini_values,{temperature:()=>degrees==null?nothing:val(number(degrees)+' °C'),humidity:()=>v.humidity.value==null?nothing:val(number(v.humidity.value,0)+' %'),
    co2:()=>p.co2?val(number(Math.round(p.co2.value/10)*10)+' ppm'):nothing,week:()=>graded(v.week?.letter,t('semaine')),night:()=>graded(v.night?.letter,t('nuit'))}),look);
}
const warning=(a:Advice,where:string)=>small(tone(a),html`${icon(picture(a),'grand')}<p><b>${say(a.title)}</b><small>${where} · ${say(a.line)}</small></p>`);
export const alert=(v:View,title:string)=>acting(v.advice)?warning(v.advice,title):null;
/** One part of a room, alone on its card. */
export function piece(v:View,title:string,format:'measures'|'temperature'|'humidity'|'air'|'today'|'night'|'week'|'know',look:Look,acts:Acts,now:Date):TemplateResult {
  const cold=v.heated?'':t('Une pièce non chauffée n’a pas de niveau de confort.');
  const some=(name:string,keys:PartKey[]|undefined,empty:string,air?:string)=>{const body=measured(v,look,acts,keys,air);return alone(body&&{name,body},title,look,empty);};
  switch(format){
    case 'measures':return some(t('Mesures'),undefined,t('Pas encore de mesures.'));
    case 'temperature':return some(t('Température'),['temperature'],t('La température n’est pas mesurée.'));
    case 'humidity':return some(t('Humidité'),['humidity'],t('L’humidité n’est pas mesurée.'));
    case 'air':return some(t('Air'),undefined,t('L’air n’est pas mesuré.'),'');
    case 'today':return alone(today(v,look,now),title,look,cold||t('Pas encore de mesures.'));
    case 'night':return alone(night(v,look),title,look,v.bedroom?t('Pas encore de nuit mesurée.'):t('Cette pièce n’est pas une chambre : elle n’a pas de note de la nuit.'));
    case 'week':return alone(week(v,look),title,look,cold||t('Pas encore de mesures.'));
    case 'know':return alone(know(v,look,now,acts),title,look,t('Rien à signaler.'));
  }
}
const sevenNights=(rooms:View[])=>rooms.map(v=>html`<div class="chambre"><p><b>${v.title}</b></p>${seven(v.nights)}</div>`);
/** The nights of one or several bedrooms, seven letters each. */
export function nights(rooms:View[],look:Look):TemplateResult {
  const list=rooms.filter(v=>v.nights.length);
  return alone(list.length?{name:t('Nuits'),body:html`${sevenNights(list)}`}:null,t('cette semaine'),look,t('Pas encore de nuit mesurée dans une chambre.'));
}

// ---- The home ----

const alive=(rooms:Room[])=>rooms.filter((r):r is View=>!absent(r));
/** The least comfortable first; the rooms without a level last. */
const sorted=(rooms:Room[])=>[...rooms].sort((a,b)=>weight(b)-weight(a)||a.title.localeCompare(b.title));
/** A room where nobody is comes after the others of the same level. */
const weight=(r:Room)=>absent(r)?-2:(acting(r.advice)&&r.advice.room===r.entry_id?10:0)+(r.level.level??-1)-(r.level.nobody?.5:0);
const SHOWN=3;
/** The rooms this card lists, in the order chosen. */
const listed=(rooms:Room[],look:Look)=>{
  const list=rooms.filter(r=>!look.rooms_hidden.includes(r.entry_id));
  return look.rooms_order==='name'?list.sort((a,b)=>a.title.localeCompare(b.title)):sorted(list);
};
const valueOf=(v:View,look:Look):unknown=>{
  const degrees=temperatureOf(v);
  return look.room_value==='week'?v.week?letter(v.week.letter,true):'':look.room_value==='temperature'?degrees==null?'':number(degrees)+' °C':say(v.level.measure);
};
function row(r:Room,look:Look,acts:Acts):TemplateResult {
  const body=absent(r)?line(bars(null),r.title,t('ne répond pas')):line(bars(r.level.level),r.title,saidOf(r),valueOf(r,look));
  return absent(r)||!acts.open?body:html`<button type="button" class="piece" @click=${()=>acts.open!(r.entry_id)}>${body}</button>`;
}
/** « auto »: every room that is not comfortable, and three at least; the comfortable ones left over behind one line. */
function rows(rooms:Room[],look:Look,acts:Acts):Piece {
  const list=listed(rooms,look),asks=(r:Room)=>absent(r)||weight(r)>0;
  if(look.rooms_shown==='uncomfortable'&&!acts.all){const some=list.filter(asks);return some.length?lines(some.map(r=>row(r,look,acts))):html`<p class="nw-say">${t('Toutes ces pièces sont confortables.')}</p>`;}
  const first=new Set(sorted(list).slice(0,look.rooms_shown==='all'||acts.all?list.length:Math.max(SHOWN,list.filter(r=>!absent(r)&&weight(r)>0).length)));
  const quiet=list.filter(r=>!first.has(r)&&!absent(r)&&r.level.level===0),shown=quiet.length>1?list.filter(r=>!quiet.includes(r)):list;
  return html`${lines(shown.map(r=>row(r,look,acts)))}${quiet.length>1?html`<button type="button" class="reste" @click=${acts.unfold}>${t('Et {n} pièces confortables',{n:quiet.length})}${icon('chevron')}</button>`:nothing}`;
}
function roomsBlock(rooms:Room[],look:Look,acts:Acts,name=t('Vos pièces')):Block {
  const n=alive(listed(rooms,look)).filter(v=>(v.level.level??0)>=2).length;
  const said=n?n>1?t('{n} inconfortables',{n}):t('1 inconfortable'):'';
  return {name,brief:said||t('{n} pièces',{n:listed(rooms,look).length}),aside:said,body:rows(rooms,look,acts)};
}
function lastNights(rooms:Room[],look:Look):Block|null {
  const list=alive(rooms).filter(v=>v.night);if(!list.length)return null;
  // Folded, the bedroom that slept the least well.
  const least=list.reduce((a,b)=>b.night!.letter>a.night!.letter?b:a),brief=`${least.night!.letter} · ${least.title}`;
  if(look.nights_style==='seven')return {name:t('Nuits'),brief,aside:t('cette semaine'),body:html`${sevenNights(list)}`};
  return {name:t('La nuit dernière'),brief,body:lines(list.map(v=>line(letter(v.night!.letter,true),v.title,[say(v.night!.words[0]),v.night!.words[1]&&v.night!.cause?say(v.night!.words[1]):''].filter(Boolean).join('. ').replace('..','.'))))};
}
/** The home's week; « rooms »: the note of each, the lowest first. */
const homeWeekBlock=(rooms:Room[],home:Home,look:Look):Block|null=>home.week?weekBlock(home.week,look,{rooms:()=>{
  const list=alive(rooms).filter(v=>v.week).sort((a,b)=>a.week!.score-b.week!.score);
  return list.length?lines(list.map(v=>line(letter(v.week!.letter,true),v.title,say(v.week!.words[1]??v.week!.words[0])))):nothing;}}):null;
const outdoor=(rooms:Room[])=>alive(rooms).map(v=>v.outdoor).find(x=>x!=null)??null;
/** The home's own temperature: the mean of the rooms that measure theirs, all of them or only the heated ones. A room
 *  taken off the list still counts. */
const indoor=(rooms:Room[],which:string):number|null=>{
  const found=alive(rooms).filter(v=>which==='home'||v.heated).map(temperatureOf).filter((x):x is number=>x!==null);
  return found.length?found.reduce((a,b)=>a+b,0)/found.length:null;
};
/** The temperature of the home's cards, what it is, and the outside when it is another one. */
function hero(rooms:Room[],look:Look,see:boolean):Pick<Top,'reading'|'aside'> {
  const out=outdoor(rooms),which=look.hero_temperature;
  if(which==='none')return {};
  if(which==='outdoor')return {reading:out===null?null:{value:out,of:t('dehors'),see:see?alive(rooms).filter(v=>v.outdoor!=null).map(v=>source(v,'outdoor')).find(x=>x):undefined}};
  const mean=indoor(rooms,which);
  return {reading:mean===null?null:{value:mean,of:which==='home'?t('toute la maison'):t('pièces chauffées')},aside:out===null?'':t('{v} °C dehors',{v:number(out)})};
}
/** How many airs ask for a gesture: one line for the rooms that share one. */
const asked=(rooms:Room[])=>new Set(alive(rooms).filter(v=>acting(v.advice)).map(v=>v.advice.room??v.unit)).size;
function top(rooms:Room[],home:Home,title:string,look:Look,acts:Acts,see:boolean,body:unknown):TemplateResult {
  const n=asked(rooms),a=home.advice;
  return headed({title,...hero(rooms,look,see),level:n>1?html`<span class="nw-chip geste">${t('{n} gestes',{n})}</span>`:nothing},a,a?.place??null,alive(rooms).find(v=>v.entry_id===a?.about?.room),look,acts,see,
    html`${a?nothing:html`<p class="nw-say">${t('Aucune pièce ne répond.')}</p>`}${body}`);
}
function homeParts(rooms:Room[],home:Home,look:Look,acts:Acts):Piece[] {
  const parts:Record<string,()=>Block|null>={rooms:()=>roomsBlock(rooms,look,acts),nights:()=>lastNights(rooms,look),week:()=>homeWeekBlock(rooms,home,look)};
  return look.sections.map(s=>inside(s,parts[s]?.()??null,look,acts));
}
/** The complete card, laid out as Hestia Énergie's: the day's clock, what there is to do beside it, the day's figures,
 *  then the parts, side by side on a wide screen (clock.ts). */
export function homeCard(rooms:Room[],home:Home,title:string,look:Look,acts:Acts,now=new Date()):TemplateResult {
  // In the clock's middle, the home's own temperature, the outside's beside the title, whatever the tiles show there.
  const a=home.advice,which=look.hero_temperature,heated=which==='heated',mean=which==='none'?null:indoor(rooms,heated?'heated':'home'),out=outdoor(rooms);
  const h={value:mean,of:mean===null?'':heated?t('pièces chauffées'):t('toute la maison'),aside:out===null?'':t('{v} °C dehors',{v:number(out)})};
  const said:Said|null=!a||(!look.show_calm&&a.subject==='nothing'&&a.gesture==='none')?null
    :{advice:a,where:a.place??null,wanted:acts.wanted&&a.room?()=>acts.wanted!(a):undefined,noted:noted(a,acts)};
  return html`<ha-card class="carte entete horloge">${clockTop(rooms,now,{title,...h},said,tone(a),acts.hour??null,acts.pick,a?.about?.key,acts.hovered??null,acts.peek)}
    ${a?nothing:html`<p class="nw-say">${t('Aucune pièce ne répond.')}</p>`}<div class="parties">${homeParts(rooms,home,look,acts)}</div></ha-card>`;
}
export const homeTile=(rooms:Room[],home:Home,title:string,look:Look,acts:Acts,open:boolean|null)=>top(rooms,home,title,look,acts,open===true,html`${open===null?nothing:grip}${open?homeParts(rooms,home,look,acts):nothing}`);
export function homeList(rooms:Room[],title:string,look:Look,acts:Acts):TemplateResult {
  const b=roomsBlock(rooms,look,acts,title);
  return card('neutral',look.show_title?section(b.name,b.aside??'',b.body,false):b.body);
}
export const homeWeek=(rooms:Room[],home:Home,title:string,look:Look)=>alone(homeWeekBlock(rooms,home,look),title,look,t('Pas encore de mesures.'));
export function homeMini(rooms:Room[],home:Home,title:string,look:Look):TemplateResult {
  const a=home.advice,out=outdoor(rooms),worst=alive(rooms).reduce<number|null>((m,v)=>v.level.level==null?m:Math.max(m??0,v.level.level),null);
  const degrees=(x:number|null)=>x===null?nothing:val(number(x)+' °C');
  const said=!a?t('Aucune pièce ne répond.'):acting(a)?[a.place,say(a.title)].filter(Boolean).join(' · '):say(a.line);
  return single(tone(a),worst,title,said,pick(look.mini_values,{outdoor:()=>degrees(out),home:()=>degrees(indoor(rooms,'home')),heated:()=>degrees(indoor(rooms,'heated')),week:()=>graded(home.week?.letter,t('semaine'))}),look);
}
export const homeAlert=(home:Home)=>acting(home.advice)?warning(home.advice!,home.advice!.place??''):null;
