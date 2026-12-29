// The small pieces every card is made of: the level's four bars, the advice band, a measure on its scale, a day's strip.
import {html,nothing,svg,type TemplateResult} from 'lit';
import {icon} from './ui/icons';
import {fr,t} from './i18n';
import {number,say} from './view';
import type {Advice,Level,Part,PartKey,View} from './types';

export type Piece=TemplateResult|typeof nothing;
/** The entity behind a measure, for its history: what the card's `data-see` elements open on a tap (card.ts). */
const SOURCES:Record<string,string>={temperature:'indoor_temperature',humidity:'indoor_humidity',outdoor:'outdoor_temperature'};
export const entity=(x:string|null|undefined):string|undefined=>x&&/^[a-z_]+\.[a-z0-9_]+$/.test(x)?x:undefined;
export const source=(v:View,key:string)=>entity(v.observations?.[SOURCES[key]??key]?.source);
/** The limits of each level (engine/level.py); card/tests/card.test.mjs checks that both say the same. */
export const COLD={awake:[20,18,16],asleep:[17,15,13]},HOT={awake:[26,28,30],asleep:[24,26,28]},CO2=[1000,1500,2000],PM25=[15,35,75],VOC=1.5;
/** The humidity's own words: the level only counts it past 70 % or under 30 %, and once it lasts (engine/level.py). */
export const HUMIDITY=[40,60,70];
const HUMID=[fr('Sec'),fr('Agréable'),fr('Humide'),fr('Très humide')];
export const WORDS=[fr('Confortable'),fr('Acceptable'),fr('Inconfortable'),fr('Très inconfortable')];
const LETTER_TONE:Record<string,number>={A:0,B:0,C:1,D:2,E:3};

/** Four bars, filled up to the level; empty without one. Always beside its word, so silent for a screen reader. */
export const bars=(level:number|null)=>html`<span class="niv" data-tone=${level??''} aria-hidden="true">${[0,1,2,3].map(i=>html`<i class=${level!=null&&i<=level?'o':''}></i>`)}</span>`;
export const chip=(level:number|null,see?:string):Piece=>level==null?nothing:html`<span class="nw-chip niveau" data-tone=${level} data-see=${see??nothing} role=${see?'button':nothing} tabindex=${see?0:nothing}>${bars(level)}${t(WORDS[level])}</span>`;
/** The room's level, and « Personne » beside it when nobody is there: the level itself never changes for it. */
export const state=(l:Level,see?:string):Piece=>l.level==null?nothing:html`<div class="etat">${chip(l.level,see)}${l.nobody?html`<span class="nw-chip repere">${t('Personne')}</span>`:nothing}</div>`;
export const letter=(l:string,small=false)=>html`<span class="lettre ${small?'p':''}" data-tone=${LETTER_TONE[l]??3}>${l}</span>`;

const PICTURES:Record<string,string>={rain:'rain',gust:'air',forgotten:'cold',air:'open',smoke:'pm',nothing:'check'};
export function picture(a:Advice):string {
  if(a.gesture==='hood')return 'hood';if(a.gesture==='purify')return 'fan';if(a.gesture==='check_sensors')return 'mute';if(a.gesture==='none'&&a.subject!=='nothing')return 'clock';
  return a.subject==='airing'?(a.gesture==='close'?'window':'open'):PICTURES[a.subject]??'check';
}
/** What stands at the top of a card. `reading`: its temperature and what that is; `level`: the room's; `aside`: the small
 *  words at the bottom right. Its entities open their history (`see`), except on a folded tile, where a tap unfolds. */
