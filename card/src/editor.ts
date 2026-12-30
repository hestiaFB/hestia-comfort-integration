import {LitElement,html,css,nothing} from 'lit';
import {property,state} from 'lit/decorators.js';
import {t,fr,setLanguage} from './i18n';
import {cleanConfig,isHome,kindOf,pressOf,unfolds,KINDS,type Config,type Entry,type Format,type HomeAssistant,type Input,type Kind} from './types';
import {CHOICES,NO_AIR,LISTS,LOOK_KEYS,dropPlain,known,lookOf,placed,type ChoiceKey,type ListKey,type ToggleKey} from './look';

/* The editor, laid out as Hestia Weather's: the kind of card, its shape as a tile, then folding groups for what the shape allows. */
const FORMAT_INFO:Record<Format,[string,string,string]>={
  home:['mdi:home-outline',fr('Mon logement'),fr('le conseil du moment, les pièces, la nuit, la semaine')],
  full:['mdi:page-layout-body',fr('Pièce complète'),fr('le conseil, pourquoi, la nuit, la journée, la semaine')],
  home_tile:['mdi:home-variant-outline',fr('Tuile du logement'),fr('le conseil du moment ; un appui la déplie')],
  tile:['mdi:dock-window',fr('Tuile d’une pièce'),fr('le conseil et le niveau ; un appui la déplie')],
  measures:['mdi:gauge',fr('Mesures'),fr('température, humidité et air d’une pièce')],
  temperature:['mdi:thermometer',fr('Température'),fr('la température d’une pièce')],
  humidity:['mdi:water-percent',fr('Humidité'),fr('l’humidité d’une pièce')],
  air:['mdi:weather-windy',fr('Air'),fr('CO₂, particules et odeurs d’une pièce')],
  today:['mdi:calendar-today',fr('Aujourd’hui'),fr('le confort d’une pièce depuis minuit')],
  night:['mdi:weather-night',fr('La nuit dernière'),fr('la note d’une chambre et sa cause')],
  week:['mdi:calendar-week',fr('Semaine d’une pièce'),fr('sa note, et jour par jour')],
  know:['mdi:information-outline',fr('À savoir'),fr('fenêtres, dehors et ventilation d’une pièce')],
  home_list:['mdi:format-list-bulleted',fr('Vos pièces'),fr('la moins confortable en premier')],
  nights:['mdi:bed-outline',fr('Nuits'),fr('la note de chaque chambre, sur sept nuits')],
  home_week:['mdi:home-analytics',fr('Semaine du logement'),fr('sa note, et celle de chaque pièce')],
  mini:['mdi:minus',fr('Ligne d’une pièce'),fr('son niveau et quelques valeurs')],
  alert:['mdi:alert-outline',fr('Alerte d’une pièce'),fr('visible seulement s’il y a un geste à faire')],
  home_mini:['mdi:home-minus-outline',fr('Ligne du logement'),fr('une ligne pour toute la maison')],
  home_alert:['mdi:home-alert-outline',fr('Alerte du logement'),fr('visible seulement s’il y a un geste à faire')]};
const KIND_LABELS:Record<Kind,string>={large:fr('Grandes cartes : le logement, une pièce complète et les tuiles'),
  piece:fr('À la carte : mesures, température, humidité, air, aujourd’hui, nuit, semaine, à savoir, vos pièces'),small:fr('Petites cartes : une ligne ou une alerte')};
/** One line under the tiles, for the kind. */
const KIND_NOTES:Record<Kind,string>={large:fr('Un appui sur un titre replie sa partie. Un appui sur une tuile la déplie.'),piece:fr('Chaque carte reprend une partie de la complète, à poser où vous voulez.'),
  small:fr('Une ligne discrète, ou une alerte qui ne se montre que si besoin.')};
