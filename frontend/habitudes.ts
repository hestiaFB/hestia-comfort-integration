import {html,nothing,type TemplateResult} from 'lit';
import {live} from 'lit/directives/live.js';
import {listSection,listRow,segmented,noteBox,t} from './socle/ui';
import type {Foyer,Glazing} from './foyer';
import {normHm} from './heures';

/** What the sensors do not say of the household: the weekdays the home is empty, the weekend's waking up, and « Votre maison »,
 *  what each window takes when it does not set its own. Every answer is a household setting with its default (foyer.py). */
export interface HabitsContext {
 foyer:Foyer;busy:boolean;
 /** What says the absences (the alarm, the people of Home Assistant), or null: the weekday question is asked only without it. */
 absences:string|null;
 /** The home's alarm: the panels of Home Assistant, the one chosen (null: found by itself, "": none) and the one found. */
 alarm?:AlarmChoice;
 change:(next:Foyer)=>void;
 /** « Ma maison » (socle 1.26): what the hub's sheet says of the house, read before Confort's own (home_sheet.py). */
 sheet?:Sheet;
 /** Opens « Ma maison », where these answers are given. */
 openSheet?:()=>void;
}

export interface AlarmChoice {panels:[string,string][];chosen:string|null;found:string|null;set:(v:string|null)=>void}

/** The house as the sheet « Ma maison » gives it to Confort (home_sheet.from_sheet). */
export type Sheet=Partial<{vitrage:Glazing;murs:'heavy'|'wood';isolation:'bien'|'moyenne'|'peu';ventilation:'aucune'|'simple_flux'|'double_flux';habitants:number}>;

/** An hour typed in a plain text box, « 22:00 ». A native time input closes the Home Assistant app for Mac (an iPad app
    there: WebKit opens the iPhone's picker wheel, which macOS refuses; Hestia Énergie issue 52). Unreadable or empty: the
    old hour comes back. */
export const hourBox=(label:string,value:string,busy:boolean,set:(v:string)=>void)=>html`<input type="text" class="nk-hm" inputmode="numeric"
 autocomplete="off" maxlength="5" placeholder="22:00" aria-label=${label} .value=${live(value)} ?disabled=${busy}
 @input=${(e:Event)=>(e.target as HTMLInputElement).setCustomValidity('')}
 @change=${(e:Event)=>{const el=e.target as HTMLInputElement,v=normHm(el.value);
  if(!v){el.value=value;if(v===null){el.setCustomValidity(t('Une heure comme 22:00'));el.reportValidity();}return;}
  el.value=v;if(v!==value)set(v);}}>`;

/** Which alarm says that the house is empty (issue 118): Alarmo or the home's only one by itself, else the person's choice. */
export function alarmRow(o:HabitsContext):TemplateResult|typeof nothing{
 const a=o.alarm;if(!a?.panels.length)return nothing;
 const label=t('Alarme de la maison'),value=a.chosen===null?'auto':a.chosen||'none',name=(id:string)=>a.panels.find(([e])=>e===id)?.[1]??id;
 const panels:[string,string][]=a.chosen&&!a.panels.some(([e])=>e===a.chosen)?[...a.panels,[a.chosen,a.chosen]]:a.panels;
 const option=(v:string,text:string)=>html`<option value=${v} ?selected=${v===value}>${text}</option>`;
 return listRow({label,sub:a.chosen===null&&!a.found?t('Plusieurs alarmes : choisissez celle de toute la maison, pas celle d’un groupe.')
   :t('Armée en totale : la maison est vide. Désarmée ou en mode nuit : il y a quelqu’un, sauf si tous les téléphones sont partis.'),
  value:html`<select aria-label=${label} ?disabled=${o.busy} @change=${(e:Event)=>{const v=(e.target as HTMLSelectElement).value;a.set(v==='auto'?null:v==='none'?'':v);}}>
   ${option('auto',a.found?t('Trouvée toute seule : {name}',{name:name(a.found)}):t('À choisir'))}${panels.map(([id,text])=>option(id,text))}${option('none',t('Ne pas utiliser d’alarme'))}</select>`});
}
/** The weekdays: an alert is of no use to an empty home. Not asked when the alarm or the people already say it. */
export function weekdaysRow(o:HabitsContext):TemplateResult{
 const f=o.foyer,label=t('En semaine, dans la journée'),d=f.journee_vide,set=(v:Foyer['journee_vide'])=>{const n={...f};if(v)n.journee_vide=v;else delete n.journee_vide;o.change(n);};
 if(o.absences)return listRow({label,value:noteBox(t('Lu sur {name}.',{name:o.absences}),t('Hestia-FB sait quand la maison est vide : rien à répondre.'))});
 return listRow({label,sub:t('Personne n’est prévenu quand la maison est vide.'),value:html`${segmented(label,[['vide',t('Souvent vide')],['non',t('Souvent occupée')]],d?'vide':'non',v=>set(v==='vide'?{de:'08:30',a:'17:30'}:null),o.busy)}${d?html`<span class="nk-row-more"><span class="nk-unit">${t('De')}</span>${hourBox(t('De'),d.de,o.busy,v=>set({...d,de:v}))}<span class="nk-unit">${t('à')}</span>${hourBox(t('À'),d.a,o.busy,v=>set({...d,a:v}))}</span>`:nothing}`});
}
/** The week-end's waking up, in « Sommeil ». */
export function weekendRow(o:HabitsContext):TemplateResult{
 const f=o.foyer,s={debut:f.sommeil?.debut??'22:00',fin:f.sommeil?.fin??'07:00'},late=f.sommeil?.fin_weekend,label=t('Le week-end, le lever');
 const set=(v?:string)=>o.change({...f,sommeil:v?{...s,fin_weekend:v}:s});
 return listRow({label,value:html`${segmented(label,[['pareil',t('Comme en semaine')],['tard',t('Plus tard')]],late?'tard':'pareil',v=>set(v==='tard'?late??'09:00':undefined),o.busy)}${late?html`<span class="nk-row-more"><span class="nk-unit">${t('Vers')}</span>${hourBox(t('Lever du week-end'),late,o.busy,v=>set(v))}</span>`:nothing}`});
}