export interface Top {title:string;reading?:{value:number;of?:string;see?:string}|null;level?:Piece;aside?:string}
/** The advice of the moment. `where`: the room it is about, on the home's card; `see`: the entity behind its measure. */
export interface Said {advice:Advice;where:string|null;see?:string;unit?:string;wanted?:()=>void;noted?:boolean}
/** The coloured top of a card: its name, the advice with its ring, the level. */
export function crest(top:Top,said:Said|null,mood:string):TemplateResult {
  const {reading:r,level=nothing,aside=''}=top;
  return html`<div class="nw-band crest" data-c=${mood}><div class="nom"><h2>${top.title}</h2>${r?html`<p class="deg" data-see=${r.see??nothing} role=${r.see?'button':nothing} tabindex=${r.see?0:nothing}><b>${number(r.value)} °C</b>${r.of?html` <small>${r.of}</small>`:nothing}</p>`:nothing}</div>
    ${said?advised(said):nothing}${level!==nothing||aside?html`<div class="bas">${level}<span>${aside}</span></div>`:nothing}</div>`;
}
/** A figure stays with its unit at the end of a line. */
const tied=(x:string)=>x.replace(/(\d) (?=°C|ppm|µg|%|km)/g,'$1\u00a0');
function advised(said:Said):TemplateResult {
  return html`<div class="nw-band-row" role="status"><div class="nw-band-text">${adviceText(said)}</div>${dial(said.advice,said.see,said.unit)}</div>`;
}
/** The advice's words and its answer, without its ring: the complete home card has its clock instead. */
export function adviceText({advice:a,where,wanted,noted}:Said):TemplateResult {
  return html`<p class="nw-band-kicker">${where??say(a.kicker)}</p><p class="nw-band-title">${say(a.title)}</p><p class="nw-band-line">${tied(say(a.line))}</p>
    ${a.note?html`<p class="nw-band-note">${tied(say(a.note))}</p>`:nothing}
    ${noted?html`<p class="nw-band-note">${t('C’est noté, plus rien là-dessus aujourd’hui.')}</p>`:a.wanted&&wanted?html`<div class="rangee"><button type="button" @click=${wanted}>${t('C’est voulu')}</button></div>`:nothing}`;
}
export const section=(title:string,aside:string,body:unknown,panel=true)=>html`<section class="sec"><div class="t"><h3>${title}</h3><span>${aside}</span></div>${panel?html`<div class="nw-panel">${body}</div>`:body}</section>`;

/** A measure on its scale: the limits, the level of each stretch between two of them, the value in its bubble.
 *  `words`: what each stretch is called, written in it; the stretch of the pin has its word on the right.
 *  `marks`: what is written under it, the limits themselves by default. */
