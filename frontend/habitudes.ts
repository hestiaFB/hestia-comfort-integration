import {html,nothing,type TemplateResult} from 'lit';
import {live} from 'lit/directives/live.js';
import {listSection,listRow,segmented,t} from './socle/ui';
import type {Foyer} from './foyer';
import {normHm} from './heures';

/** What the sensors do not say of the household: the weekdays the home is empty, and the weekend's waking up. Every answer is a household setting with its default (foyer.py). */
export interface HabitsContext {
 foyer:Foyer;busy:boolean;
 /** What says the absences (the alarm, the people of Home Assistant), or null: the weekday question is asked only without it. */
 absences:string|null;
 change:(next:Foyer)=>void;
 /** « Ma maison » (socle 1.26): what the hub's sheet says of the house, read before Confort's own (home_sheet.py). */
 sheet?:Sheet;
 /** Opens « Ma maison », where these answers are given. */
 openSheet?:()=>void;
}

/** The house as the sheet « Ma maison » gives it to Confort (home_sheet.from_sheet). */
export type Sheet=Partial<{occupation:'vide_journee'|'teletravail'|'toujours'}>&Record<string,unknown>;
/** The hours a home « vide en journée » is empty, until the person says its own (home_sheet.EMPTY_HOURS). */
const EMPTY_HOURS={de:'08:30',a:'17:30'};

/** An hour typed in a plain text box, « 22:00 ». A native time input closes the Home Assistant app for Mac (an iPad app
    there: WebKit opens the iPhone's picker wheel, which macOS refuses; Hestia Énergie issue 52). Unreadable or empty: the
    old hour comes back. */
export const hourBox=(label:string,value:string,busy:boolean,set:(v:string)=>void)=>html`<input type="text" class="nk-hm" inputmode="numeric"
 autocomplete="off" maxlength="5" placeholder="22:00" aria-label=${label} .value=${live(value)} ?disabled=${busy}
 @input=${(e:Event)=>(e.target as HTMLInputElement).setCustomValidity('')}
 @change=${(e:Event)=>{const el=e.target as HTMLInputElement,v=normHm(el.value);
  if(!v){el.value=value;if(v===null){el.setCustomValidity(t('Une heure comme 22:00'));el.reportValidity();}return;}
  el.value=v;if(v!==value)set(v);}}>`;

/** The weekdays: an alert is of no use to an empty home. Asked in « Ma maison », and only the hours are set here; not even
 *  that when the alarm or the people already say it. */
export function weekdaysRows(o:HabitsContext):TemplateResult[]{
 const f=o.foyer,label=t('En semaine, dans la journée'),said=o.sheet?.occupation??(f.journee_vide?'vide_journee':undefined),d=f.journee_vide??EMPTY_HOURS;
 const set=(v:{de:string;a:string})=>o.change({...f,journee_vide:v});
 if(o.absences)return [listRow({label,sub:t('Hestia-FB sait quand la maison est vide : rien à répondre.'),value:html`<span class="hb-sheet">${t('Lu sur {name}',{name:o.absences})}</span>`})];
 return [listRow({label,sub:t('Pour ne prévenir personne quand la maison est vide.'),value:html`<span class="hb-sheet">${occupationText(o)}${o.openSheet?html` · <button type="button" class="nk-reset-s" @click=${o.openSheet}>${t('Ma maison')}</button>`:nothing}</span>`}),
  ...(said==='vide_journee'?[listRow({label:t('Heures où la maison est vide'),sub:t('Pour ne prévenir personne à ces heures-là, en semaine.'),value:html`<span class="nk-row-more"><span class="nk-unit">${t('De')}</span>${hourBox(t('De'),d.de,o.busy,v=>set({...d,de:v}))}<span class="nk-unit">${t('à')}</span>${hourBox(t('À'),d.a,o.busy,v=>set({...d,a:v}))}</span>`})]:[])];
}
/** Réglages › « Absence »: what already says it, or the hours of a home « vide en journée » in « Ma maison » (shown in its own box). */
export function absenceRows(o:HabitsContext):TemplateResult[]{const rows=weekdaysRows(o);return o.absences?rows:rows.slice(1);}
/** What the home is on weekdays, as « Ma maison » says it, for the box « Lu dans « Ma maison » ». */
export function occupationText(o:HabitsContext):string{const words={vide_journee:t('Vide en journée'),teletravail:t('Occupée certains jours'),toujours:t('Presque toujours occupée')},said=o.sheet?.occupation??(o.foyer.journee_vide?'vide_journee':undefined);
 return said?words[said]:t('Pas encore dit');}