export interface HouseUses {glazing:string;shutter:string}
/** What Confort reads from « Ma maison » (Frank, 3 December: « si un réglage est dans le socle, utiliser celui-ci »): shown
 *  here, given there. Nothing set: « À dire dans Ma maison ». */
export function sheetRows(o:Pick<HabitsContext,'sheet'|'openSheet'>,glazingUse?:string):TemplateResult[]{
 const s=o.sheet??{},open=o.openSheet;
 const said=(text:string|undefined)=>html`<span class="hb-sheet">${text??t('Pas encore dit')}${open?html` · <button type="button" class="nk-reset-s" @click=${open}>${t('Ma maison')}</button>`:nothing}</span>`;
 const glazing={simple:t('Simple vitrage'),double:t('Double vitrage'),triple:t('Triple vitrage')},walls={heavy:t('Pierre, béton, brique'),wood:t('Bois')};
 const insulation={bien:t('Bien isolés'),moyenne:t('Moyennement isolés'),peu:t('Peu ou pas isolés')};
 const vent={aucune:t('Aucune'),simple_flux:t('VMC simple flux'),double_flux:t('VMC double flux')};
 return [
  listRow({label:t('Vitrage'),sub:glazingUse,value:said(s.vitrage&&glazing[s.vitrage])}),
  listRow({label:t('Murs du dehors'),value:said(s.murs&&walls[s.murs])}),
  listRow({label:t('Isolation des murs'),sub:t('Tirée du DPE, sinon de l’année et des travaux.'),value:said(s.isolation&&insulation[s.isolation])}),
  listRow({label:t('Ventilation'),value:said(s.ventilation&&vent[s.ventilation])}),
  listRow({label:t('Habitants'),value:said(s.habitants!=null?String(s.habitants):undefined)})];
}
/** Réglages › « Votre maison »: what each window takes when it does not set its own (« Comme la maison »). */
export function houseSection(o:HabitsContext&{uses:HouseUses}):TemplateResult{
 const f=o.foyer,shutters=(v:string)=>{const n={...f};if(v==='none')delete n.volet;else n.volet=v as Foyer['volet'];o.change(n);};
 return listSection(t('Votre maison'),[
  ...sheetRows(o,o.uses.glazing),
  listRow({label:t('Volets'),sub:o.uses.shutter,value:segmented(t('Volets'),[['none',t('Aucun')],['manual',t('À la main')],['connected',t('Motorisé')]],f.volet??'none',shutters,o.busy)})],
  {help:html`<p>${t('Chaque fenêtre reprend ces valeurs : « Comme la maison ». Une fenêtre qui diffère se change sur place, dans la page de sa pièce.')}</p><p>${t('Le vitrage et les volets sont gardés pour les conseils de l’été, qui viendront dans une prochaine version.')}</p>`});
}

export const habitsStyles=`
.nk-row-val input.nk-hm{width:96px;text-align:center;font-variant-numeric:tabular-nums}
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
