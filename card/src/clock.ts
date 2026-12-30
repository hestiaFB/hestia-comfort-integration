// The home's complete card, laid out as Hestia Énergie's (1.3.2): the day's clock on the left, what there is to do right
// beside it, the day's figures, then the parts that fold. Nothing is decided here either: the levels, the strips and the
// advice come from the engine (engine/journal.py, engine/house.py); this file only lays them out.
import {html,nothing,svg,type TemplateResult} from 'lit';
import {t} from './i18n';
import {number} from './view';
import {absent,type Room} from './home-feed';
import {adviceText,source,WORDS,type Piece,type Said} from './parts';
import type {PartKey,View} from './types';

/** What the clock knows of an hour: the home's mean level (`mean`, and `level` rounded, its colour), how many rooms were
 *  uncomfortable (`bad`, out of `of`), and the least comfortable one with how many others were as bad. */
export interface Hour {level:number;mean:number;room:string;others:number;bad:number;of:number}
const SLOTS=6,HALF=3;
/** One hour a bar: the mean level of the rooms over its six slots of ten minutes (engine/journal.py `SLOT`). Frank's
 *  choice (29 December): the whole home at a glance; a room that goes wrong is still named, and the advice still says it. */
export function hourly(rooms:View[],strip:(v:View)=>string|undefined):(Hour|null)[] {
  return Array.from({length:24},(_,h)=>{
    // Each room's level that hour: the highest one it kept half an hour at least, so that ten minutes do not colour the
    // whole hour. The room named is the least comfortable, the one that stayed there the longest.
    const levels=rooms.map(v=>{const s=strip(v)??'',got:number[]=[];
      for(let i=h*SLOTS;i<(h+1)*SLOTS;i++){const c=s[i];if(c&&c>='0'&&c<='3')got.push(+c);}
      got.sort((a,b)=>b-a);const l=got.length?got[Math.min(HALF,got.length)-1]:-1;
      return {v,l,long:got.filter(x=>x>=l).length};});
    const found=levels.filter(x=>x.l>=0);if(!found.length)return null;
    const top=Math.max(...found.map(x=>x.l)),at=found.filter(x=>x.l===top).sort((a,b)=>b.long-a.long);
    const mean=found.reduce((n,x)=>n+x.l,0)/found.length;
    return {level:Math.min(3,Math.round(mean)),mean,room:at[0].v.title,others:at.length-1,bad:found.filter(x=>x.l>=2).length,of:found.length};
  });
}
/** Yesterday's strip: the week's days end with today (engine/journal.py `week`). */
const yesterday=(v:View)=>{const d=v.week?.days;return d&&d.length>1?d[d.length-2].strip:undefined;};

/** The hours already lived today, from today's strip; the ones to come, from yesterday's, in grey. */
export function dayHours(rooms:View[],now:Date):{hour:Hour|null;past:boolean}[] {
  const today=hourly(rooms,v=>v.today.strip),before=hourly(rooms,yesterday),at=now.getHours();
  return today.map((h,i)=>i<at||(i===at&&h)?{hour:h,past:true}:{hour:before[i],past:false});
}

const C=150,R0=70;
const P=(a:number,r:number)=>[C+r*Math.sin(a),C-r*Math.cos(a)].map(x=>x.toFixed(1)).join(' ');
const angle=(h:number)=>h/24*2*Math.PI;
/** The clock: a bar an hour, its colour and its length the home's mean level. A tap on an hour shows it
 *  in the middle; `centre`: what the middle shows otherwise. */