function scale(name:string,word:string,limits:number[],tones:(number|string)[],value:number,bubble:string,unit:string,words:string[]=[],
    see?:string,marks=limits.slice(1,-1).map((v,i,all):[number,string]=>[v,number(v)+(i===all.length-1?' '+unit:'')])):TemplateResult {
  const low=limits[0],high=limits[limits.length-1],at=(v:number)=>100*(v-low)/(high-low),x=Math.max(2,Math.min(98,at(value)));
  let stretch=tones.length-1;while(stretch>0&&value<limits[stretch])stretch--;
  return html`<div class="mesure" data-see=${see??nothing} role=${see?'button':nothing} tabindex=${see?0:nothing}><div class="q"><b>${name}</b><span>${word}</span></div>
    <div class="nw-scale" role="img" aria-label="${name} : ${bubble}, ${word}" data-tone=${tones[stretch]}>
      <div class="nw-scale-lane">${tones.map((tone,i)=>html`<i class="nw-scale-part" data-tone=${tone} style="flex:${limits[i+1]-limits[i]}">${words[i]&&i!==stretch?html`<span>${words[i]}</span>`:nothing}</i>`)}</div>
      <span class="nw-scale-pin ${x<14?'edge-l':x>86?'edge-r':''}" style="left:${x}%">${bubble}</span><span class="nw-scale-stem" style="left:${x}%"></span><span class="nw-dot" style="left:${x}%"></span>
      ${marks.map(([v,said])=>html`<span class="nw-scale-lb" style="left:${at(v)}%">${said}</span>`)}
    </div></div>`;
}
/** The level its value would have on its own, from 0; a held or a lasting level (engine/level.py) can still be another. */
function reached(key:PartKey,p:Part):number {
  const limits=key==='co2'?CO2:key==='pm25'?PM25:key==='voc'?[VOC*(p.usual||1)]:[];
  return limits.filter(x=>p.value>=x).length;
}
/** How a measure is, in a word; past a limit for less than twenty minutes, it does not count yet and that is said. */
const word=(key:PartKey,p:Part)=>{const now=reached(key,p);return now>p.level?t('{word} si ça dure',{word:t(WORDS[now]).toLowerCase()}):t(WORDS[p.level]).toLowerCase();};
const humid=(v:number)=>HUMID[HUMIDITY.filter(x=>v>=x).length];
/** A sensor's own figure of VOC: an index has no unit, a small one (mg/m³) keeps its decimals. */
const vocs=(v:number)=>number(v,v<10?2:0);
const vocUnit=(v:View)=>v.observations?.voc?.unit??'';
/** A measure in words: its name, how it is, its value. `unit`: the VOC sensor's own. */
function told(key:PartKey,p:Part,unit:string):{name:string;said:string;value:string} {
  const said=word(key,p);
  switch(key){
    case 'temperature':return {name:t('Température'),said,value:number(p.value)+' °C'};
    case 'humidity':return {name:t('Humidité'),said:[t(humid(p.value)).toLowerCase(),p.level?said:''].filter(Boolean).join(', '),value:number(p.value,0)+' %'};
    case 'co2':return {name:'CO₂',said,value:number(Math.round(p.value/10)*10)+' ppm'};
    case 'pm25':return {name:t('Particules'),said,value:number(p.value,0)+' µg/m³'};
    case 'voc':return {name:t('Odeurs (COV)'),said:[p.value>=VOC*(p.usual||1)?t('plus que d’habitude'):t('comme d’habitude'),p.level?said:''].filter(Boolean).join(', '),value:vocs(p.value)+(/^([µμm]g\/m³|pp[bm])$/.test(unit)?' '+unit:'')};
  }
}
/** One of a room's measures, on its own scale. */
export function measure(key:PartKey,v:View):Piece {
  const p=v.level.parts[key];if(!p)return nothing;
  const see=source(v,key),{name,said,value}=told(key,p,vocUnit(v)),on=(limits:number[],tones:(number|string)[],unit:string,at=p.value,words:string[]=[])=>scale(name,said,limits,tones,at,value,unit,words,see);
  switch(key){
    case 'temperature':{const when=v.asleep?'asleep':'awake',cold=[...COLD[when]].reverse(),hot=HOT[when];return on([cold[0]-2,...cold,...hot,hot[2]+2],[3,2,1,0,1,2,3],'°C');}
    case 'humidity':return on([15,...HUMIDITY,95],['h0','h1','h2','h3'],'%',p.value,HUMID.map(w=>t(w)));
    case 'co2':return on([400,...CO2,2600],[0,1,2,3],'ppm');
    case 'pm25':return on([0,...PM25,100],[0,1,2,3],'µg/m³');
    // Each sensor has its own figures: the room's usual one and the limit are both written.
    case 'voc':{const usual=p.usual||1;return scale(name,said,[0,VOC*usual,2*usual],[0,1],p.value,value,'',[],see,[[usual,t('{n} d’habitude',{n:vocs(usual)})],[VOC*usual,vocs(VOC*usual)]]);}
  }
}
/** The air's measures, the ones the rings can show. */
export const AIR=['co2','pm25','voc'] as const;
type AirKey=typeof AIR[number];
export const isAir=(key:string):key is AirKey=>(AIR as readonly string[]).includes(key);
/** Where a value falls between limits, that go up or down: 0 at the first, 1 at the second, and just under the last. */
function along(limits:number[],value:number):number {
  const way=limits[1]>limits[0]?1:-1,last=limits.length-1,at=limits.findIndex((x,i)=>i>0&&way*value<way*x);
  return at<0?last-.02:Math.max(0,at-1+(value-limits[at-1])/(limits[at]-limits[at-1]));
}
/** Where a value falls on its ring, from 0 to 4: a quarter for each level, so the same place means the same thing on every
 *  ring. VOC never count for more than « acceptable »: their ring stops there. */
