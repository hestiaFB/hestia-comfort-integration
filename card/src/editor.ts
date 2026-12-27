import {LitElement,html,css,nothing} from 'lit';
import {property,state} from 'lit/decorators.js';
import {t,fr,setLanguage} from './i18n';
import {cleanConfig,isHome,kindOf,pressOf,sectionsOf,KINDS,HOME_SECTIONS,ROOM_SECTIONS,type Config,type Entry,type Format,type HomeAssistant,type Input,type Kind,type Section} from './types';

/* The editor, laid out as Hestia Weather's: the kind of card, its shape, the room, then what the shape allows. */
const LARGE='large';
const FORMAT_INFO:Record<Format,[string,string,string]>={
  home:['mdi:home-outline',fr('Mon logement'),fr('le conseil du moment, les pièces, la nuit, la semaine')],
  full:['mdi:page-layout-body',fr('Pièce complète'),fr('une pièce : le conseil, pourquoi, la journée')],
  home_tile:['mdi:home-variant-outline',fr('Tuile du logement'),fr('le conseil du moment, rien d’autre')],
  tile:['mdi:dock-window',fr('Tuile d’une pièce'),fr('le conseil et le niveau de la pièce')],
  home_list:['mdi:format-list-bulleted',fr('Liste des pièces'),fr('la moins confortable en premier')],
  nights:['mdi:bed-outline',fr('Nuits'),fr('la note de chaque chambre, sur sept nuits')],
  week:['mdi:chart-timeline',fr('Semaine d’une pièce'),fr('quand elle est agréable, et quand elle ne l’est pas')],
  air:['mdi:weather-windy',fr('Air d’une pièce'),fr('CO₂, particules, odeurs sur leur échelle')],
  temperature:['mdi:thermometer',fr('Température d’une pièce'),fr('la mesure sur son échelle')],
  mini:['mdi:minus',fr('Ligne d’une pièce'),fr('son niveau et sa température')],
  alert:['mdi:alert-outline',fr('Alerte d’une pièce'),fr('visible seulement s’il y a un geste à faire')],
  home_mini:['mdi:home-minus-outline',fr('Ligne du logement'),fr('une ligne pour toute la maison')],
  home_alert:['mdi:home-alert-outline',fr('Alerte du logement'),fr('visible seulement s’il y a un geste à faire')]};
const KIND_LABELS:Record<Kind,string>={large:fr('Grandes cartes'),detail:fr('Cartes de détail'),small:fr('Petites cartes')};
const SECTION_LABELS:Record<Section,string>={rooms:fr('Vos pièces'),nights:fr('La nuit dernière'),night:fr('La nuit dernière (chambres)'),week:fr('Cette semaine'),why:fr('Pourquoi'),today:fr('Aujourd’hui'),know:fr('À savoir')};
const LABELS:Record<string,string>={entry_id:fr('Pièce'),title:fr('Titre (facultatif)'),sections:fr('Ce qui est affiché, dans l’ordre'),tap_action:fr('Appui court'),hold_action:fr('Appui long'),hold_path:fr('Page à ouvrir'),glass_effect:fr('Effet verre dépoli'),animations:fr('Animations')};
const HELP:Record<string,string>={glass_effect:fr('À couper sur une tablette lente.'),hold_path:fr('Par exemple /lovelace/confort.')};

/** One choice per air: rooms open onto each other each keep their own card. */
export const roomChoices=(entries:Entry[])=>entries.map(e=>({value:e.entry_id,label:e.title})).sort((a,b)=>a.label.localeCompare(b.label));
/** The card as saved after a change: what is only the default is left out, so that the YAML stays short. */
export function saved(config:Config,change:Record<string,unknown>):Input {
  const next=cleanConfig({...config,...change}) as Config&Record<string,unknown>;
  for(const key of ['title','entry_id','hold_path'] as const)if(!next[key])delete next[key];
  if(next.sections&&JSON.stringify(next.sections)===JSON.stringify(sectionsOf({...next,sections:undefined})))delete next.sections;
  for(const key of ['tap_action','hold_action'] as const){const {[key]:set,...rest}=next;if(set&&set===pressOf(rest as Config,key==='tap_action'?'tap':'hold'))delete next[key];}
  if(next.glass_effect!==false)delete next.glass_effect;
  if(next.animations!==false)delete next.animations;
  if(next.tap_action!=='page'&&next.hold_action!=='page')delete next.hold_path;
  return next;
}