/** The week-end's waking up, in « Sommeil ». */
export function weekendRow(o:HabitsContext):TemplateResult{
 const f=o.foyer,s={debut:f.sommeil?.debut??'22:00',fin:f.sommeil?.fin??'07:00'},late=f.sommeil?.fin_weekend,label=t('Le week-end, le lever');
 const set=(v?:string)=>o.change({...f,sommeil:v?{...s,fin_weekend:v}:s});
 return listRow({label,value:html`${segmented(label,[['pareil',t('Comme en semaine')],['tard',t('Plus tard')]],late?'tard':'pareil',v=>set(v==='tard'?late??'09:00':undefined),o.busy)}${late?html`<span class="nk-row-more"><span class="nk-unit">${t('Vers')}</span>${hourBox(t('Lever du week-end'),late,o.busy,v=>set(v))}</span>`:nothing}`});
}

export const habitsStyles=`
.nk-row-val input.nk-hm.nk-hm.nk-hm{width:96px;text-align:center;font-variant-numeric:tabular-nums}
.hb-quiz{max-width:520px;margin:8px auto 0}
.hb-step{margin:0;font-size:var(--nw-fs-label,11px);font-weight:600;letter-spacing:.08em;text-transform:uppercase;color:var(--secondary-text-color)}
.hb-progress{height:4px;border-radius:99px;background:var(--divider-color);overflow:hidden;margin:10px 0 24px}
.hb-progress i{display:block;height:100%;background:var(--primary-color);transition:width .3s cubic-bezier(.2,.8,.2,1)}
.hb-title{font-size:var(--nw-fs-case,21px);font-weight:650;letter-spacing:-.02em;line-height:1.3;margin:0 0 6px}
.hb-rooms{margin:-6px 0 14px;font-size:var(--nw-fs-small,12px);color:var(--secondary-text-color)}
.hb-choices{display:flex;flex-direction:column;gap:10px;margin-top:16px}
.hb-choice{display:flex;align-items:center;justify-content:space-between;min-height:56px;padding:12px 18px;border:1px solid var(--divider-color);border-radius:16px;background:var(--card-background-color);color:inherit;cursor:pointer;text-align:left;font:inherit;font-weight:500}
.hb-choice[aria-pressed="true"]{border-color:var(--primary-color);font-weight:650}
.hb-choice[aria-pressed="true"]::after{content:"✓";color:var(--primary-color);font-weight:700}
.hb-more{margin-top:14px;padding:12px 16px;border:1px solid var(--divider-color);border-radius:16px;display:flex;flex-wrap:wrap;align-items:center;gap:10px}
.hb-foot{display:flex;align-items:center;gap:14px;margin-top:24px}.hb-sp{flex:1}
.hb-scale{display:inline-flex;flex-direction:column;gap:2px;min-width:180px}.hb-scale input{width:100%}
.hb-ends{display:flex;justify-content:space-between;font-size:var(--nw-fs-small,12px);color:var(--secondary-text-color)}
.hb-ranges{display:flex;flex-wrap:wrap;justify-content:flex-end;gap:10px}
.hb-range{display:inline-flex;flex-direction:column;gap:4px;font-size:var(--nw-fs-small,12px);color:var(--secondary-text-color)}
.hb-done{text-align:center;padding:24px 0}.hb-done h2{margin:6px 0}
.hb-mark{display:inline-grid;place-items:center;width:56px;height:56px;border-radius:50%;border:1.5px solid var(--primary-color);color:var(--primary-color);font-size:var(--nw-fs-case,21px)}
.nk-row-more{display:flex;flex-wrap:wrap;align-items:center;gap:6px;margin-top:6px;justify-content:flex-end}
`;