export function clockDial(hours:{hour:Hour|null;past:boolean}[],now:Date,picked:number|null,pick:((h:number|null)=>void)|undefined,
    centre:{value:string;unit:string;of:string}|null,hovered:number|null=null,peek?:(h:number|null)=>void):TemplateResult {
  // The hour under the mouse first, then the one tapped; leaving the clock goes back to the tapped one.
  const at=now.getHours()+now.getMinutes()/60,a=angle(at),ok=(h:number|null)=>h!==null&&hours[h]?.hour?h:null,on=ok(hovered)??ok(picked);
  const choose=(h:number)=>pick?.(picked===h?null:h);
  const key=(h:number)=>(e:KeyboardEvent)=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();choose(h);}};
  const bars=hours.map(({hour,past},h)=>{
    const m=angle(h+.5),len=hour?14+hour.mean*12:6,tone=past&&hour?String(hour.level):'';
    return svg`<g class="h ${on===h?'on':''} ${past?'':'next'}" data-tone=${tone}>
      <path d="M${P(m,R0+6)}L${P(m,R0+6+len)}"/>
      ${hour?svg`<path class="hit" data-hour=${h} role="button" tabindex="0" aria-label=${heard(h,hour,past)} @click=${()=>choose(h)} @keydown=${key(h)}
        @pointerenter=${(e:PointerEvent)=>{if(e.pointerType==='mouse')peek?.(h);}} @pointerleave=${(e:PointerEvent)=>{if(e.pointerType==='mouse')peek?.(null);}} d="M${P(m,R0)}L${P(m,R0+64)}"/>`:nothing}</g>`;
  });
  const shown=on!==null?hours[on]:null;
  // The home as a whole, then how many rooms were uncomfortable and the least comfortable one: nothing is hidden.
  const middle=shown?.hour?svg`<text class="cl" x="150" y="120">${shown.past?t('aujourd’hui, {h} h',{h:on!}):t('hier, {h} h',{h:on!})}</text>
      <text class="cw" x="150" y="145" data-tone=${shown.past?shown.hour.level:''}>${t(WORDS[shown.hour.level])}</text>
      <text class="cl" x="150" y="166">${share(shown.hour)}</text>
      ${shown.hour.bad?svg`<text class="cl cs" x="150" y="184">${named(shown.hour)}</text>`:nothing}`
    :centre?svg`<text class="cv" x="150" y="156">${centre.value}<tspan class="cu" dx="2">${centre.unit}</tspan></text><text class="cl" x="150" y="178">${centre.of}</text>`:nothing;
  return html`<svg class="dial" viewBox="0 0 300 300" role="group" aria-label=${t('Le confort du logement, heure par heure')}>
    <circle class="ring" cx="150" cy="150" r=${R0}></circle>
    ${[0,6,12,18].map(h=>{const [x,y]=P(angle(h),R0+80).split(' ').map(Number);return svg`<text class="lb" x=${x} y=${y+4}>${h} h</text>`;})}
    <g class="bars">${bars}</g>
    <line class="hand" x1=${P(a,R0-4).split(' ')[0]} y1=${P(a,R0-4).split(' ')[1]} x2=${P(a,R0+62).split(' ')[0]} y2=${P(a,R0+62).split(' ')[1]}></line>
    <circle class="tip" cx=${P(a,R0+62).split(' ')[0]} cy=${P(a,R0+62).split(' ')[1]} r="4"></circle>
    <g class="centre" aria-live="polite">${middle}</g></svg>`;
}
const heard=(h:number,x:Hour,past:boolean)=>`${past?t('aujourd’hui, {h} h',{h}):t('hier, {h} h',{h})} : ${t(WORDS[x.level]).toLowerCase()}, ${share(x)}${x.bad?', '+named(x):''}`;
/** How many rooms were not comfortable that hour. */
const share=(x:Hour)=>!x.bad?t('aucune inconfortable'):x.bad>1?t('{n} inconfortables sur {m}',{n:x.bad,m:x.of}):t('1 inconfortable sur {m}',{m:x.of});
/** The room named, and how many others were as bad that hour. */
const named=(x:Hour)=>x.others>1?t('{room} et {n} autres',{room:x.room,n:x.others}):x.others?t('{room} et 1 autre',{room:x.room}):x.room;

/** A bar cut in the share of each level. */
const shareBar=(counts:number[])=>html`<div class="barre" aria-hidden="true">${counts.map((n,i)=>n?html`<i data-tone=${i} style="flex:${n}"></i>`:nothing)}</div>`;

/** How many rooms are not comfortable, out of all the rooms with a level, and the share of each level. */
export function gauge(rooms:View[]):Piece {
  const rated=rooms.filter(v=>v.level.level!=null);if(!rated.length)return nothing;
  const counts=[0,1,2,3].map(l=>rated.filter(v=>v.level.level===l).length),m=rated.length;
  const bad=counts[2]+counts[3],fair=counts[1];
  const said=bad?counts[3]===bad?(bad>1?t('{n} pièces très inconfortables',{n:bad}):t('1 pièce très inconfortable'))
      :bad>1?t('{n} pièces inconfortables',{n:bad}):t('1 pièce inconfortable')
    :fair?fair>1?t('{n} pièces acceptables',{n:fair}):t('1 pièce acceptable'):'';
  return html`<div class="jauge">${said?html`<p><b>${said}</b> ${t('sur {m}',{m})}</p>`:html`<p><b>${m>1?t('Les {m} pièces sont confortables',{m}):t('La pièce est confortable')}</b></p>`}${shareBar(counts)}</div>`;
}