const LABELS:Record<string,string>={kind:fr('Type de carte'),entry_id:fr('Pièce'),title:fr('Titre (facultatif)'),sections:fr('Ce qui est affiché, dans l’ordre'),tap_action:fr('Appui'),hold_action:fr('Appui long'),
  hold_path:fr('Page à ouvrir'),animations:fr('Animations'),couleurs:fr('Couleurs'),
  folded:fr('Repliées au départ'),measures:fr('Mesures, dans l’ordre'),night_parts:fr('Contenu'),today_parts:fr('Contenu'),week_parts:fr('Contenu'),know_parts:fr('Contenu'),mini_values:fr('Valeurs de la ligne'),
  measure_style:fr('Présentation'),rooms_shown:fr('Pièces affichées'),rooms_order:fr('Ordre'),room_value:fr('À droite de chaque pièce'),nights_style:fr('Présentation'),rooms:fr('Pièces de la liste'),
  show_level:fr('Niveau de confort'),show_temperature:fr('Température'),show_range:fr('La plus basse et la plus haute du jour'),hero_temperature:fr('Température affichée'),show_calm:fr('« Rien à faire »'),
  show_title:fr('Titre de la carte'),night_first:fr('En premier le matin'),mini_words:fr('L’état en mots')};
const HELP:Record<string,string>={couleurs:fr('Tamisées : les mêmes couleurs, plus douces.'),folded:fr('Un appui sur le titre d’une partie la replie ou la déplie.'),animations:fr('À couper sur une tablette lente.'),hold_path:fr('Par exemple /lovelace/confort.'),
  sections:fr('Cochez les parties à montrer et faites glisser pour changer l’ordre. Chacune a son groupe en dessous.'),
  show_calm:fr('Décoché, le conseil n’apparaît que s’il y a quelque chose à faire. Un geste à faire reste toujours visible.'),
  show_temperature:fr('Quand c’est elle qui gêne, elle passe dans l’anneau du conseil.'),
  hero_temperature:fr('La moyenne compte les pièces qui mesurent leur température, même décochées dans la liste.'),
  measures:fr('Une mesure décochée compte toujours dans le niveau.'),
  night_first:fr('Jusqu’à midi, la nuit passe avant le reste.'),
  rooms:fr('Une pièce décochée quitte la liste ; un geste à y faire reste annoncé.'),
  mini_values:fr('La première est en grand. Deux ou trois suffisent sur un téléphone.'),
  show_title:fr('Décoché, la carte ne montre que son contenu.')};
/** What each list can hold, in words. */
const WORDS:Record<Exclude<ListKey,'mini_values'|'sections'|'folded'>,Record<string,string>>={
  measures:{temperature:fr('Température'),humidity:fr('Humidité'),co2:fr('CO₂'),pm25:fr('Particules'),voc:fr('Odeurs (COV)')},
  night_parts:{note:fr('La note et sa cause'),strip:fr('La nuit heure par heure'),seven:fr('Les sept dernières nuits')},
  today_parts:{strip:fr('La journée heure par heure'),range:fr('La température la plus basse et la plus haute'),shares:fr('La part de chaque niveau')},
  week_parts:{note:fr('La note et le point faible'),shares:fr('La part de chaque niveau'),days:fr('Jour par jour'),rooms:fr('La note de chaque pièce')},
  know_parts:{humidity:fr('Humidité (si elle n’est pas dans « Pourquoi »)'),windows:fr('Fenêtres'),outdoor:fr('Dehors'),vmc:fr('Ventilation'),volume:fr('Pièces ouvertes sur celle-ci')}};