export function placed(key:PartKey,p:Part,asleep=false):number {
  const usual=p.usual||1,when=asleep?'asleep':'awake',cold=COLD[when],hot=HOT[when],middle=(cold[0]+hot[0])/2;
  switch(key){
    case 'co2':return along([400,...CO2,2600],p.value);
    case 'pm25':return along([0,...PM25,100],p.value);
    case 'voc':return along([0,VOC*usual,2*VOC*usual],p.value);
    // What can be too low as well as too high starts from its middle.
    case 'temperature':return along(p.value<middle?[middle,...cold,cold[2]-2]:[middle,...hot,hot[2]+2],p.value);
    case 'humidity':return along(p.value<50?[50,30,0]:[50,70,100],p.value);
  }
}
const RING={size:232,width:15,gap:5,quarter:67.5};
const spot=(r:number,a:number,c=RING.size/2)=>[c+r*Math.sin(a*Math.PI/180),c-r*Math.cos(a*Math.PI/180)].map(x=>+x.toFixed(2));
const arc=(r:number,a:number,b:number,c?:number)=>`M${spot(r,a,c)}A${r} ${r} 0 ${b-a>180?1:0} 1 ${spot(r,b,c)}`;
const around=(ring:unknown,inside:string)=>html`<span class="nw-band-pic cadran" aria-hidden="true"><svg viewBox="0 0 120 120">${ring}</svg><span>${icon(inside)}</span></span>`;
/** A full ring, and what is going on in it. */
export const whole=(inside:string)=>around(svg`<circle class="tour" cx="60" cy="60" r="50"></circle>`,inside);
/** The advice's ring. Its measure over the four levels, three quarters of a turn; a full one with a tick when all is well,
 *  or the picture of what is going on when no measure tells it. */
function dial(a:Advice,see?:string,unit=''):TemplateResult {
  const c=60,r=50,p=a.about,from=-135,quarter=67.5;
  const quarters=(toned:boolean)=>[0,1,2,3].map(n=>svg`<path class="part" data-tone=${toned?n:nothing} d=${arc(r,from+n*quarter+(n?4:0),from+(n+1)*quarter-(n<3?4:0),c)}></path>`);
  if(!p)return a.gesture==='check_sensors'?around(quarters(false),picture(a)):whole(picture(a));
  // Its colour is the level's, or the one it reaches if it lasts; its end always falls in that quarter.
  const tone=Math.max(p.level,reached(p.key,p)),end=from+Math.min(tone+.96,Math.max(tone+.08,placed(p.key,p,p.asleep)))*quarter,[x,y]=spot(r,end,c);
  const {name,said,value}=told(p.key,p,unit),[figure,...rest]=value.split(' ');
  return html`<span class="nw-band-pic cadran" role=${see?'button':'img'} tabindex=${see?0:nothing} data-see=${see??nothing} aria-label="${name} : ${value}, ${said}"><svg viewBox="0 0 120 120" aria-hidden="true">${quarters(true)}<path class="fait" data-tone=${tone} d=${arc(r,from,end,c)}></path><circle class="bout" cx=${x} cy=${y} r="3.6"></circle></svg>
    <span aria-hidden="true"><b>${figure}</b>${rest.length?html`<small>${rest.join(' ')}</small>`:nothing}</span></span>`;
}
/** The air in rings: each measure is written where its ring starts, the least good level is in the middle.
 *  `turn`: shows the scales with their limits instead. */