/** The day's figures: temperature, humidity, air. The one the advice is about first, then the least comfortable. */
type Tile={key:PartKey;level:number;body:TemplateResult};
const MEASURED:PartKey[]=['temperature','humidity','co2'];
function tile(key:PartKey,rooms:View[]):Tile|null {
  const with_=rooms.filter(v=>v.level.parts[key]);if(!with_.length)return null;
  const values=with_.map(v=>v.level.parts[key]!.value),low=Math.min(...values),high=Math.max(...values);
  const counts=[0,1,2,3].map(l=>with_.filter(v=>v.level.parts[key]!.level===l).length),level=Math.max(...with_.map(v=>v.level.parts[key]!.level));
  // The room that counts the most for this measure: the least comfortable, then the highest value.
  const worst=[...with_].sort((a,b)=>b.level.parts[key]!.level-a.level.parts[key]!.level||b.level.parts[key]!.value-a.level.parts[key]!.value)[0];
  const see=source(worst,key);
  const mean=values.reduce((a,b)=>a+b,0)/values.length;
  let name:string,value:string,unit:string,under:TemplateResult;
  switch(key){
    case 'temperature':name=t('Température');value=number(mean);unit='°C';
      under=values.length>1?html`<b>${number(low)}</b> ${t('à')} <b>${number(high)} °C</b> ${t('selon les pièces')}`:html`${worst.title}`;break;
    case 'humidity':name=t('Humidité');value=number(mean,0);unit='%';
      under=values.length>1?html`<b>${number(low,0)}</b> ${t('à')} <b>${number(high,0)} %</b> ${t('selon les pièces')}`:html`${worst.title}`;break;
    default:name='CO₂';value=number(Math.round(high/10)*10);unit='ppm';
      under=html`${t('le plus haut, {room}',{room:worst.title})}`;
  }
  return {key,level,body:html`<div class="case" data-see=${see??nothing} role=${see?'button':nothing} tabindex=${see?0:nothing}>
    <span data-tone=${level}><i></i>${name}</span><b>${value}<small>${unit}</small></b>${shareBar(counts)}<small>${under}</small></div>`};
}
export function todayTiles(rooms:View[],about:PartKey|undefined):Piece {
  const tiles=MEASURED.map(k=>tile(k,rooms)).filter((x):x is Tile=>!!x);if(!tiles.length)return nothing;
  const first=about==='pm25'||about==='voc'?'co2':about;
  tiles.sort((a,b)=>Number(b.key===first)-Number(a.key===first)||b.level-a.level);
  return html`<div class="ct"><b>${t('Aujourd’hui')}</b><div class="cases">${tiles.map(x=>x.body)}</div>
    <div class="nw-legend cles">${WORDS.map((w,i)=>html`<span data-tone=${i}><i></i>${t(w).toLowerCase()}</span>`)}<span class="hier"><i></i>${t('hier, aux heures à venir')}</span>
    <em>${t('survolez ou touchez une heure pour ses chiffres')}</em></div></div>`;
}

/** The whole top of the complete card. `said`: the advice, unless « Rien à faire » is left out. */
export function clockTop(rooms:Room[],now:Date,top:{title:string;value:number|null;of:string;aside:string},said:Said|null,mood:string,
    picked:number|null,pick:((h:number|null)=>void)|undefined,about:PartKey|undefined,hovered:number|null=null,peek?:(h:number|null)=>void):TemplateResult {
  const alive=rooms.filter((r):r is View=>!absent(r));
  const centre=top.value===null?null:{value:number(top.value),unit:'°C',of:top.of};
  return html`<div class="nw-band crest timed" data-c=${mood}>
    <div class="nom"><h2>${top.title}</h2>${top.value!==null?html`<p class="deg"><b>${number(top.value)} °C</b> <small>${[top.of,top.aside].filter(Boolean).join(' · ')}</small></p>`:top.aside?html`<p class="deg"><small>${top.aside}</small></p>`:nothing}</div>
    <div class="clock">${clockDial(dayHours(alive,now),now,picked,pick,centre,hovered,peek)}
      <div class="nw-band-text">${said?adviceText(said):nothing}${gauge(alive)}</div>
      ${todayTiles(alive,about)}</div></div>`;
}