export class ComfortEditor extends LitElement {
  @property({attribute:false}) hass?:HomeAssistant;
  @state() private config?:Config;
  @state() private entries:Entry[]=[];
  @state() private kind:Kind=LARGE;
  private asked=false;
  static styles=css`.genres,.formats{display:grid;gap:8px;margin:0 0 16px}.genres{grid-template-columns:repeat(3,minmax(0,1fr))}.formats{grid-template-columns:repeat(auto-fill,minmax(150px,1fr))}
    button{all:unset;box-sizing:border-box;display:flex;flex-direction:column;gap:4px;padding:10px 12px;border:1px solid var(--divider-color);border-radius:12px;cursor:pointer;color:var(--primary-text-color);font-size:12px;line-height:1.45}
    .genres button{align-items:center;text-align:center;font-weight:500;padding:12px 8px}button:hover{border-color:var(--secondary-text-color)}button:focus-visible{outline:2px solid var(--primary-color);outline-offset:2px}
    button[aria-pressed=true]{border:2px solid var(--primary-color);padding:9px 11px}.genres button[aria-pressed=true]{padding:11px 7px}ha-icon{--mdc-icon-size:20px;color:var(--secondary-text-color)}b{font-size:14px;font-weight:500}span{color:var(--secondary-text-color)}`;
  setConfig(config:Input){this.config=cleanConfig(config,config.type==='custom:hestia-comfort-home-card');this.kind=kindOf(this.config.format);}
  protected willUpdate(){setLanguage(this.hass?.language);
    if(this.hass&&!this.asked){this.asked=true;this.hass.callWS<Entry[]>({type:'hestia_comfort/entries'}).then(e=>{this.entries=e;},()=>{});}}
  private change(change:Record<string,unknown>){
    if(!this.config)return;
    const config=saved(this.config,change);this.config=cleanConfig(config);
    this.dispatchEvent(new CustomEvent('config-changed',{detail:{config},bubbles:true,composed:true}));
  }
  private schema(){
    const c=this.config!,f=c.format,form:unknown[]=[],choice=(name:string,options:[string,string][])=>({name,required:true,selector:{select:{mode:'dropdown',options:options.map(([value,label])=>({value,label:t(label)}))}}});
    if(!isHome(f,'x')){const all=f==='nights'?[{value:'',label:t('Toutes les chambres')}]:[];form.push({name:'entry_id',selector:{select:{mode:'dropdown',options:[...all,...roomChoices(this.entries)]}}});}
    if(!['nights','home_alert'].includes(f))form.push({name:'title',selector:{text:{}}});
    if(f==='home'||f==='full')form.push({name:'sections',selector:{select:{multiple:true,reorder:true,mode:'list',options:(f==='home'?HOME_SECTIONS:ROOM_SECTIONS).map(s=>({value:s,label:t(SECTION_LABELS[s])}))}}});
    const presses:[string,string][]=[...(f==='home'||f==='full'?[]:[['popup',fr('Ouvrir la carte complète')] as [string,string]]),['page',fr('Ouvrir une page')],['none',fr('Rien')]];
    const asks=c.tap_action==='page'||c.hold_action==='page';
    form.push({type:'expandable',name:'',title:t('Appuis et apparence'),icon:'mdi:tune-variant',flatten:true,schema:[choice('tap_action',presses),choice('hold_action',presses),...(asks?[{name:'hold_path',selector:{text:{}}}]:[]),
      {name:'glass_effect',selector:{boolean:{}}},{name:'animations',selector:{boolean:{}}}]});
    return form;
  }
  protected render(){
    const c=this.config;if(!c||!this.hass)return nothing;
    const data={...c,entry_id:c.entry_id??'',sections:sectionsOf(c),tap_action:c.tap_action??pressOf(c,'tap'),hold_action:c.hold_action??pressOf(c,'hold'),glass_effect:c.glass_effect!==false,animations:c.animations!==false};
    return html`<div class="genres" role="group" aria-label=${t('Type de carte')}>${(Object.keys(KINDS) as Kind[]).map(k=>html`<button type="button" aria-pressed=${this.kind===k} @click=${()=>{this.kind=k;}}>${t(KIND_LABELS[k])}</button>`)}</div>
      <div class="formats" role="group" aria-label=${t('Format')}>${KINDS[this.kind].map(f=>{const [pic,name,what]=FORMAT_INFO[f];return html`<button type="button" aria-pressed=${c.format===f} @click=${()=>this.change({format:f,sections:undefined})}><ha-icon .icon=${pic}></ha-icon><b>${t(name)}</b><span>${t(what)}</span></button>`;})}</div>
      <ha-form .hass=${this.hass} .data=${data} .schema=${this.schema()} .computeLabel=${(s:{name:string})=>t(LABELS[s.name]??s.name)} .computeHelper=${(s:{name:string})=>HELP[s.name]?t(HELP[s.name]):''}
        @value-changed=${(e:CustomEvent<{value:Record<string,unknown>}>)=>{e.stopPropagation();this.change(e.detail.value);}}></ha-form>`;
  }
}
if(!customElements.get('hestia-comfort-card-editor'))customElements.define('hestia-comfort-card-editor',ComfortEditor);