export function rings(keys:AirKey[],v:View,name:string,turn?:()=>void):Piece {
  const list=keys.flatMap(key=>{const p=v.level.parts[key];return p?[{key,p,...told(key,p,vocUnit(v)),tone:Math.max(p.level,reached(key,p))}]:[];});
  if(!list.length)return nothing;
  const level=Math.max(...list.map(x=>x.p.level)),soon=Math.max(...list.map(x=>x.tone)),{size,width,gap,quarter}=RING;
  const label=list.map(x=>`${x.name} : ${x.value}, ${x.said}${x.p.trend?`, ${x.p.trend==='up'?t('monte'):t('baisse')}`:''}`).join(' ; ');
  return html`<div class="mesure">${airHead(name,turn,t('voir les seuils'))}<div class="anneaux" role="group" aria-label=${label}>
    <svg viewBox="0 0 ${size} ${size}" aria-hidden="true">${list.map(({key,p,tone},i)=>{
      const r=size/2-width/2-3-i*(width+gap),end=Math.max(9,placed(key,p)*quarter),[x,y]=spot(r,end);
      return svg`<g stroke-width=${width} data-see=${source(v,key)??nothing}>${[0,1,2,3].slice(0,key==='voc'?2:4).map(n=>svg`<path class="fond" data-tone=${n} d=${arc(r,n*quarter+(n?1.6:0),(n+1)*quarter-1.6)}></path>`)}<path class="plein" data-tone=${tone} d=${arc(r,0,end)}></path><circle cx=${x} cy=${y} r=${width/2-2.2}></circle></g>`;})}</svg>
    ${list.map(({key,name,value,p},i)=>{const [figure,...unit]=value.split(' '),see=source(v,key);return html`<p data-see=${see??nothing} role=${see?'button':nothing} tabindex=${see?0:nothing} style="top:${3+i*(width+gap)}px">${key==='voc'?t('COV'):name} <b>${figure}</b>${unit.length?html`<small>${unit.join(' ')}</small>`:nothing}${p.trend?html`<i>${p.trend==='up'?'↑':'↓'}</i>`:nothing}</p>`;})}
    <div class="centre">${bars(soon)}<b>${t(WORDS[soon])}</b>${soon>level?html`<small>${t('si ça dure')}</small>`:nothing}</div></div></div>`;
}
/** The line above the air: its name, and what turns the rings into scales or back. */
export const airHead=(name:string,turn:(()=>void)|undefined,said:string):Piece=>name||turn?html`<div class="q"><b>${name}</b>${turn?html`<button type="button" class="tourne" @click=${turn}>${said}</button>`:nothing}</div>`:nothing;
/** The same in one line. A room without a level has its figures, and no judgement. */
export function figure(key:PartKey,v:View):Piece {
  const p=v.level.parts[key];if(!p)return nothing;
  const {name,said,value}=told(key,p,vocUnit(v));
  return v.heated?line(bars(p.level),name,said,value,'',source(v,key)):line(icon(({temperature:'temp',humidity:'drop',co2:'air',pm25:'pm',voc:'air'} as const)[key]),name,'',value,'',source(v,key));
}

/** The hours under a strip, each at its own place: [where it falls from 0 to 1, what is written]. The first and the last keep inside. */
const DAY:[number,string][]=[0,6,12,18,24].map(h=>[h/24,`${h} h`]);
export const hours=(marks=DAY)=>html`<div class="heures" aria-hidden="true">${marks.map(([x,h])=>html`<span style="left:${+(x*100).toFixed(2)}%">${h}</span>`)}</div>`;
/** The marks of a night: when it starts, when it ends ("22:00"), and every three hours between them where there is room to read. */
export function nightMarks(from:string,to:string,written:(x:string)=>string):[number,string][] {
  const minutes=(x:string)=>{const [h,m]=x.split(':').map(Number);return h*60+m;},start=minutes(from),length=(minutes(to)-start+1440)%1440||1440;
  const inside:[number,string][]=[];
  for(let m=Math.ceil(start/180)*180;m<start+length;m+=180){const x=(m-start)/length;if(x>=.16&&x<=.84)inside.push([x,`${m/60%24} h`]);}
  return [[0,written(from)],...inside,[1,written(to)]];
}
/** A strip of ten-minute slots (engine/journal.py): the same levels in a row make one bar. */
export function strip(slots:string,label:string,thin=false,see?:string):TemplateResult {
  const runs:[string,number][]=[];
  for(const c of slots){const last=runs[runs.length-1];if(last&&last[0]===c)last[1]++;else runs.push([c,1]);}
  return html`<div class="ruban ${thin?'fin':''}" role=${see?'button':'img'} tabindex=${see?0:nothing} data-see=${see??nothing} aria-label=${label}>${runs.map(([c,n])=>html`<i data-tone=${/\d/.test(c)?c:''} style="flex:${n}"></i>`)}</div>`;
}
/** The share of each level, and its legend. */
export const shares=(parts:number[])=>html`<div class="parts" aria-hidden="true">${parts.map((p,i)=>p?html`<i data-tone=${i} style="flex:${p}"></i>`:nothing)}</div>
  <div class="leg">${parts.map((p,i)=>html`<span data-tone=${i}><i></i>${t(WORDS[i])}<b>${p} %</b></span>`)}</div>`;
export const line=(mark:Piece,name:string,said:string,value:unknown='',under='',see?:string)=>html`<div class="ligne" data-see=${see??nothing} role=${see?'button':nothing} tabindex=${see?0:nothing}>${mark}<div><b>${name}</b>${said?html`<small>${said}</small>`:nothing}</div><div class="v">${value}${under?html`<small>${under}</small>`:nothing}</div></div>`;
export const lines=(list:Piece[])=>html`<div class="lignes">${list}</div>`;
