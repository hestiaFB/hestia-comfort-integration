import {html,nothing} from 'lit';
import {listSection,listRow,moreRow,toggle,t} from './socle/ui';
import {hourBox,weekendRow,type HabitsContext} from './habitudes';

/** The household's settings: only what the person set is kept, a missing key takes its default. The settings of the 3.x
 *  engine that 4.0 does not read stay saved as they were (foyer.py), so going back finds them; none is shown here. */
export type Foyer=Partial<{sommeil:{debut:string;fin:string;fin_weekend?:string};journee_vide:{de:string;a:string}|null;
 volet:'none'|'manual'|'connected';vitrage:Glazing}>&Record<string,unknown>;
export type Glazing='simple'|'double'|'triple';
export const FOYER_DEFAULTS={sommeil:{debut:'22:00',fin:'07:00'}};

/** « Sommeil »: going to bed, getting up, the week-end's too. Réglages and the guide. */
export function sleepSection(o:{foyer:Foyer;busy:boolean;change:(next:Foyer)=>void},context?:HabitsContext){
 const s:NonNullable<Foyer['sommeil']>={...FOYER_DEFAULTS.sommeil,...o.foyer.sommeil},set=(v:Partial<typeof s>)=>o.change({...o.foyer,sommeil:{...s,...v}});
 return listSection(t('Sommeil'),[listRow({label:t('Coucher'),value:hourBox(t('Coucher'),s.debut,o.busy,v=>set({debut:v}))}),listRow({label:t('Lever'),value:hourBox(t('Lever'),s.fin,o.busy,v=>set({fin:v}))}),
  ...(context?[weekendRow(context)]:[])],
  {help:html`<p>${t('Ces heures disent quelle nuit noter, et quand une chambre dort : elle est alors jugée plus fraîche, et personne n’est prévenu pour son CO₂.')}</p>`});}

/** « Heures de sommeil de cette pièce »: a room that lives at other hours than the house. */
export function roomFoyer(o:{house:Foyer;room:Foyer;busy:boolean;change:(next:Foyer)=>void}){
 const mine=!!o.room.sommeil,s={...FOYER_DEFAULTS.sommeil,...o.house.sommeil,...o.room.sommeil},label=t('Ses propres heures de sommeil');
 const set=(v?:Foyer['sommeil'])=>{const next={...o.room};if(v)next.sommeil=v;else delete next.sommeil;o.change(next);};
 return moreRow(t('Sommeil'),mine?t('Propre à cette pièce'):t('Comme la maison'),[listRow({label,value:toggle(label,mine,on=>set(on?s:undefined),o.busy)}),
  ...(mine?[listRow({label:t('Coucher'),value:hourBox(t('Coucher'),s.debut,o.busy,v=>set({...s,debut:v}))}),listRow({label:t('Lever'),value:hourBox(t('Lever'),s.fin,o.busy,v=>set({...s,fin:v}))})]:[nothing])]);
}