const SECTION_WORDS:Record<string,string>={rooms:fr('Vos pièces'),nights:fr('La nuit dernière'),night:fr('La nuit dernière (chambres)'),week:fr('Cette semaine'),why:fr('Pourquoi'),today:fr('Aujourd’hui'),know:fr('À savoir')};
const VALUE_WORDS:Record<string,string>={temperature:fr('Température'),humidity:fr('Humidité'),co2:fr('CO₂'),week:fr('Note de la semaine'),night:fr('Note de la nuit'),outdoor:fr('Température dehors'),home:fr('Moyenne de toute la maison'),heated:fr('Moyenne des pièces chauffées')};
const CHOICE_WORDS:Record<ChoiceKey,Record<string,string>>={
  hero_temperature:{outdoor:fr('Dehors'),home:fr('Moyenne de toute la maison'),heated:fr('Moyenne des pièces chauffées'),none:fr('Aucune')},
  measure_style:{rings:fr('L’air en anneaux, le reste sur son échelle'),scales:fr('Sur leur échelle'),figures:fr('En chiffres, une ligne chacune')},
  rooms_shown:{auto:fr('Les moins confortables, le reste replié'),all:fr('Toutes'),uncomfortable:fr('Seulement celles qui ne sont pas confortables')},
  rooms_order:{level:fr('La moins confortable en premier'),name:fr('Par nom')},
  room_value:{measure:fr('La mesure qui décide du niveau'),temperature:fr('La température'),week:fr('La note de la semaine')},
  nights_style:{last:fr('La nuit dernière, avec sa cause'),seven:fr('Les sept dernières nuits, en lettres')},
  couleurs:{normales:fr('Normales'),tamisees:fr('Tamisées')}};
/** The groups of each part of the complete cards. */
const PART_GROUPS:Record<string,[string,string[]]>={why:['mdi:help-circle-outline',['measures','measure_style']],night:['mdi:weather-night',['night_parts','night_first']],today:['mdi:calendar-today',['today_parts']],
  week:['mdi:calendar-week',['week_parts']],know:['mdi:information-outline',['know_parts']],rooms:['mdi:sofa-outline',['rooms','rooms_shown','rooms_order','room_value']],nights:['mdi:weather-night',['nights_style']]};
/** What the other shapes hold: one group, « Contenu ». */
const CONTENT:Partial<Record<Format,string[]>>={ measures:['measures','measure_style','show_title'],temperature:['measure_style','show_title'],humidity:['measure_style','show_title'],air:['measures','measure_style','show_title'],
  today:['today_parts','show_title'],night:['night_parts','show_title'],week:['week_parts','show_title'],know:['know_parts','show_title'],
  home_list:[...PART_GROUPS.rooms[1],'show_title'],nights:['show_title'],home_week:['week_parts','show_title'],
  mini:['mini_values','show_level','mini_words'],home_mini:['mini_values','show_level','mini_words']};
/** One choice per air: rooms open onto each other each keep their own card. */
export const roomChoices=(entries:Entry[])=>entries.map(e=>({value:e.entry_id,label:e.title})).sort((a,b)=>a.label.localeCompare(b.label));
/** The card as saved after a change: what is only the default is left out, so that the YAML stays short. */
export function saved(config:Config,change:Record<string,unknown>):Input {
  const next=cleanConfig({...config,...change}) as Config&Record<string,unknown>;
  for(const key of ['title','entry_id','hold_path'] as const)if(!next[key])delete next[key];
  dropPlain(next,next.format);
  for(const key of ['tap_action','hold_action'] as const){const {[key]:set,...rest}=next;if(set&&set===pressOf(rest as Config,key==='tap_action'?'tap':'hold'))delete next[key];}
  if(next.animations!==false)delete next.animations;
  if(next.tap_action!=='page'&&next.hold_action!=='page')delete next.hold_path;
  return next;
}

/** What the form gives back, as settings: the lists keep their order, the ticked rooms become the hidden ones, so that a
 *  room added later is listed. */
export function fromForm(config:Config,value:Record<string,unknown>,entries:string[]):Record<string,unknown> {
  const next:Record<string,unknown>={...value},look=lookOf(config);delete next.kind;delete next.rooms;
  if(Array.isArray(value.rooms)&&entries.length)next.rooms_hidden=[...look.rooms_hidden.filter(id=>!entries.includes(id)),...entries.filter(id=>!(value.rooms as string[]).includes(id))];
  for(const key of LISTS)if(Array.isArray(value[key]))next[key]=placed(look[key],value[key] as string[],known(config.format,key));
  return next;
}

