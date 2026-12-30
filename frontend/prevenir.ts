import {html,nothing,type TemplateResult} from 'lit';
import {listSection,listRow,toggle,t} from './socle/ui';

/** One way to write to somebody, as Home Assistant offers it (configuration.py `notify_choices`). */
export interface NotifyChoice {id:string;name:string;phone:boolean}
interface Options {choices:NotifyChoice[];targets:string[];busy:boolean;change:(targets:string[])=>void}

/** « Qui est prévenu »: nobody until somebody is chosen; the phones first, the other services folded below by their name. */
export function notifySection(o:Options):TemplateResult{
 const chosen=new Set(o.targets),known=new Set(o.choices.map(c=>c.id));
 const row=(c:NotifyChoice)=>listRow({label:c.name.charAt(0).toUpperCase()+c.name.slice(1),name:c.name,sub:c.phone?undefined:c.id,value:toggle(c.name,chosen.has(c.id),on=>o.change(on?[...o.targets,c.id]:o.targets.filter(x=>x!==c.id)),o.busy)});
 const phones=o.choices.filter(c=>c.phone),others=o.choices.filter(c=>!c.phone);
 // A phone replaced or removed: said, and taken off with the same switch.
 const gone=o.targets.filter(x=>!known.has(x)).map(id=>row({id,name:t('{name} (introuvable)',{name:id.replace(/^notify\./,'')}),phone:false}));
 return listSection(t('Qui est prévenu'),[...phones.map(row),...others.map(row),...gone,
  o.choices.length||gone.length?nothing:listRow({label:t('Aucun téléphone trouvé'),sub:t('Installez l’application Home Assistant sur votre téléphone : il apparaîtra ici.')})],
  {help:html`<p>${t('Confort prévient rarement : une fenêtre ouverte sous la pluie, en plein vent ou oubliée au froid, un air vraiment chargé, de la fumée. Jamais quand la maison est vide, ni la nuit pour le CO₂ d’une chambre.')}</p><p>${t('Sans téléphone choisi, le conseil reste sur les cartes.')}</p>`});
}
/** The overview's figure: how many people are told. */
export const notifySummary=(targets:string[])=>targets.length?String(targets.length):t('Personne');