export class ComfortEditor extends LitElement {
  @property({attribute:false}) hass?:HomeAssistant;
  @state() private config?:Config;
  @state() private entries:Entry[]=[];
  private asked=false;
  static styles=css`.formats{display:grid;gap:8px;margin:12px 0;grid-template-columns:repeat(auto-fill,minmax(150px,1fr))}
    button{all:unset;box-sizing:border-box;display:flex;flex-direction:column;gap:4px;padding:10px 12px;border:1px solid var(--divider-color);border-radius:12px;cursor:pointer;color:var(--primary-text-color);font-size:12px;line-height:1.45}
    button:hover{border-color:var(--secondary-text-color)}button:focus-visible{outline:2px solid var(--primary-color);outline-offset:2px}
    button[aria-pressed=true]{border:2px solid var(--primary-color);padding:9px 11px}ha-icon{--mdc-icon-size:20px;color:var(--secondary-text-color)}button[aria-pressed=true] ha-icon{color:var(--primary-color)}
    b{font-size:14px;font-weight:500}span,p{color:var(--secondary-text-color)}p{margin:0 0 16px;font-size:13px}`;
  setConfig(config:Input){this.config=cleanConfig(config,config.type==='custom:hestia-comfort-home-card');}
  protected willUpdate(){setLanguage(this.hass?.language);
    if(this.hass&&!this.asked){this.asked=true;this.hass.callWS<Entry[]>({type:'hestia_comfort/entries'}).then(e=>{this.entries=e;},()=>{});}}
  private change(change:Record<string,unknown>){
    if(!this.config)return;
    const config=saved(this.config,change);this.config=cleanConfig(config);
    this.dispatchEvent(new CustomEvent('config-changed',{detail:{config},bubbles:true,composed:true}));
  }
  /** Another shape has other parts: it starts with its own. */
  private shape(format:Format){if(format!==this.config!.format)this.change({...Object.fromEntries(LOOK_KEYS.map(k=>[k,undefined])),tap_action:undefined,hold_action:undefined,format});}
  private formed(value:Record<string,unknown>){this.change(fromForm(this.config!,value,this.entries.map(e=>e.entry_id)));}
  private field(name:string):unknown {
    const f=this.config!.format,options=(list:readonly string[],words:Record<string,string>)=>list.map(value=>({value,label:t(words[value])}));
    if(name==='rooms')return {name,selector:{select:{multiple:true,mode:'list',options:roomChoices(this.entries)}}};
    if((LISTS as readonly string[]).includes(name)){
      const key=name as ListKey,words=key==='sections'||key==='folded'?SECTION_WORDS:key==='mini_values'?VALUE_WORDS:WORDS[key];
      return {name,selector:{select:{multiple:true,reorder:key!=='folded',mode:'list',options:options(known(f,key),words)}}};
    }
    if(name in CHOICES)return {name,required:true,selector:{select:{mode:'dropdown',options:options(CHOICES[name as ChoiceKey].filter(x=>x!=='rings'||!NO_AIR.includes(f)),CHOICE_WORDS[name as ChoiceKey])}}};
    return {name:name as ToggleKey,selector:{boolean:{}}};
  }
  /** The room and the title, then folding groups: what the card shows, its look, what a tap does. */
  private schema(){
    const c=this.config!,f=c.format,form:unknown[]=[],look=lookOf(c);
    const group=(title:string,icon:string,schema:unknown[],expanded=false)=>({type:'expandable',name:'',title,icon,flatten:true,expanded,schema});
    const fields=(names:string[])=>names.map(n=>this.field(n)),press=(name:string,options:[string,string][])=>({name,required:true,selector:{select:{mode:'dropdown',options:options.map(([value,label])=>({value,label:t(label)}))}}});
    if(!isHome(f,'x')){const all=f==='nights'?[{value:'',label:t('Toutes les chambres')}]:[];form.push({name:'entry_id',selector:{select:{mode:'dropdown',options:[...all,...roomChoices(this.entries)]}}});}
    if(!['nights','home_alert'].includes(f))form.push({name:'title',selector:{text:{}}});
    if(f==='home'||f==='full'||unfolds(f)){
      form.push(group(unfolds(f)?t('Contenu de la tuile dépliée'):t('Contenu'),'mdi:view-list-outline',fields(['sections','folded']),true),
        group(t('Haut de la carte'),'mdi:page-layout-header',fields(isHome(f)?['hero_temperature','show_calm']:['show_level','show_temperature','show_range','show_calm'])),
        ...look.sections.map(s=>group(t(SECTION_WORDS[s]),PART_GROUPS[s][0],fields(PART_GROUPS[s][1]))));
    }else if(CONTENT[f])form.push(group(t('Contenu'),'mdi:view-list-outline',fields(CONTENT[f]!),true));
    const presses:[string,string][]=[...(unfolds(f)?[['toggle',fr('Déplier ou replier la tuile')] as [string,string]]:[]),...(f==='home'||f==='full'?[]:[['popup',fr('Ouvrir la carte complète')] as [string,string]]),['page',fr('Ouvrir une page')],['none',fr('Rien')]];
    const asks=c.tap_action==='page'||c.hold_action==='page';
    form.push(group(t('Fonctionnalités'),'mdi:tune-variant',[press('tap_action',presses),press('hold_action',presses.filter(([v])=>v!=='toggle')),...(asks?[{name:'hold_path',selector:{text:{}}}]:[])]),
      group(t('Visuel et performance'),'mdi:palette-outline',fields(['couleurs','animations'])));
    return form;
  }
  protected render(){
    const c=this.config;if(!c||!this.hass)return nothing;
    const kind=kindOf(c.format),look=lookOf(c),data={...c,...look,kind,rooms:this.entries.map(e=>e.entry_id).filter(id=>!look.rooms_hidden.includes(id)),entry_id:c.entry_id??'',
      tap_action:c.tap_action??pressOf(c,'tap'),hold_action:c.hold_action??pressOf(c,'hold'),animations:c.animations!==false};
    const form=(schema:unknown[],changed:(value:Record<string,unknown>)=>void)=>html`<ha-form .hass=${this.hass} .data=${data} .schema=${schema} .computeLabel=${(s:{name:string})=>t(LABELS[s.name]??s.name)}
      .computeHelper=${(s:{name:string})=>HELP[s.name]?t(HELP[s.name]):''} @value-changed=${(e:CustomEvent<{value:Record<string,unknown>}>)=>{e.stopPropagation();changed(e.detail.value);}}></ha-form>`;
    const kinds=[{name:'kind',required:true,selector:{select:{mode:'list',options:(Object.keys(KINDS) as Kind[]).map(k=>({value:k,label:t(KIND_LABELS[k])}))}}}];
    return html`${form(kinds,value=>{const k=value.kind as Kind;if(KINDS[k]&&k!==kind)this.shape(KINDS[k][0]);})}
      <div class="formats" role="group" aria-label=${t('Format')}>${KINDS[kind].map(f=>{const [pic,name,what]=FORMAT_INFO[f];return html`<button type="button" aria-pressed=${c.format===f} @click=${()=>this.shape(f)}><ha-icon .icon=${pic}></ha-icon><b>${t(name)}</b><span>${t(what)}</span></button>`;})}</div>
      <p>${t(KIND_NOTES[kind])}</p>${form(this.schema(),value=>this.formed(value))}`;
  }
}
if(!customElements.get('hestia-comfort-card-editor'))customElements.define('hestia-comfort-card-editor',ComfortEditor);
