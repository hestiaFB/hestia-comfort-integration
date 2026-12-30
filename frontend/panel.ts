import {LitElement,html,unsafeCSS,nothing,type PropertyValues} from 'lit';
import {customElement,property,state} from 'lit/decorators.js';
import {live} from 'lit/directives/live.js';
import {unsafeHTML} from 'lit/directives/unsafe-html.js';
import {EXT_INFO,hacsLink} from './extensions-info';
import styles from './styles.css';
// The comfort review is shared with its Lovelace card (card/src/review.ts).
import {kpis,todoLists,listSection,listRow,saveBar,tabBar,numberField,segmented,toggle,moreRow,frame,noteBox,hubStyles,modernStyles,helpTip,pageHead,stepFooter,aboutPage,removeBlock as nkRemoveBlock,pageStyles,hassChanged,setLanguage,addDictionary,wordsReady,t,fr,currentLocale,currentLanguage,type NkLine,type NkLevel} from './socle/ui';
import {lightEditor,noLights,type Lights,type LightRule,type LightInfo} from './lights';
import {roomFoyer,sleepSection,FOYER_DEFAULTS,type Foyer} from './foyer';
import {notifySection,notifySummary} from './prevenir';
import {habitsStyles,houseSection,weekdaysRow,type HabitsContext,type HouseUses,type Sheet} from './habitudes';
import {guideFrame,welcome,askOf,guideScreens,nextScreen,guideStyles,type GuideScreen,type GuideState} from './guide';
import {overhangSketch} from './sketch';
import {words,labels,outdoor,roomConfirmKeys,multiple,exposures,kinds,measurement,newRoom,coverage,exteriorSummary,livingArea,defaultOpening,warningText,warningId,stages,outdoorGroups,airSource,airChoices,vocPreset,thresholdSources,type Candidate,type Discovery,type Health,type HealthLine,type Target,type Snapshot,type Hass,type Room,type RoomConfig,type Spec,type Extension,ordinarySize,type Heater,type OpeningMeta} from './model';
// Confort's words beside the hub's (socle 1.13): French in the code, English for any other language.
// Loaded only for a Home Assistant in another language than French (socle 1.23, PLAN-OPTIMISATION-HUB.md point 10).
addDictionary('en',()=>import('./i18n-en').then(m=>m.PANEL_EN));
// The comfort review (« Bilan », shared with the card) only when it is opened.
let reviewLoad:Promise<unknown>|undefined;
const loadReview=()=>reviewLoad??=import('../card/src/review');
/** HACS opens the repository from its GitHub address. */
const hacsUrl=(url:string)=>{const [owner,repository]=url.replace('https://github.com/','').split('/');return `https://my.home-assistant.io/redirect/hacs_repository/?owner=${owner}&repository=${repository}&category=integration`;};
/** Plural words: French says « 0 point », English « 0 points ». */
/** A saved room as the editor holds it: every window with its details, the area said even when there is none. */
const editable=(saved:RoomConfig):RoomConfig=>{const config=structuredClone(saved);config.area_id??=null;config.openings??={};for(const id of config.windows)config.openings[id]??={...defaultOpening(),sheltered:config.rain_exposed===false};return config;};
const many=(n:number)=>n>1||n===0&&currentLanguage()!=='fr';
const num=(v:number,d=1)=>v.toLocaleString(currentLocale(),{maximumFractionDigits:d,minimumFractionDigits:0});
// A sensor's name in a row of the room's page: the page already says which room.
const rowLabels:Record<string,string>=words({indoor_temperature:fr('Température'),indoor_humidity:fr('Humidité'),co2:fr('CO₂'),pm25:fr('Particules fines'),voc:fr('COV'),illuminance:fr('Luminosité'),presence:fr('Présence'),purifier:fr('Purificateur'),ventilation:fr('VMC'),ventilation_boost:fr('Vitesse rapide'),heating_indicator:fr('Indicateur de chauffe')});
const roomSections=[{stage:0,path:'mesures',label:fr('Mesures'),title:fr('Mesures'),icon:'temperature'},{stage:1,path:'ouvertures',label:fr('Ouvertures'),title:fr('Fenêtres et portes'),icon:'openings'},{stage:3,path:'chauffage',label:fr('Chauffage'),title:fr('Chauffage'),icon:'heating'},{stage:2,path:'equipements',label:fr('Équipements'),title:fr('Équipements'),icon:'air'},{stage:4,path:'piece',label:fr('La pièce'),title:fr('La pièce'),icon:'room'},{stage:7,path:'notifications',label:fr('Notifications'),title:fr('Notifications'),icon:'light'}];
// A new room goes through the tabs as steps, then its summary; a room that exists opens on its tabs, with the save bar.
const roomOrder=[0,1,3,2,4,5];
// The step menu ends on « Récapitulatif », as in every Hestia-FB brick (socle 1.12).
const createSections=[...roomSections.filter(x=>x.stage<7),{stage:5,path:'recapitulatif',label:fr('Récapitulatif'),title:fr('Récapitulatif'),icon:'review'}];
const repository='https://github.com/hestiaFB/hestia-comfort-integration';
// The third-party integrations by theme on the Extensions page, as in Hestia Weather; one not listed here goes under « Autres ».
const themes:[string,string[]][]=[[fr('Chauffage'),['versatile_thermostat']],[fr('Volets'),['adaptive_cover_pro','cover_automatic','cover_extender']],[fr('Présence'),['alarmo','aegis_ajax']],[fr('Lumières'),['wled']],[fr('Autres'),[]]];
let pickerLoad:Promise<string|null>|undefined;
// Home Assistant loads its entity picker lazily; a card editor makes it available to this page.
function loadPicker():Promise<string|null>{
 pickerLoad??=(async()=>{
  const tag=()=>customElements.get('ha-selector')?'ha-selector':customElements.get('ha-entity-picker')?'ha-entity-picker':null;
  if(tag())return tag();
  try{const helpers=await (window as unknown as {loadCardHelpers?:()=>Promise<{createCardElement:(c:object)=>Promise<HTMLElement>}>}).loadCardHelpers?.();
   if(helpers)for(const config of [{type:'tile',entity:'sun.sun'},{type:'entities',entities:['sun.sun']}]){const card=await helpers.createCardElement(config);await (card.constructor as unknown as {getConfigElement?:()=>Promise<unknown>}).getConfigElement?.();if(tag())break;}}
  catch{/* the simple search list remains available */}
  for(let i=0;i<30&&!tag();i++)await new Promise(r=>setTimeout(r,100));
  return tag();
 })();
 return pickerLoad;
}
/** The house's settings while its guide is open. */
interface HouseDraft {foyer:Foyer;notify:string[];lights:Lights}
@customElement('hestia-comfort-setup')
export class ComfortSetup extends LitElement {
 static styles=[unsafeCSS(styles),hubStyles,modernStyles,pageStyles,unsafeCSS(habitsStyles),unsafeCSS(guideStyles)];
 @property({attribute:false}) hass?:Hass;
 @property({attribute:false}) route?:{prefix?:string;path:string};
 @property({type:Boolean}) narrow=false;
 @state() private snapshot?:Snapshot;
 @state() private discovery?:Discovery;
 @state() private draft?:RoomConfig;
 @state() private exteriorDraft?:Record<string,Spec>;
 @state() private entryId?:string;
 @state() private stage=0;
 @state() private busy=false;
 @state() private lightInfo:Record<string,LightInfo|null>={};
 @state() private error='';
 @state() private saved='';
 @state() private search:Record<string,string>={};
 @state() private acknowledged:string[]=[];
 @state() private confirmed=false;
 // What the last save found still to confirm, as the server says it: shown even for a sensor `pending` does not list.
 @state() private serverPending:{id:string;name:string}[]=[];
 @state() private health?:Health;
 @state() private healthLoading=true;
 // The integration whose page is open under Extensions.
 @state() private extKey?:string;
 // The version of each extension, from Home Assistant's manifest; null while asked or unknown.
 @state() private versions:Record<string,string|null>={};
 // « Réglages → Lumière »: the light of the whole home, on its own page.
 @state() private lightPage=false;
 private originalExterior='';
 // The room's settings as saved, to show the save bar only once something changed (CAHIER-HUB.md § 6).
 private original='';
 @state() private healthError='';
 private healthGeneration=0;
 // The tab opens on the home's technical state; « Modifier » leads to the rooms.
 @state() private page:'health'|'rooms'|'review'|'settings'|'pieces'|'about'='health';
 /** A room or the general settings being read: nothing else is shown meanwhile, not even the home for an instant. */
 @state() private opening=false;
 @state() private cardLoad:'idle'|'loading'|'done'|'failed'='idle';
 // The comfort review (review.ts): the home's dashboard, or one room's sheet.
 @state() private reviewRoom?:string;
 @state() private adding=false;
 @state() private weatherAir:{provider:string;index:number|null;label:string|null}|null=null;
 @state() private weatherSeason:string|null=null;
 @state() private overview?:{area_id:string;name:string;suggestions:Record<string,string|string[]>;temperatures:number}[];
 @state() private picked:string[]=[];
 @state() private weatherEntry:string|null=null;
 @state() private proposed:string[]=[];
 @state() private confirmDiscard=false;
 @state() private confirmRemove=false;
 @state() private freeName='';
 @state() private preview?:string;
 @state() private previewEdited=false;
 // Home Assistant's picker: undefined while it loads, null when it could not be loaded (the plain list then).
 @state() private pickerTag:string|null|undefined=undefined;
 // The installation guide (guide.ts): the key of its screen, null when not open; the house's or a room's; where it was opened.
 @state() private guideAt:string|null=null;
 private guideKind:'house'|'room'='room';
 private guideFrom:'home'|'room'='home';
 // The house's settings in the guide: saved at each change in Réglages, here kept until its last screen.
 @state() private houseDraft?:HouseDraft;
 private houseOriginal='';
 // « Ajouter avec le guide » on the Pièces page: the room chosen opens in its guide.
 @state() private addingGuide=false;
 private generation=0;
 private connection?:unknown;
 private routeHandled:string|undefined;
 private workspaceGeneration=0;
 private workspaceKey='';
 private drafts=new Map<string,{draft?:RoomConfig;exteriorDraft?:Record<string,Spec>;discovery?:Discovery;entryId?:string;stage:number;revision:string;acknowledged:string[];proposed:string[];search:Record<string,string>;weatherEntry:string|null;houseDraft?:HouseDraft;houseOriginal?:string}>();
 private revision='';
 private previewCard?:{id:string;el:HTMLElement&{hass?:unknown;setConfig?:(c:object)=>void}};
 private beforeUnload=(e:BeforeUnloadEvent)=>{if(this.draft||this.exteriorDraft||this.drafts.size){e.preventDefault();e.returnValue='';}};
 // The words of a language arrive after the page (socle 1.23): drawn again with them.
 private words=()=>this.requestUpdate();
 connectedCallback(){super.connectedCallback();window.addEventListener('hestia-words',this.words);if(this.hass&&!this.snapshot){this.connection=this.hass.connection;void this.load();}else if(this.healthLoading&&this.snapshot)void this.loadHealth();window.addEventListener('beforeunload',this.beforeUnload);void loadPicker().then(tag=>this.pickerTag=tag);}
 disconnectedCallback(){super.disconnectedCallback();this.workspaceGeneration++;this.opening=false;if(this.busy)this.routeHandled=undefined;this.generation++;this.healthGeneration++;window.removeEventListener('beforeunload',this.beforeUnload);window.removeEventListener('hestia-words',this.words);}
 // Home Assistant hands a new `hass` at every change of state in the home (8 a second on the lab): this tab redraws only when
 // one of the entities it shows changes, or its language, theme or connection (socle 1.23, PLAN-OPTIMISATION-HUB.md point 7).
 // The card's preview follows every change.
 protected shouldUpdate(changed:PropertyValues){
  if(changed.has('hass')&&this.previewCard)this.previewCard.el.hass=this.hass;
  return !(changed.size===1&&changed.has('hass'))||hassChanged(changed.get('hass') as Hass|undefined,this.hass,this.shown(),this.hassSeen);}
 private hassSeen={};
 /** Every entity this tab may show: the rooms' and the outside's sensors, the alarm, the lights, and the room being set. */
 private shown():string[]{const ids:string[]=[];
  const add=(v:unknown):void=>{if(typeof v==='string'){if(v.includes('.'))ids.push(v);}else if(Array.isArray(v))v.forEach(add);else if(v&&typeof v==='object')Object.values(v).forEach(add);};
  add(this.snapshot?.rooms.map(r=>r.config));add(this.snapshot?.home);add(this.draft);add(this.exteriorDraft);return ids;}
 protected updated(changed:PropertyValues){
  if(this.page==='review')void loadReview();
  // The hub's words (socle 1.13) follow Home Assistant's language.
  // Its words come back from Confort in the new language too: the report is asked again.
  if(setLanguage(this.hass?.language)){this.requestUpdate();if(this.snapshot)void this.loadHealth();}
  this.setAttribute('data-theme',this.hass?.themes?.darkMode===false?'light':'dark');
  if(changed.has('hass')&&this.hass&&(this.hass.connection!==this.connection||!this.snapshot&&!this.busy&&!this.error)){this.connection=this.hass?.connection;void this.load();}
  if(changed.has('hass')&&this.previewCard)this.previewCard.el.hass=this.hass;
  if(changed.has('route')&&this.snapshot)void this.followRoute();
  // Fresh state after every change of the home (a room saved, the exterior changed…).
  if(changed.has('snapshot')&&this.snapshot)void this.loadHealth();
  // An error appears next to what the person was doing, never only at the top of a long page.
  if(changed.has('error')&&this.error)this.renderRoot.querySelector('.error')?.scrollIntoView({block:'center',behavior:'smooth'});
 }
 private async load(){
  if(!this.hass)return;const generation=++this.generation;this.busy=true;this.error='';
  try{const [value]=await Promise.all([this.ws<Snapshot>({type:'hestia_comfort/configuration'}),wordsReady()]);if(generation===this.generation){this.snapshot=value;await this.followRoute();if(!value.rooms.length)await this.loadOverview();}}
  catch(e){if(generation===this.generation)this.error=this.message(e);}
  finally{if(generation===this.generation)this.busy=false;}
 }
 // Just after « Enregistrer », Home Assistant reloads the room: its sensors and its report are missing for a few seconds (« À régler », no temperature under its name):
 // once it is back, the report and the sensors' state are asked again, at 4 then 10 s.
 private settleAfterSave(entryId:string){
  for(const ms of [4000,10000])setTimeout(()=>{if(!this.isConnected)return;void this.loadHealth();
   const d=this.draft;if(d&&this.entryId===entryId)void this.discover(d.area_id,entryId).then(found=>{if(this.entryId===entryId)this.discovery=found;},()=>{});},ms);}
 private async loadHealth(){
  const generation=++this.healthGeneration;this.healthLoading=true;this.healthError='';
  try{const value=await this.ws<Health>({type:'hestia_comfort/health'});if(generation===this.healthGeneration)this.health=value;}
  catch(e){if(generation===this.healthGeneration)this.healthError=this.message(e);}
  finally{if(generation===this.healthGeneration)this.healthLoading=false;}
 }
 private healthScreen(){
  if(this.health)return html`${this.healthError?html`<p class="notice error" role="alert">${t('Le bilan n’a pas pu être actualisé.')} <button @click=${()=>void this.loadHealth()}>${t('Réessayer')}</button></p>`:nothing}${this.healthPage()}`;
  // The rooms are known before the report: they stay one click away while it loads.
  return html`${this.head()}${this.healthError?html`<p class="notice error" role="alert">${t('Le bilan technique n’a pas pu être chargé.')} ${this.healthError}</p>
   <div class="actions"><button @click=${()=>void this.loadHealth()}>${t('Réessayer')}</button></div>`
   :html`<p class="muted" role="status">${t('Chargement du bilan technique…')}</p>`}
   ${this.roomList()}`;
 }
 private async goTo(t:Target){
  if(t.kind==='exterior')return this.editExterior();
  if(t.kind==='area')return this.start({area_id:t.area_id,name:this.areaName(t.area_id)});
  const room=this.snapshot?.rooms.find(r=>r.entry_id===t.entry_id);if(room)return this.editRoom(room);
 }
 private hline(l:HealthLine){
  return html`<li class=${l.level}><span class="hl-dot"></span><div><strong>${l.text}</strong>${l.why?html`<span class="hl-why">${l.why}</span>`:nothing}</div>
   ${l.target?html`<button class="link hl-go" ?disabled=${this.busy} @click=${()=>void this.goTo(l.target!)}>${l.target.label}</button>`:nothing}</li>`;
 }
 /** The technical home of Confort: is everything working, then each room once, then the links. */
 private healthPage(){const h=this.health!,told=this.snapshot?.home.notify??[];
  // A sensor read from the room sharing the air is counted once, in the room that has it.
  const cells=h.rooms.flatMap(r=>r.cells).filter(c=>c.level!=='shared'),configured=h.sensors?.total??cells.filter(c=>c.level!=='none').length,answering=h.sensors?.answering??cells.filter(c=>c.level==='ok').length;
  return html`${this.head({level:h.level==='ok'?'ok':'todo',text:h.level==='ok'?t('Tout fonctionne'):h.summary,detail:h.rooms_summary})}
  ${kpis([{value:`${answering} / ${configured}`,label:t('capteurs qui répondent'),level:answering===configured?'ok':'todo'},
   {value:String(h.rooms.length),label:many(h.rooms.length)?t('pièces suivies'):t('pièce suivie'),go:()=>this.path('pieces')},
   {value:notifySummary(told),label:told.length?(many(told.length)?t('téléphones prévenus'):t('téléphone prévenu')):t('n’est prévenu'),level:told.length?undefined:'todo',go:()=>this.path('reglages')}])}
  ${todoLists(h.todo.map(l=>this.nkLine(l)),h.tips.map(l=>this.nkLine(l)))}
  ${this.roomList()}${this.guideRows()}`;}
 /** The house as Réglages and the guide show it: its settings, and what already says the absences. */
 private habitsContext(house:Foyer=this.foyer()):HabitsContext{const s=this.snapshot!;
  // As the engine reads it (room/presence.py): the alarm of the extensions, else the people of Home Assistant.
  const alarm=s.home.alarm_read,absences=alarm?String(this.hass?.states?.[alarm]?.attributes?.friendly_name??alarm):s.home.people?t('les personnes de Home Assistant'):null;
  return {foyer:house,busy:this.busy,absences,sheet:this.sheet(),openSheet:()=>this.openSheet(),change:next=>void this.saveFoyer(next)};}
 /** How many windows take each value of « Votre maison ». */
 private houseUses(house:Foyer=this.foyer()):HouseUses{const windows=(this.snapshot?.rooms??[]).flatMap(r=>r.config.windows.map(w=>r.config.openings?.[w]??{}));
  const said=(n:number,own:number)=>own?t('Repris par {n} ouvrants · {own} différents',{n,own}):t('Repris par {n} ouvrants',{n});
  // A window « Comme la maison »: no value of its own, or the house's.
  const glazing=windows.filter(m=>!('glazing' in m&&m.glazing&&m.glazing!==(this.sheet().vitrage??house.vitrage??'double'))).length,
   shutter=windows.filter(m=>!('shutter' in m&&m.shutter&&m.shutter!==(house.volet??'none'))).length;
  return {glazing:said(glazing,windows.length-glazing),shutter:said(shutter,windows.length-shutter)};}
 /** The top of the Accueil: the same as every brick's, with its way to the general settings. */
 private head(state?:{level:NkLevel;text:string;detail?:string}){return pageHead({title:t('Confort'),state});}
 /** The rooms, one line each: what it measures; a tap opens the room. */
 private roomList(title=t('Pièces')){const todo=new Map<string,number>();
  for(const l of this.health?.todo??[])if(l.target?.kind==='room')todo.set(l.target.entry_id,(todo.get(l.target.entry_id)??0)+1);
  // The overview says how each room is now; the list of rooms, what each one measures.
  const now=(r:Room)=>{const v=(id?:string|string[])=>{const e=Array.isArray(id)?id[0]:id,x=e?this.hass?.states?.[e]?.state:undefined;return x!=null&&x!==''&&Number.isFinite(Number(x))?Number(x):undefined;};
   const temp=v(r.config.sources.indoor_temperature),hum=v(r.config.sources.indoor_humidity);
   return [temp!=null?num(temp,1)+' °C':'',hum!=null?num(hum,0)+' %':''].filter(Boolean).join(' · ')||undefined;};
  const overview=!!title;
  return listSection(title,this.snapshot!.rooms.map(r=>{const others=(this.volumeName(r.entry_id)??'').split(' · ').filter(x=>x&&x!==r.title),same=others.length?t('même air que {names}',{names:others.join(t(' et '))}):'',bad=todo.get(r.entry_id);
   return listRow({name:r.title,label:overview?(bad?html`<strong>${r.title}</strong>`:r.title):html`${r.title}${bad?html` <span class="nk-pill todo">${t('À régler')}</span>`:nothing}`,level:bad?'todo':undefined,
    sub:overview?same||undefined:[coverage(r.config),same].filter(Boolean).join(' · '),value:overview?now(r):undefined,go:()=>void this.openRoom(r.entry_id)});}));}
 /** « Pièces »: every room, to open or to add. */
 private roomsPage(){return html`${pageHead({title:t('Pièces'),actions:this.adding?[{label:t('Fermer'),onClick:()=>{this.adding=false;}}]:[{label:t('Ajouter avec le guide'),onClick:()=>{this.adding=true;this.addingGuide=true;}},{label:t('Ajouter une pièce'),onClick:()=>{this.adding=true;this.addingGuide=false;}}]})}
  ${this.adding?html`<div class="ac-add">${this.addRoom()}</div>`:nothing}${this.roomList('')}`;}
 private nkLine(l:HealthLine):NkLine{return {level:l.level,text:l.text,why:l.why,go:l.target?{label:l.target.label,onClick:()=>void this.goTo(l.target!),disabled:this.busy}:null};}
 /** A new room: one of the Home Assistant areas not yet followed, or a free room. */
 private addRoom(){const s=this.snapshot!,used=new Set(s.rooms.map(r=>r.config.area_id).filter((a):a is string=>!!a));const living=livingArea(s.areas,used);
  const areas=s.areas.filter(a=>!a.outdoor&&!used.has(a.area_id)&&(s.rooms.length||a!==living));
  return html`${areas.length&&!(this.overview&&!s.rooms.length)?html`<p class="hint">${t('Vos pièces Home Assistant : leurs capteurs vous seront proposés.')}</p><div class="area-buttons">${areas.map(a=>html`<button @click=${()=>this.start(a,'',this.addingGuide)}>${a.name}</button>`)}</div>`:nothing}
   <form class="free" @submit=${(e:Event)=>{e.preventDefault();void this.start(null,this.freeName,this.addingGuide);}}><label>${t('Pièce libre, sans pièce Home Assistant')}<input type="text" maxlength="100" placeholder=${t('Par exemple : Étage')} .value=${this.freeName} @input=${(e:Event)=>this.freeName=(e.target as HTMLInputElement).value}></label><button type="submit">${t('Créer')}</button></form>`;}
 /** « Salon · Cuisine » for a room open onto others, from the rooms' « Même air » settings. */
 private volumeName(entry_id:string):string|null{
  const rooms=this.snapshot?.rooms??[],own=rooms.find(r=>r.entry_id===entry_id);
  // Computed by Confort (configuration.volume): « Ma maison » first, then the rooms' own « Même air ».
  if(own?.volume){if(!own.volume.length)return null;const group=new Set([entry_id,...own.volume]);
   return rooms.filter(r=>group.has(r.entry_id)).sort((a,b)=>Object.keys(b.config.sources??{}).length-Object.keys(a.config.sources??{}).length||a.title.localeCompare(b.title,'fr')).map(r=>r.title).join(' · ');}
  const links=new Map(rooms.map(r=>[r.entry_id,new Set(r.config.open_to??[])]));
  const group=new Set([entry_id]),todo=[entry_id];
  while(todo.length){const id=todo.pop()!;for(const r of rooms)if(!group.has(r.entry_id)&&(links.get(id)?.has(r.entry_id)||links.get(r.entry_id)?.has(id))){group.add(r.entry_id);todo.push(r.entry_id);}}
  if(group.size<2)return null;
  return rooms.filter(r=>group.has(r.entry_id)).sort((a,b)=>Object.keys(b.config.sources??{}).length-Object.keys(a.config.sources??{}).length||a.title.localeCompare(b.title,'fr')).map(r=>r.title).join(' · ');
 }
 /** A command of Confort, answered in the panel's language (engine/i18n.py). */
 private ws<T>(msg:Record<string,unknown>){return this.hass!.callWS<T>({...msg,language:this.hass!.language});}
 private message(e:unknown){return typeof e==='object'&&e&&'message' in e?String(e.message):t('La connexion est indisponible. Réessayez sans quitter votre brouillon.');}
 private path(path:string){if(!this.isConnected)return;this.opening=false;const full='/'+path.replace(/^\//,'');this.routeHandled=full==='/'?'':full;const [key,sub]=path.split('/');if(key==='bilan'){this.page='review';this.reviewRoom=sub;}else if(key==='reglages'){this.page='settings';this.lightPage=sub==='lumiere';}else if(key==='pieces'&&!sub)this.page='pieces';else if(key==='a-propos')this.page='about';else if(!key)this.page='health';this.extKey=key==='extensions'?sub:undefined;history.pushState(null,'',(this.route?.prefix??'/hestia/confort')+(path?'/'+path:''));window.dispatchEvent(new CustomEvent('location-changed'));}
 private remember(){if(this.workspaceKey&&(this.draft||this.exteriorDraft))this.drafts.set(this.workspaceKey,{draft:this.draft,exteriorDraft:this.exteriorDraft,discovery:this.discovery,entryId:this.entryId,stage:this.stage,revision:this.revision,acknowledged:this.acknowledged,proposed:this.proposed,search:this.search,weatherEntry:this.weatherEntry,houseDraft:this.houseDraft,houseOriginal:this.houseOriginal});}
 private async followRoute(){
  const path=this.route?.path??'';if(this.routeHandled===path)return;
  // A route that is not the browser's address is a late copy of one already left (Home Assistant can send the former
  // page again just after a save): following it reopened that page behind the preview, stuck on « Chargement… ».
  const here=decodeURI(location.pathname).replace(/\/$/,'');if(this.route?.prefix&&here!==(this.route.prefix+path).replace(/\/$/,''))return;this.routeHandled=path;const generation=++this.workspaceGeneration;this.remember();
  const [id,section]=path.split('/').filter(Boolean);const key=id??'';this.extKey=key==='extensions'?section:undefined;
  // A newer page takes over: the « Chargement… » of the one it replaces must not stay forever.
  this.opening=false;this.workspaceKey=key;this.guideAt=null;this.houseDraft=undefined;this.draft=undefined;this.exteriorDraft=undefined;this.discovery=undefined;this.entryId=undefined;this.preview=undefined;this.error='';this.saved='';this.confirmDiscard=false;this.confirmRemove=false;
  // The tab opens on its technical home; « pieces » is the list of rooms to set.
  // « pieces » (the former list of rooms) is now the general settings, like every brick's.
  // The menu's pages (CAHIER-HUB.md § 5.1).
  // The house's guide (guide.ts): its draft kept while the person looks elsewhere, else the saved settings.
  if(key==='guide'){this.page='health';const kept=this.drafts.get('guide');if(kept?.houseDraft){Object.assign(this,kept);this.guideKind='house';this.guideFrom='home';this.guideAt='welcome';return;}await this.openHouseGuide(false);return;}
  if(key==='pieces'&&!section){this.page='pieces';if(!this.health)void this.loadHealth();return;}
  // « À propos », a page of every brick's menu (socle 1.22): versions and the project's links.
  if(key==='a-propos'){this.page='about';if(!this.health)void this.loadHealth();return;}
  // The general settings only list the rooms; the extensions (and the outside they give) have their own page.
  if(key==='reglages'){this.page='settings';this.lightPage=section==='lumiere';return;}
  this.page=key==='bilan'?'review':'health';this.reviewRoom=key==='bilan'?section:undefined;if(key==='bilan')return;
  const cached=this.drafts.get(key);
  if(cached){Object.assign(this,cached);if(section==='guide'&&this.draft){this.guideKind='room';this.guideAt='welcome';return;}this.stage=roomSections.find(x=>x.path===section)?.stage??(section==='recapitulatif'?5:cached.stage);return;}
  if(id==='apercu'&&this.snapshot?.rooms.some(r=>r.entry_id===section)){this.preview=section;this.previewEdited=true;return;}
  const room=this.snapshot?.rooms.find(r=>r.entry_id===id);this.opening=id==='extensions'||!!room;
  try{if(id==='extensions'){await this.editExterior(false);return;}
   if(room&&section==='guide'){await this.editRoom(room,false);if(generation===this.workspaceGeneration&&this.draft){this.guideKind='room';this.guideFrom='home';this.guideAt='welcome';}return;}
   if(room){await this.editRoom(room,false);if(generation===this.workspaceGeneration)this.stage=roomSections.find(x=>x.path===section)?.stage??(section==='recapitulatif'?5:0);}else if(id){this.error=t('Cette pièce n’est plus disponible. Choisissez une pièce ci-dessous.');}}
  finally{if(generation===this.workspaceGeneration)this.opening=false;}
 }
 private async loadOverview(){
  try{const o=await this.ws<{areas:NonNullable<ComfortSetup['overview']>}>({type:'hestia_comfort/overview'});const living=livingArea(o.areas.map(a=>({...a,outdoor:false})),new Set());this.overview=living?[...o.areas.filter(a=>a.area_id===living.area_id),...o.areas.filter(a=>a.area_id!==living.area_id)]:o.areas;this.picked=o.areas.filter(a=>typeof a.suggestions.indoor_temperature==='string').map(a=>a.area_id);}
  catch{this.overview=[];}
 }
 private detected(s:Record<string,string|string[]>){const parts=[s.indoor_temperature&&t('température'),s.indoor_humidity&&t('humidité'),s.co2&&'CO₂',s.heating&&t('chauffage')].filter(Boolean) as string[];const n=Array.isArray(s.windows)?s.windows.length:0;if(n)parts.push(n>1?t('{n} ouvrants',{n}):t('{n} ouvrant',{n}));return parts.join(', ');}
 // Creates every checked room at once with Hestia-FB's unambiguous proposals; each room keeps its assistant.
 private async createAll(){
  const areas=(this.overview??[]).filter(a=>this.picked.includes(a.area_id));if(!areas.length){this.error=t('Cochez au moins une pièce.');return;}
  this.busy=true;this.error='';let created=0;
  try{for(const a of areas){const discovery=await this.discover(a.area_id);const snapshot:Snapshot=await this.ws<Snapshot>({type:'hestia_comfort/save_config',config:newRoom({area_id:a.area_id,name:a.name},'',discovery),revision:this.snapshot!.revision,acknowledged:[]});this.snapshot=snapshot;created++;}
   this.saved=(created>1?t('{n} pièces créées.',{n:created}):t('{n} pièce créée.',{n:created}))+' '+t('Ouvrez chacune pour renseigner l’exposition des ouvrants et compléter si besoin.');this.overview=undefined;}
  catch(e){this.error=(created?(created>1?t('{n} pièces créées, puis : ',{n:created}):t('{n} pièce créée, puis : ',{n:created})):'')+this.message(e);}
  finally{this.busy=false;}
 }
 private menu(){this.dispatchEvent(new CustomEvent('hass-toggle-menu',{bubbles:true,composed:true}));}
 private areaName(id:string|null){return id?this.snapshot?.areas.find(a=>a.area_id===id)?.name??id:'';}
 private async discover(area_id?:string|null,entry_id?:string){
  const d=await this.ws<Discovery>({type:'hestia_comfort/discover',...(area_id?{area_id}:{}),...(entry_id?{entry_id}:{})});
  // The cover's override switches are sent once when they are its automation's (configuration.py discover).
  if(!d.candidates.shutter_override&&d.candidates.shutter_auto)d.candidates.shutter_override=d.candidates.shutter_auto;
  return d;
 }
 private begin(){this.confirmRemove=false;this.adding=false;this.busy=true;this.error='';this.saved='';this.preview=undefined;this.search={};this.confirmed=false;this.serverPending=[];}
 private async start(area:{area_id:string;name:string}|null,name='',guide=false){
  if(!area&&!name.trim()){this.error=t('Donnez un nom à la pièce libre, par exemple « Étage » ou « Suite parentale ».');return;}
  // From the general settings their draft is kept for the way back, and gives way to the new room's.
  const workspace=this.workspaceGeneration;this.remember();this.begin();
  try{const d=await this.discover(area?.area_id);if(workspace!==this.workspaceGeneration)return;this.exteriorDraft=undefined;this.discovery=d;this.revision=d.revision;this.entryId=undefined;this.draft=newRoom(area,name.trim(),d);this.proposed=[...Object.values(this.draft.sources),...this.draft.windows];this.stage=0;this.acknowledged=[];this.freeName='';this.workspaceKey='nouvelle';if(guide){this.guideKind='room';this.guideFrom='home';this.guideAt='welcome';this.path('nouvelle/guide');}else this.path('nouvelle/temperature');}
  catch(e){this.error=this.message(e);}finally{this.busy=false;}
 }
 private async editRoom(room:Room,route=true){
  const cached=this.drafts.get(room.entry_id);if(route&&cached){Object.assign(this,cached);this.workspaceKey=room.entry_id;this.path(room.entry_id+'/'+(roomSections.find(x=>x.stage===this.stage)?.path??'mesures'));return;}
  const generation=this.workspaceGeneration;this.begin();
  try{const d=await this.discover(room.config.area_id,room.entry_id);if(generation!==this.workspaceGeneration)return;this.discovery=d;this.revision=d.revision;this.entryId=room.entry_id;
   const config=editable(room.config);
   this.draft=config;this.original=JSON.stringify(config);this.proposed=[];this.stage=0;this.acknowledged=[...(config.acknowledged??[])];this.workspaceKey=room.entry_id;if(route)this.path(room.entry_id+'/mesures');}
  catch(e){this.error=this.message(e);}finally{this.busy=false;}
 }
 private async editExterior(route=true){
  const cached=this.drafts.get('extensions');if(route&&cached){Object.assign(this,cached);this.workspaceKey='extensions';this.path('extensions');return;}
  const generation=this.workspaceGeneration;this.begin();
  try{const d=await this.discover();if(generation!==this.workspaceGeneration)return;this.discovery=d;this.revision=d.revision;this.exteriorDraft=structuredClone(this.snapshot!.home.sources);this.weatherEntry=this.snapshot!.home.weather??null;this.acknowledged=[...(this.snapshot!.home.acknowledged??[])];this.proposed=[];this.workspaceKey='extensions';if(this.weatherEntry)await this.useWeather(this.weatherEntry,true);this.originalExterior=JSON.stringify([this.exteriorDraft,this.weatherEntry]);if(route)this.path('extensions');}
  catch(e){this.error=this.message(e);}finally{this.busy=false;}
 }
 // Takes Hestia Weather's station and signals as the whole exterior; only the caution on the air stays the person's.
 private async useWeather(entry_id:string,quiet=false){
  if(!quiet)this.busy=true;this.error='';
  try{const p=await this.ws<{entry_id:string;title:string;sources:Record<string,Spec>;air?:{provider:string;index:number|null;label:string|null}|null;season?:string|null}>({type:'hestia_comfort/weather_proposal',entry_id});
   const caution=this.exteriorDraft?.pollution?.block_from,next={...p.sources};if(next.pollution&&caution)next.pollution={...next.pollution,block_from:caution};
   this.exteriorDraft=next;this.weatherEntry=p.entry_id;this.weatherAir=p.air??null;this.weatherSeason=p.season??null;if(!quiet)this.saved=t('Les mesures de Hestia Weather ({place}) sont reprises : enregistrez pour les garder.',{place:p.title});}
  catch(e){if(quiet)this.weatherEntry=entry_id;this.error=this.message(e);}finally{if(!quiet)this.busy=false;}
 }
 private ownSensors(){if(this.exteriorDraft?.pollution?.adapter==='hestia_air')this.clear('pollution');this.weatherEntry=null;this.weatherAir=null;this.weatherSeason=null;this.saved='';}
 private async changeArea(area_id:string){
  if(!this.draft)return;this.busy=true;this.error='';
  try{const d=await this.discover(area_id||null,this.entryId);this.discovery=d;this.revision=d.revision;this.draft={...this.draft,area_id:area_id||null,floor_id:null};}
  catch(e){this.error=this.message(e);}finally{this.busy=false;}
 }
 private async refreshCandidates(){
  this.busy=true;this.error='';
  try{const d=await this.discover(this.draft?.area_id,this.entryId);if(d.revision!==this.revision){this.error=t('La configuration a changé ailleurs. Votre brouillon est conservé ; revenez à Mon logement et rechargez avant d’enregistrer.');return;}this.discovery=d;this.saved=t('La liste des capteurs a été actualisée. Vos choix restent inchangés.');}
  catch(e){this.error=this.message(e);}finally{this.busy=false;}
 }
 // Deleting a room leaves the person's devices untouched; an area room is proposed again on the home page.
 private async removeRoom(){const id=this.entryId,d=this.draft;if(!id||!d)return;this.busy=true;this.error='';
  try{const snapshot=await this.ws<Snapshot>({type:'hestia_comfort/remove_room',entry_id:id,revision:this.revision});this.snapshot=snapshot;this.discard();this.confirmRemove=false;
   this.saved=t('« {name} » est supprimée. Vos capteurs n’ont pas été touchés.',{name:d.name})+(d.area_id?' '+t('La pièce vous est de nouveau proposée ci-dessous.'):'');if(!snapshot.rooms.length)await this.loadOverview();}
  catch(e){this.error=this.message(e);}finally{this.busy=false;}
 }
 private removeBlock(){const d=this.draft!;if(!this.entryId)return nothing;
  return nkRemoveBlock({link:t('Supprimer cette pièce'),title:t('Supprimer « {name} » ?',{name:d.name}),lines:[t('Cette pièce ne sera plus suivie et sa carte n’affichera plus rien. Vos appareils et capteurs Home Assistant ne sont pas touchés.'),
   d.area_id?t('La pièce Home Assistant vous sera de nouveau proposée.'):t('Vous pourrez la recréer comme pièce libre.')],keep:t('Garder la pièce'),confirm:t('Supprimer la pièce'),asking:this.confirmRemove,busy:this.busy,
   onAsk:()=>{this.confirmRemove=true;},onCancel:()=>{this.confirmRemove=false;},onConfirm:()=>void this.removeRoom()});}
 /** Leaving asks only when something is really unsaved: a new room not created yet, or choices that differ from the saved ones (after « Enregistrer », nothing is pending). */
 private cancel(){const pending=this.exteriorDraft?this.exteriorChanges()>0:this.draft?(!this.entryId||this.changes()>0):false;
  if(pending){this.confirmDiscard=true;return;}this.discard();}
 private discard(){if(this.guideAt!==null&&!(this.guideKind==='room'&&this.guideFrom==='room')){this.closeGuide();return;}const back=this.draft&&!this.exteriorDraft?'pieces':'';this.drafts.delete(this.workspaceKey);this.workspaceKey='';this.path(back);this.confirmDiscard=false;this.draft=undefined;this.exteriorDraft=undefined;this.discovery=undefined;this.entryId=undefined;this.error='';this.acknowledged=[];this.proposed=[];}
 private selected(key:string):string[]{if(this.exteriorDraft)return this.exteriorDraft[key]?[this.exteriorDraft[key].entity_id]:[];if(!this.draft)return [];return key==='presence'?(this.draft.presence??[]):key==='windows'?this.draft.windows:this.draft.sources[key]?[this.draft.sources[key]]:[];}
 private choose(key:string,c:Candidate){
  const previous=this.selected(key);
  if(this.exteriorDraft){this.exteriorDraft={...this.exteriorDraft,[key]:{entity_id:c.entity_id,adapter:c.adapter,...(c.adapter==='atmo_daily'?{block_from:this.exteriorDraft[key]?.block_from??4}:{})}};}
  else if(this.draft){if(key==='presence'){this.draft={...this.draft,presence:[...new Set([...(this.draft.presence??[]),c.entity_id])]};}else if(key==='windows'){this.draft={...this.draft,windows:[...new Set([...this.draft.windows,c.entity_id])],openings:{...this.draft.openings,[c.entity_id]:this.draft.openings[c.entity_id]??defaultOpening()}};}else {const evolution={...this.draft.evolution};if(key==='voc'&&this.draft.sources.voc!==c.entity_id){const preset=vocPreset(c);if(preset)evolution.voc_threshold=preset;else delete evolution.voc_threshold;}this.draft={...this.draft,evolution,sources:{...this.draft.sources,[key]:c.entity_id}};}}
  if(!multiple.has(key))this.acknowledged=this.acknowledged.filter(id=>!previous.some(p=>id===warningId(key,p)));
  this.proposed=this.proposed.filter(id=>id!==c.entity_id);this.search={...this.search,[key]:''};this.error='';
 }
 private pick(key:string,id:unknown){if(typeof id!=='string'||!id)return;const c=this.discovery?.candidates[key]?.find(x=>x.entity_id===id);if(c)this.choose(key,c);}
 private clear(key:string,id?:string){
  const removed=id??this.selected(key)[0]??'';
  if(this.exteriorDraft){const next={...this.exteriorDraft};delete next[key];this.exteriorDraft=next;}
  else if(this.draft){if(key==='presence'){this.draft={...this.draft,presence:(this.draft.presence??[]).filter(e=>e!==id)};}else if(key==='windows'){const openings={...this.draft.openings};delete openings[id!];this.draft={...this.draft,windows:this.draft.windows.filter(e=>e!==id),openings};}else{const next={...this.draft.sources};delete next[key];const evolution={...this.draft.evolution};if(key==='voc')delete evolution.voc_threshold;this.draft={...this.draft,evolution,sources:next};}}
  this.acknowledged=this.acknowledged.filter(v=>v!==warningId(key,removed));
 }
 private setOpening(id:string,change:Partial<RoomConfig['openings'][string]>){const d=this.draft!;this.draft={...d,openings:{...d.openings,[id]:{...(d.openings[id]??defaultOpening()),...change}}};}
 // Sensors chosen with a warning that the person has not confirmed yet: one confirmation covers them all.
 private pending(){const keys=this.exteriorDraft?[...outdoor]:[...roomConfirmKeys];const out:{id:string;name:string}[]=[];
  for(const key of keys)for(const id of this.selected(key)){const c=this.discovery?.candidates[key]?.find(x=>x.entity_id===id);if(c?.warnings.length&&!this.acknowledged.includes(warningId(key,id)))out.push({id:warningId(key,id),name:c.name});}
  if(this.draft)for(const m of Object.values(this.draft.openings))for(const [field,key] of [['cover_entity','covers'],['auto_entity','shutter_auto'],['override_entity','shutter_override']] as const){const id=m[field],c=this.discovery?.candidates[key]?.find(x=>x.entity_id===id);if(c?.warnings.length&&!this.acknowledged.includes(warningId(key,c.entity_id)))out.push({id:warningId(key,c.entity_id),name:c.name});}
  for(const p of this.serverPending)if(!this.acknowledged.includes(p.id)&&!out.some(o=>o.id===p.id))out.push(p);
  return out;}
 private confirmBlock(){const list=this.pending();if(!list.length)return nothing;
  return html`<div class="notice confirm"><p>${(list.length===1?t('Un capteur est à vérifier (autre pièce, porte d’appareil ou mesure recopiée) : {names}.',{names:list.map(x=>x.name).join(', ')}):t('{n} capteurs sont à vérifier (autre pièce, porte d’appareil ou mesure recopiée) : {names}.',{n:list.length,names:list.map(x=>x.name).join(', ')}))+' '+(this.exteriorDraft?t('Les explications sont plus haut.'):t('Les explications sont aux étapes précédentes.'))}</p><label class="check"><input type="checkbox" .checked=${this.confirmed} @change=${(e:Event)=>{this.confirmed=(e.target as HTMLInputElement).checked;if(this.confirmed)this.error='';}}>${t('J’ai vérifié, je confirme mes choix.')}</label></div>`;}
 private replace(key:string,old:string,id:unknown){
  if(id===''||id===undefined||id===null){this.clear(key,old);return;}  // the picker's cross removes the sensor
  if(typeof id!=='string'||id===old)return;
  const c=this.discovery?.candidates[key]?.find(x=>x.entity_id===id);if(!c)return;
  if(key==='windows'&&this.draft){
   // The replacement keeps the exposure, type and shelter already described for this opening.
   const d=this.draft,openings={...d.openings,[id]:d.openings[old]??defaultOpening()};delete openings[old];
   this.draft={...d,windows:d.windows.map(w=>w===old?id:w),openings};
   this.acknowledged=this.acknowledged.filter(a=>a!==warningId(key,old));this.proposed=this.proposed.filter(p=>p!==old);
  }else if(key==='presence'&&this.draft){this.draft={...this.draft,presence:[...new Set((this.draft.presence??[]).map(e=>e===old?id:e))]};this.acknowledged=this.acknowledged.filter(a=>a!==warningId(key,old));}else this.choose(key,c);
 }
 // « Lumière à piloter »: the same picker, among the colour lights the page offers.
 private lightPicker=(ids:string[],value:string,change:(id:string)=>void)=>this.selector('lights',ids,value,t('Lumière à piloter'),v=>change(typeof v==='string'?v:''));
 private selector(key:string,ids:string[],value:string,label:string,changed:(id:unknown)=>void){
  if(this.pickerTag===null){const name=(id:string)=>this.discovery?.candidates[key]?.find(c=>c.entity_id===id)?.name??String(this.hass?.states?.[id]?.attributes?.friendly_name??id);
   return html`<select aria-label=${label||t('Entité')} ?disabled=${this.busy} @change=${(e:Event)=>changed((e.target as HTMLSelectElement).value)}><option value="" ?selected=${!value}>${t('Aucune')}</option>${ids.map(id=>html`<option value=${id} ?selected=${id===value}>${name(id)}</option>`)}</select>`;}
  if(this.pickerTag==='ha-selector')return html`<ha-selector .hass=${this.hass} .selector=${{entity:{include_entities:ids}}} .value=${live(value)} .required=${false} .label=${label} @value-changed=${(e:CustomEvent)=>changed(e.detail?.value)}></ha-selector>`;
  return html`<ha-entity-picker .hass=${this.hass} .includeEntities=${ids} .value=${live(value)} .required=${false} .label=${label} @value-changed=${(e:CustomEvent)=>changed(e.detail?.value)}></ha-entity-picker>`;
 }
 /** Chauffage : d'abord si la pièce est chauffée ; éteint, le thermostat et ses réglages s'effacent (gardés pour un retour). */
 private heatingStage(){const d=this.draft!,sheet=this.sheetRoom(d.area_id),heated=sheet?sheet.heated:d.heated!==false,
  // « Ma maison » says whether the room is heated (socle 1.27): asked there only.
  head=sheet?listRow({label:t('Pièce chauffée'),sub:t('Dit dans « Ma maison ».'),value:this.saidInSheet(heated?t('Oui'):t('Non'))})
   :listRow({label:t('Pièce chauffée'),value:toggle(t('Pièce chauffée'),heated,on=>this.draft={...this.draft!,heated:on},this.busy)});
  if(!heated)return html`${listSection(t('Chauffage'),[head])}${noteBox(t('Pièce non chauffée'),t('Sa température n’est pas jugée, et une fenêtre ouverte au froid n’y est pas une fenêtre oubliée.'))}`;
  const list=this.heaters(),all=this.discovery?.candidates.heating??[],free=all.filter(c=>!list.some(h=>h.entity_id===c.entity_id)).map(c=>c.entity_id),found=(id:string)=>all.find(c=>c.entity_id===id),vt=this.uses('versatile_thermostat');
  const add=(id:string)=>({entity_id:id,scope:this.looksLikeStove(id)?'house':'room'} as Heater);
  const rows=[head,...list.flatMap((h,i)=>{const c=found(h.entity_id);return [
   listRow({label:t('Chauffage'),sub:c?(c.thermostat&&vt?t('Versatile Thermostat'):measurement(c)):t('Capteur introuvable ou incompatible · choisissez-en un autre'),
    value:this.selector('heating',[h.entity_id,...free],h.entity_id,'',v=>this.setHeaters(typeof v==='string'&&v?list.map((x,j)=>j===i?add(v):x):list.filter((_,j)=>j!==i)))}),
   ];}),
   free.length?listRow({label:t('Ajouter un chauffage'),value:this.selector('heating',free,'','',v=>{if(typeof v==='string'&&v)this.setHeaters([...list,add(v)]);})}):nothing,
   ...(d.sources.heating||d.sources.heating_indicator?this.sensorRows('heating_indicator'):[])];
  return html`${listSection(t('Chauffages'),rows)}
  ${list.some(h=>found(h.entity_id)?.thermostat)&&!vt?noteBox(t('Versatile Thermostat désactivé'),t('Coupé dans Extensions : ce chauffage est lu comme un thermostat ordinaire.')):nothing}`;}
 /** The room's heatings: the one saved by Confort 2.1 when none is listed yet, a stove proposed for the whole house. */
 private heaters():Heater[]{const d=this.draft!;if(d.heaters?.length)return d.heaters;const id=d.sources.heating;return id?[{entity_id:id,scope:this.looksLikeStove(id)?'house':'room'}]:[];}
 private looksLikeStove(id:string){const c=this.discovery?.candidates.heating?.find(x=>x.entity_id===id);return /po[eê]le|stove|insert|chemin[ée]e|granul/i.test(`${c?.name??''} ${id}`);}
 /** The first heating is the one Confort reads (`sources.heating`); the thermostat 3.x followed for its range stays saved with it. */
 private setHeaters(list:Heater[]){const d=this.draft!,ids=list.map(h=>h.entity_id),kept=d.thermostat_plage;
  const main=kept&&ids.includes(kept)?kept:ids[0],sources={...d.sources};if(main)sources.heating=main;else delete sources.heating;
  this.draft={...d,heaters:list,sources,thermostat_plage:kept===undefined?undefined:main??null};}
 /** Who moves the cover. Adaptive Cover Pro, CoverAutomatic and Cover Extender are recognised by themselves and each signal they give is shown;
     any other automation is told by hand. Full width, below the cover's own fields. */
 private sensorRows(key:string){const all=this.discovery?.candidates[key]??[],sel=this.selected(key),free=all.filter(c=>!sel.includes(c.entity_id));
  const order=(xs:Candidate[])=>[...xs.filter(c=>c.local),...xs.filter(c=>!c.local)].map(c=>c.entity_id);
  const rows=sel.map(id=>{const c=all.find(x=>x.entity_id===id);
   return listRow({label:rowLabels[key]??t(labels[key]),sub:c?html`${measurement(c)}${c.warnings.length?html` · <span class="warning" title=${warningText[c.warnings[0]]??t('Source à vérifier.')}>${t('source à vérifier')}</span>`:nothing}`:t('Capteur introuvable ou incompatible · choisissez-en un autre'),
    value:this.selector(key,[id,...order(free)],id,'',v=>this.replace(key,id,v))});});
  if(multiple.has(key)||!sel.length){const mine=free.find(c=>c.local);
   rows.push(listRow({label:sel.length?t('Ajouter'):html`${rowLabels[key]??t(labels[key])}${key==='indoor_temperature'?html` <span class="nk-pill">${t('Obligatoire')}</span>`:nothing}`,name:rowLabels[key]??t(labels[key]),
    value:html`${mine&&!sel.length?html`<button class="link" ?disabled=${this.busy} @click=${()=>this.choose(key,mine)}>${t('Utiliser {name}',{name:mine.name})}</button>`:nothing}${this.selector(key,order(free),'','',v=>this.pick(key,v))}`}));}
  return rows;}
 /** The openings: each its contact (changed in place), then what it is; « Ajouter un ouvrant » from a contact. */
 private windowsTab(){const d=this.draft!,all=this.discovery?.candidates.windows??[],free=all.filter(c=>!d.windows.includes(c.entity_id)).map(c=>c.entity_id);
  return html`${d.windows.length?html`<p class="muted">${t('L’exposition et l’abri disent si la pluie peut entrer. La taille, le vitrage et le volet sont gardés pour les conseils de l’été, dans une prochaine version.')}</p>`:nothing}${d.windows.map(id=>{const c=all.find(x=>x.entity_id===id);
   return listSection(c?.name??id,[listRow({label:t('Contact'),sub:c?measurement(c):undefined,value:this.selector('windows',[id,...free],id,'',v=>this.replace('windows',id,v))}),...this.openingRows(id),
    html`<button type="button" class="nk-row nk-row-go danger-row" ?disabled=${this.busy} @click=${()=>this.clear('windows',id)}><span class="nk-row-lab">${t('Retirer cet ouvrant')}</span></button>`],
    {help:html`<p>${t('L’exposition dit si le vent pousse la pluie vers la fenêtre, et, plus tard, quand le soleil y arrive.')}</p>`});})}
  ${listSection(d.windows.length?'':t('Fenêtres et portes'),[listRow({label:t('Ajouter un ouvrant'),sub:t('Le contact de la porte ou de la fenêtre.'),value:this.selector('windows',free,'','',v=>this.pick('windows',v))}),
   d.windows.length?nothing:listRow({label:t('Pas de contact ici, c’est voulu'),sub:t('Hestia-FB ne le proposera plus.'),value:toggle(t('Pas de contact ici, c’est voulu'),d.windows_unmeasured===true,on=>this.draft={...this.draft!,windows_unmeasured:on})})])}`;}
 /** One opening in rows (CAHIER-HUB.md § 5.3): where it faces, what it is, its size, its shutter; the rest in « Pour aller plus loin ». */
 private openingRows(id:string){const m=this.draft!.openings[id]??defaultOpening(),found=m.shutter==='connected'&&m.cover_entity?this.discovery?.drivers?.[m.cover_entity]:undefined,driver=found&&this.uses(found.driver??'adaptive_cover_pro')?found:undefined;
  const select=(label:string,value:string|undefined,options:[string,string][],set:(v:string)=>void)=>html`<select aria-label=${label} @change=${(e:Event)=>set((e.target as HTMLSelectElement).value)}>${options.map(([v,l])=>html`<option value=${v} ?selected=${(value??'')===v}>${l}</option>`)}</select>`;
  const metres=(key:'width'|'height'|'overhang_depth'|'overhang_gap',label:string,placeholder:string)=>html`<input type="number" aria-label=${label} min="0" max="20" step="0.05" placeholder=${placeholder} .value=${m[key]===undefined?'':String(m[key])} @input=${(e:Event)=>{const v=(e.target as HTMLInputElement).value;this.setOpening(id,{[key]:v===''?undefined:Number(v)});}}>`;
  const pick=(key:'cover_entity'|'auto_entity'|'override_entity',kind:string)=>{const all=this.discovery?.candidates[kind]??[],value=m[key]??'';
   return this.selector(kind,[...new Set([...(value?[value]:[]),...all.map(c=>c.entity_id)])],value,'',next=>{if(typeof next==='string'){this.acknowledged=this.acknowledged.filter(a=>a!==warningId(kind,value));this.confirmed=false;this.setOpening(id,{...(m.shutter?{}:{shutter:'connected' as const}),[key]:next||undefined});}});};
  const [w,h]=ordinarySize(m.kind),size=(n:number)=>String(n).replace('.',','),sig=driver?.signals;
  const signal=(label:string,x:{name:string;on:boolean}|null|undefined,on:string,off:string)=>x?html`<li><b>${label}</b> · ${x.on?on:off}</li>`:nothing;
  const known=(m.overhang_depth!=null?1:0)+(m.obstacle!=null?1:0)+(m.azimuth!=null?1:0);
  // « Ma maison » 1.28 (home_sheet.placed): the bearing of the window's side when the sheet gives one, its side when the room has only one.
  const facades=this.sheetRoom(this.draft!.area_id)?.facades??[],side=m.exposure??(m.azimuth!=null?exposures[Math.round(m.azimuth/45)%8][0]:null),
   onlySide=!side&&facades.length===1?facades[0]:undefined,facade=onlySide??facades.find(f=>f.side===side),sheetAngle=facade?.azimuth,
   exposureSub=onlySide?t('Vide : {side} d’après « Ma maison ».',{side:t(exposures.find(([v])=>v===onlySide.side)?.[1]??onlySide.side)}):sheetAngle!=null?t('{n}° d’après « Ma maison ».',{n:sheetAngle}):side&&facades.length&&!facade?t('« Ma maison » ne compte pas ce côté pour cette pièce.'):undefined;
  // « Votre maison » (HABITUDES-FOYER.md § 3 bis): the window takes the house's glazing and shutter until it sets its own.
  const house=this.foyer(),houseShutter=house.volet??'none',houseGlazing=this.sheet().vitrage??house.vitrage??'double',shutter=m.shutter??houseShutter;
  const like=(own:boolean,reset:()=>void)=>own?html`${t('Propre à cet ouvrant')} · <button type="button" class="nk-reset-s" @click=${reset}>${t('Comme la maison')}</button>`:t('Comme la maison');
  return [listRow({label:t('Exposition'),sub:exposureSub,value:select(t('Exposition'),m.exposure??'',[['',t('Je ne sais pas')],...exposures.map(([v,l])=>[v,t(l)] as [string,string])],v=>this.setOpening(id,{exposure:v||null}))}),
   listRow({label:t('Type'),value:select(t('Type'),m.kind,kinds.map(([v,l])=>[v,t(l)] as [string,string]),v=>this.setOpening(id,{kind:v}))}),
   listRow({label:t('Taille'),sub:m.width!=null||m.height!=null?undefined:driver?.width!=null?t('Reprise de {name}.',{name:driver.name}):t('Vide : environ {w} × {h} m.',{w:size(w),h:size(h)}),
    value:html`${metres('width',t('Largeur (m)'),size(driver?.width??w))}<span class="nk-unit">×</span>${metres('height',t('Hauteur (m)'),size(driver?.height??h))}<span class="nk-unit">m</span>`}),
   listRow({label:t('Abritée par une avancée ou un balcon'),value:toggle(t('Abritée par une avancée ou un balcon'),m.sheltered,on=>this.setOpening(id,{sheltered:on}))}),
   listRow({label:t('Vitrage'),sub:like(!!m.glazing&&m.glazing!==houseGlazing,()=>this.setOpening(id,{glazing:undefined})),value:segmented(t('Vitrage'),[['simple',t('Simple')],['double',t('Double')],['triple',t('Triple')]],m.glazing??houseGlazing,v=>this.setOpening(id,{glazing:v===houseGlazing?undefined:v}))}),
   listRow({label:t('Volet'),sub:like(m.shutter!==undefined&&m.shutter!==houseShutter,()=>this.setOpening(id,{shutter:undefined,cover_entity:undefined,auto_entity:undefined,override_entity:undefined,shutter_habit:undefined})),
    value:segmented(t('Volet'),[['none',t('Aucun')],['manual',t('À la main')],['connected',t('Motorisé')]],shutter,v=>this.setOpening(id,{shutter:v===houseShutter&&v!=='connected'?undefined:v,cover_entity:undefined,auto_entity:undefined,override_entity:undefined,shutter_habit:undefined}))}),
   shutter==='connected'?listRow({label:driver?html`${t('Volet motorisé')} ${helpTip(t('Piloté par {name}',{name:driver.name}),html`<p>${t('Ces signaux sont lus tout seuls, rien à renseigner :')}</p><ul>${signal(t('Intégration'),sig?.enabled,t('activée'),t('désactivée : elle ne pilote rien'))}${signal(t('Pilotage automatique'),sig?.auto,t('activé'),t('coupé'))}${signal(t('Suivi du soleil'),sig?.tracking,t('activé'),t('coupé'))}${signal(t('Mode climat'),sig?.climate,t('activé'),t('coupé : il ne ferme pas contre la chaleur'))}${signal(t('Détection de la reprise à la main'),sig?.detection,t('activée'),t('coupée : un volet bougé à la main ne sera pas reconnu'))}</ul>`)}`:t('Volet motorisé'),
    sub:driver?t('Piloté par {name} : aucun geste demandé.',{name:driver.name}):t('Sa position est lue dans Home Assistant.'),value:pick('cover_entity','covers')}):nothing,
   moreRow(t('Pour aller plus loin'),t('{n} sur {total}',{n:known,total:3}),[
    listRow({label:html`${t('Avancée au-dessus')} ${helpTip(t('Avancée au-dessus'),html`${overhangSketch()}<p>${t('Un débord de toit, un balcon de l’étage, une casquette en béton. A : du mur jusqu’au bord, à l’horizontale. B : du dessous de l’avancée jusqu’au haut de la fenêtre. À 10 cm près suffit.')}</p>`)}`,sub:t('A : du mur au bord. B : du dessous au haut de la fenêtre.'),
     value:html`<span class="nk-unit">A</span>${metres('overhang_depth',t('Profondeur (m)'),'0,60')}<span class="nk-unit">B</span>${metres('overhang_gap',t('Écart (m)'),'0,30')}<span class="nk-unit">m</span>`}),
    listRow({label:html`${t('Obstacle en face')} ${helpTip(t('Obstacle en face'),html`<p>${t('Une maison voisine, un mur, un grand arbre persistant qui cache le soleil bas. Un peu : le soleil d’hiver du matin et du soir. Beaucoup : tout le soleil d’hiver. Presque tout : aussi le soleil bas du printemps et de l’automne. Le soleil haut de l’été passe au-dessus.')}</p>`)}`,sub:t('Ce qui cache le soleil devant la fenêtre.'),
     value:segmented(t('Obstacle en face'),[['',t('Aucun')],['low',t('Un peu')],['medium',t('Beaucoup')],['high',t('Presque tout')]],m.obstacle??'',v=>this.setOpening(id,{obstacle:v===''?undefined:v as OpeningMeta['obstacle']}))}),
    sheetAngle!=null?listRow({label:t('Angle précis'),sub:t('Dit dans « Ma maison ».'),value:this.saidInSheet(sheetAngle+'°')}):listRow({label:t('Angle précis'),sub:t('Nord 0, est 90, sud 180, ouest 270.'),value:html`<input type="number" aria-label=${t('Angle précis')} min="0" max="359" step="1" .value=${m.azimuth!=null?String(m.azimuth):''} @input=${(e:Event)=>{const raw=(e.target as HTMLInputElement).value;this.setOpening(id,{azimuth:raw===''?null:Number(raw)});}}><span class="nk-unit">°</span>`}),
    ...(m.shutter==='connected'&&!driver?[listRow({label:t('Interrupteur du pilotage automatique'),sub:t('Si une automatisation ouvre et ferme ce volet.'),value:pick('auto_entity','shutter_auto')}),listRow({label:t('Capteur « repris à la main »'),value:pick('override_entity','shutter_override')})]:[])])];}
 private go(stage:number){this.stage=stage;this.guideAt=null;if(this.workspaceKey)this.path(this.workspaceKey+'/'+(roomSections.find(x=>x.stage===stage)?.path??'recapitulatif'));this.error='';this.saved='';this.updateComplete.then(()=>{this.renderRoot.querySelector<HTMLElement>('h1')?.focus();});}
 /** What must be right before going on or saving; '' when it is. */
 private problem(all=false){const d=this.draft!;
  if((all||this.stage===0)&&!d.sources.indoor_temperature)return t('Choisissez la température de la pièce pour continuer. C’est la seule mesure obligatoire.');
  if(all||this.stage===4){if(!d.name.trim())return t('Donnez un nom à la pièce.');}
  return '';}
 private next(){const problem=this.problem();if(problem){this.error=problem;return;}this.go(roomOrder[roomOrder.indexOf(this.stage)+1]??5);}
 /** « Enregistrer » from any step of a room that exists: a sensor still to confirm leads to the summary, where it is. */
 private saveRoom(){const problem=this.problem(true);if(problem){this.error=problem;return;}
  if(this.pending().length&&!this.confirmed){this.go(5);this.error=t('Vérifiez les capteurs signalés, puis cochez « J’ai vérifié, je confirme mes choix » pour enregistrer.');return;}
  void this.save();}
 private async save(){
  const config=this.exteriorDraft?{sources:this.exteriorDraft,weather:this.weatherEntry}:this.draft;if(!config)return;
  const workspace=this.workspaceGeneration,entryId=this.entryId,isHome=!!this.exteriorDraft,revision=this.revision;this.busy=true;this.error='';
  // From the guide opened on a room's tabs, back to them; from anywhere else, back to the overview.
  const guide=this.guideAt!==null&&this.guideFrom!=='room';
  try{const validated=await this.ws<{warnings:{key:string;entity_id:string}[]}>({type:'hestia_comfort/validate_config',config,home:isHome});if(workspace!==this.workspaceGeneration)return;const missing=validated.warnings.map(w=>warningId(w.key,w.entity_id)).filter(id=>!this.acknowledged.includes(id));
   if(missing.length&&!this.confirmed){this.serverPending=validated.warnings.filter(w=>missing.includes(warningId(w.key,w.entity_id))).map(w=>({id:warningId(w.key,w.entity_id),name:String(this.hass?.states?.[w.entity_id]?.attributes?.friendly_name??w.entity_id)}));if(!isHome&&this.guideAt===null&&this.stage!==5)this.go(5);this.error=t('Cochez « J’ai vérifié, je confirme mes choix » juste au-dessus pour enregistrer.');return;}
   this.acknowledged=[...new Set([...this.acknowledged,...missing])];this.serverPending=[];
   const before=new Set(this.snapshot?.rooms.map(r=>r.entry_id));const wasRoom=!isHome;const edited=entryId;
   this.snapshot=await this.ws<Snapshot>({type:'hestia_comfort/save_config',config,home:isHome,revision,...(entryId?{entry_id:entryId}:{}),acknowledged:this.acknowledged});
   if(workspace!==this.workspaceGeneration)return;
   this.guideAt=null;
   // A room saved stays on screen, on the same tab and at the same place: no other page in between, nothing reloaded.
   const kept=wasRoom&&edited?this.snapshot.rooms.find(r=>r.entry_id===edited):undefined;
   if(kept&&!guide){const config=editable(kept.config);this.drafts.delete(this.workspaceKey);this.draft=config;this.original=JSON.stringify(config);this.acknowledged=[...(config.acknowledged??[])];this.revision=this.snapshot.revision;this.saved=t('Enregistré');this.settleAfterSave(kept.entry_id);return;}
   this.drafts.delete(this.workspaceKey);this.workspaceKey='';this.path('');this.draft=undefined;this.exteriorDraft=undefined;this.discovery=undefined;this.entryId=undefined;
   if(guide&&edited){this.saved=t('« {name} » est enregistrée.',{name:kept?.title??''});return;}
   if(wasRoom&&edited){const tab=roomSections.find(x=>x.stage===this.stage)?.path??'mesures';await this.openRoom(edited,tab);this.saved=t('Enregistré');return;}
   if(wasRoom){this.preview=this.snapshot.rooms.find(r=>!before.has(r.entry_id))?.entry_id;this.previewEdited=false;if(this.preview)this.path('apercu/'+this.preview);}
   if(isHome){await this.editExterior();this.saved=t('Enregistré');}}
  catch(e){this.error=this.message(e);}finally{this.busy=false;}
 }
 private floorName(){const d=this.draft!;const id=d.area_id?this.snapshot?.areas.find(a=>a.area_id===d.area_id)?.floor_id:d.floor_id;return this.snapshot?.floors?.find(f=>f.floor_id===id)?.name??t('Non renseigné');}
 /** « La pièce » (CAHIER-HUB.md § 5.3): its name and place, the rooms it shares its air with, what differs from the house, how it is built. */
 /** « La pièce », its first lists: its name and place, the rooms it shares its air with. The tab and the guide. */
 private roomPlace(){const d=this.draft!,used=new Set(this.snapshot!.rooms.filter(r=>r.entry_id!==this.entryId).map(r=>r.config.area_id));
  const sheet=this.sheetRoom(d.area_id),known=(r:{config:RoomConfig})=>!!this.sheetRoom(r.config.area_id);
  // « Ma maison » says which rooms open onto each other (socle 1.27): asked there only. Confort's own toggle stays for a
  // room the sheet does not know (no Home Assistant room).
  const others=this.snapshot!.rooms.filter(r=>r.entry_id!==this.entryId&&!(sheet&&known(r))),open=d.open_to??[],theirs=(r:{config:RoomConfig})=>!!this.entryId&&(r.config.open_to??[]).includes(this.entryId);
  const spaced=sheet?this.snapshot!.rooms.filter(r=>r.entry_id!==this.entryId&&this.sheetRoom(r.config.area_id)?.space===sheet.space):[];
  return html`${listSection(t('La pièce'),[listRow({label:t('Nom'),value:html`<input type="text" aria-label=${t('Nom')} maxlength="100" .value=${d.name} @input=${(e:Event)=>this.draft={...this.draft!,name:(e.target as HTMLInputElement).value}}>`}),
   listRow({label:t('Pièce Home Assistant'),sub:d.area_id?undefined:t('Rattachée, ses capteurs sont proposés en premier.'),value:html`<select aria-label=${t('Pièce Home Assistant')} @change=${(e:Event)=>this.changeArea((e.target as HTMLSelectElement).value)}><option value="" ?selected=${!d.area_id}>${t('Aucune (pièce libre)')}</option>${this.snapshot!.areas.filter(a=>!a.outdoor&&(!used.has(a.area_id)||a.area_id===d.area_id)).map(a=>html`<option value=${a.area_id} ?selected=${a.area_id===d.area_id}>${a.name}</option>`)}</select>`}),
   d.area_id?listRow({label:t('Étage'),sub:t('Repris de Home Assistant.'),value:this.floorName()})
    :listRow({label:t('Étage'),value:html`<select aria-label=${t('Étage')} @change=${(e:Event)=>this.draft={...this.draft!,floor_id:(e.target as HTMLSelectElement).value||null}}><option value="" ?selected=${!this.snapshot?.floors?.some(f=>f.floor_id===d.floor_id)}>${t('Non renseigné')}</option>${(this.snapshot?.floors??[]).map(f=>html`<option value=${f.floor_id} ?selected=${d.floor_id===f.floor_id}>${f.name}</option>`)}</select>`}),this.roomUse()])}
  ${others.length||sheet?listSection(t('Même air'),[...(sheet?[listRow({label:t('Pièces ouvertes sur celle-ci'),sub:t('Dit dans « Ma maison ».'),value:this.saidInSheet(spaced.length?spaced.map(r=>r.title).join(', '):t('Aucune'))})]:[]),
   ...others.map(r=>listRow({label:r.title,sub:theirs(r)?t('Déclaré depuis cette pièce'):undefined,value:toggle(r.title,open.includes(r.entry_id)||theirs(r),on=>this.draft={...this.draft!,open_to:on?[...open,r.entry_id]:open.filter(x=>x!==r.entry_id)},theirs(r))}))],
   {help:html`<p>${t('Les pièces sans mur ni porte entre elles, comme un salon ouvert sur sa cuisine : leurs fenêtres comptent pour les deux, et le même air ne reçoit jamais deux gestes contraires.')}</p>`}):nothing}`;}
 private preferences(){const d=this.draft!;
  return html`${this.roomPlace()}
  ${listSection('',[roomFoyer({house:this.foyer(),room:d.foyer??{},busy:this.busy,change:next=>{this.draft={...this.draft!,foyer:next};}})])}
  ${this.entryId?listSection('',[html`<button type="button" class="nk-row nk-row-go" ?disabled=${this.busy} @click=${()=>this.refreshCandidates()}><span class="nk-row-lab">${t('Rechercher à nouveau les capteurs')}</span></button>`]):nothing}
  ${this.removeBlock()}`;}
 /** What the room is for: a bedroom has its nights noted and is judged asleep, a kitchen's smoke is cooking. Read in its name until it is said. */
 private roomUse(){const r=this.draft!.room??{},label=t('Usage');
  const set=(v:string)=>{const room={...this.draft!.room};if(v)room.uses=v;else delete room.uses;this.draft={...this.draft!,room};};
  return listRow({label,sub:t('Une chambre a ses nuits notées ; une cuisine, ses fumées reconnues.'),value:html`<select aria-label=${label} @change=${(e:Event)=>set((e.target as HTMLSelectElement).value)}><option value="" ?selected=${!r.uses}>${t('D’après son nom')}</option>${([['bedroom',t('Chambre')],['living',t('Séjour')],['kitchen',t('Cuisine')],['bathroom',t('Salle de bain')],['office',t('Bureau')],['other',t('Autre')]] as const).map(([v,l])=>html`<option value=${v} ?selected=${r.uses===v}>${l}</option>`)}</select>`});}
 /** « Équipements »: the VMC, the purifier, and what loads the air: a kitchen's fumes and a shower's steam are not advised alike. */
 private equipmentTab(){const d=this.draft!,mine=d.equipment??[],mode=d.ventilation_mode??'on_demand';
  const item=(key:string,label:string,sub:string)=>listRow({label,sub,value:toggle(label,mine.includes(key),on=>{this.draft={...this.draft!,equipment:on?[...mine,key]:mine.filter(x=>x!==key)};})});
  const running=listRow({label:t('Fonctionnement'),sub:mode==='continuous'?t('Une VMC classique : la petite vitesse ne s’arrête jamais, seul le turbo va et vient.'):t('Un extracteur : il tourne quand il aide, jamais la nuit.'),
   value:segmented(t('Fonctionnement'),[['continuous',t('En continu')],['on_demand',t('À la demande')]],mode,v=>{this.draft={...this.draft!,ventilation_mode:v};})});
  return html`${listSection(t('VMC'),[...this.sensorRows('ventilation'),...(d.sources.ventilation?[running,...this.sensorRows('ventilation_boost')]:[])])}
  ${listSection(t('Purificateur'),this.sensorRows('purifier'))}
  ${listSection(t('Ce qui change l’air de la pièce'),[item('hob',t('Plaque de cuisson'),t('Ses fumées sont dites « cuisson ».')),item('oven',t('Four'),t('Ses fumées sont dites « cuisson ».')),
   item('hood',t('Hotte'),t('Conseillée d’abord quand la cuisine fume.')),item('shower',t('Douche ou baignoire'),t('Sa buée lance la vitesse rapide de la VMC dans « VMC conseillée ».'))])}`;}
 private summary(){const d=this.draft!,home=this.snapshot!.home;const name=(key:string,id?:string)=>id?this.discovery?.candidates[key]?.find(v=>v.entity_id===id)?.name??id:'';
  const metas=d.windows.map(id=>d.openings[id]??defaultOpening());const counts=new Map<string,number>();for(const m of metas)if(m.exposure)counts.set(m.exposure,(counts.get(m.exposure)??0)+1);
  const expo=[...counts].map(([e,n])=>n+' '+t(exposures.find(x=>x[0]===e)![1]).toLowerCase()).join(', ');const unknown=metas.filter(m=>!m.exposure).length,sheltered=metas.filter(m=>m.sheltered).length;
  const measures=[name('indoor_temperature',d.sources.indoor_temperature),name('indoor_humidity',d.sources.indoor_humidity)].filter(Boolean).join(' · ');
  return html`${frame(t('Récapitulatif'),html`<dl class="summary compact"><dt>${t(stages[0])}</dt><dd>${measures||'—'}</dd>
   <dt>${t(stages[1])}</dt><dd>${d.windows.length?html`${d.windows.length>1?t('{n} ouvrants',{n:d.windows.length}):t('{n} ouvrant',{n:d.windows.length})}${sheltered?' · '+(sheltered>1?t('{n} abrités',{n:sheltered}):t('{n} abrité',{n:sheltered})):''}${expo?' · '+expo:''}${unknown?' · '+t('{n} sans exposition',{n:unknown}):''}<details><summary>${t('Voir la liste')}</summary>${d.windows.map(id=>html`<div>${name('windows',id)}</div>`)}</details>`:t('Aucun')}</dd>
   <dt>${t(stages[2])}</dt><dd>${['co2','pm25','voc','purifier','ventilation','ventilation_boost'].map(k=>name(k,d.sources[k])).filter(Boolean).join(' · ')||t('Air non mesuré')}${d.presence?.length?' · '+(d.presence.length>1?t('{n} capteurs de présence',{n:d.presence.length}):t('{n} capteur de présence',{n:d.presence.length})):''}</dd><dt>${t(stages[3])}</dt><dd>${name('heating',d.sources.heating)||t('Non suivi')}</dd>
   <dt>${t(stages[4])}</dt><dd>${d.name} · ${d.area_id?t('rattachée à « {name} »',{name:this.areaName(d.area_id)}):t('pièce libre')} · ${t('étage : {floor}',{floor:this.floorName()})}${d.heated===false?' · '+t('non chauffée'):''}${d.equipment?.includes('shower')?' · '+t('douche'):''}</dd>
   <dt>${t('Extérieur')}</dt><dd>${home.configured?exteriorSummary(home.sources):t('À configurer depuis Mon logement')}</dd></dl>`)}
   ${this.confirmBlock()}`;}
 private errorBlock(){return this.error?html`<p class="notice error" role="alert">${this.error}</p>`:nothing;}
 /** What changed in the room since it was opened: one per setting changed, for the save bar. */
 private changes(){if(!this.draft||!this.original)return 0;const before=JSON.parse(this.original) as Record<string,unknown>,now=this.draft as unknown as Record<string,unknown>;
  return [...new Set([...Object.keys(before),...Object.keys(now)])].filter(k=>JSON.stringify(before[k])!==JSON.stringify(now[k])).length;}
 /** Under the room's name: what it measures now, whether something is to set. */
 private roomChips(){const all=this.discovery?.candidates??{},todo=(this.health?.todo??[]).some(l=>l.target?.kind==='room'&&l.target.entry_id===this.entryId);
  const now=['indoor_temperature','indoor_humidity','co2','voc'].flatMap(k=>{const c=all[k]?.find(x=>x.entity_id===this.selected(k)[0]);return c?.available?[measurement(c)]:[];});
  return html`<div class="room-chips">${now.map(m=>html`<span class="room-m">${m}</span>`)}${this.health?html`<span class=${'nk-pill '+(todo?'todo':'ok')}>${todo?t('À régler'):t('Rien à faire')}</span>`:nothing}</div>`;}
 /** « Mesures »: the sensors, what makes the comfort level (the same limits everywhere, nothing to set), the humidity's mark. */
 private measuresTab(){const st=this.draft!.settings,label=t('Humidité au-dessus de');
  return html`${listSection(t('Capteurs'),['indoor_temperature','indoor_humidity','co2','pm25','voc','presence'].flatMap(key=>this.sensorRows(key)))}
  ${listSection(t('Le niveau de confort'),[
   listRow({label:t('Température'),sub:t('Confortable entre 20 et 26 °C ; entre 17 et 24 °C dans une chambre qui dort. Une pièce non chauffée n’est pas jugée.')}),
   listRow({label:t('CO₂'),sub:t('Confortable sous 1 000 ppm, inconfortable dès 1 500, très inconfortable dès 2 000.')}),
   listRow({label:t('Particules fines'),sub:t('Confortable sous 15 µg/m³, inconfortable dès 35, très inconfortable dès 75, si cela dure 20 minutes, ou 4 minutes sur 10 dès 100.')}),
   listRow({label:t('COV'),sub:t('Au pire « acceptable », quand l’indice dépasse nettement l’habitude de la pièce.')})],
   {help:html`<p>${t('Le niveau de la pièce est le pire des deux : la température ou l’air. Les limites sont les mêmes partout, il n’y a rien à régler.')}</p><p>${t('CO₂ : repères du HCSP. Particules fines : 15 µg/m³, la moyenne sur 24 h recommandée par l’OMS.')}</p>
   <p><a href=${thresholdSources.co2} target="_blank" rel="noopener noreferrer">HCSP</a> · <a href=${thresholdSources.pm25} target="_blank" rel="noopener noreferrer">OMS</a></p>`})}
  ${this.selected('indoor_humidity').length?listSection(t('Repères'),[listRow({label,value:numberField({label,value:st.humidity_high,unit:'%',dflt:60,step:1,set:v=>this.draft={...this.draft!,settings:{...this.draft!.settings,humidity_high:v??60}}})})],
   {help:html`<p>${t('L’ADEME conseille 40 à 60 %. L’humidité compte peu : « acceptable » au pire, si elle reste deux heures au-dessus de 70 % ou sous 30 %.')}</p><p><a href=${thresholdSources.humidity} target="_blank" rel="noopener noreferrer">ADEME</a></p>`}):nothing}`;}
 private wizard(){const d=this.draft!,creating=!this.entryId,at=roomOrder.indexOf(this.stage);
  const tabs=creating?createSections:roomSections.filter(x=>x.stage!==7||this.lights().mode==='rooms');
  const content=this.stage===0?this.measuresTab()
   :this.stage===1?this.windowsTab()
   :this.stage===2?this.equipmentTab()
   :this.stage===3?this.heatingStage():this.stage===4?this.preferences()
   :this.stage===7?this.notifications():this.summary();
  return html`${pageHead({back:{label:t('Pièces'),onClick:()=>this.cancel()},title:d.name?d.name:t('Nouvelle pièce'),
   actions:[{label:creating?t('Suivre le guide'):t('Ouvrir le guide'),onClick:()=>this.guideOnDraft(),disabled:this.busy}]})}
  ${creating?html`<p class="room-step">${t('Nouvelle pièce · étape {n} sur {total}',{n:at+1,total:roomOrder.length})}</p>`:this.roomChips()}
  ${tabBar(t('Réglages de la pièce'),tabs.map(x=>({label:t(x.label),current:x.stage===this.stage,onClick:()=>this.go(x.stage)})),this.busy)}
  ${content}${this.errorBlock()}
  ${creating?stepFooter({previous:at>0?{label:t('Étape précédente'),onClick:()=>this.go(roomOrder[at-1]),disabled:this.busy}:undefined,
   next:this.stage!==5?{label:t('Continuer'),onClick:()=>this.next(),disabled:this.busy}:undefined,save:this.stage===5?{label:t('Créer la pièce'),onClick:()=>void this.save(),disabled:this.busy}:undefined})
   :saveBar({count:this.changes(),busy:this.busy,cancel:()=>{this.draft=JSON.parse(this.original);this.error='';},save:()=>this.saveRoom(),done:this.saved===t('Enregistré')?this.saved:undefined})}`;}
 // ---- The installation guide (guide.ts): the drafts of the settings, one question a screen, saved at the end ----
 /** The overview's way in: the house's guide, then one line per room, then a room to add. */
 private guideRows(){const rooms=this.snapshot?.rooms??[];
  return listSection(t('Guide d’installation'),[listRow({name:t('Le guide de la maison'),label:t('Le guide de la maison'),sub:t('Le dehors, la maison, le sommeil, qui prévenir, la lumière : une question à la fois.'),go:()=>void this.openHouseGuide()}),
   ...rooms.map(r=>listRow({name:t('Le guide de « {name} »',{name:r.title}),label:t('Le guide de « {name} »',{name:r.title}),sub:t('Tous les réglages de la pièce, une question à la fois.'),go:()=>void this.openRoomGuide(r.entry_id)})),
   listRow({name:t('Ajouter une pièce avec le guide'),label:t('Ajouter une pièce avec le guide'),go:()=>{this.adding=true;this.addingGuide=true;this.path('pieces');}})],
   {help:html`<p>${t('Le guide passe par les réglages un par un, avec la raison de chacun. Rien n’est enregistré avant sa dernière étape. Les réglages restent là, inchangés.')}</p>`});}
 /** The house's guide: the outside's draft (as in Extensions) and the household's settings, all sent at the end. */
 private async openHouseGuide(route=true){
  if(route){this.remember();this.workspaceKey='';this.draft=undefined;this.exteriorDraft=undefined;}
  await this.editExterior(false);if(!this.exteriorDraft||!this.snapshot)return;
  const home=this.snapshot.home;this.houseDraft={foyer:structuredClone(home.foyer??{}),notify:[...(home.notify??[])],lights:structuredClone(home.lights??noLights())};this.houseOriginal=JSON.stringify(this.houseDraft);
  this.workspaceKey='guide';this.guideKind='house';this.guideFrom='home';this.guideAt='welcome';this.confirmed=false;if(route)this.path('guide');this.focusTop();
 }
 /** A room's guide: the draft being changed if it is this room's, else the saved room. */
 private async openRoomGuide(entry_id:string){const room=this.snapshot?.rooms.find(r=>r.entry_id===entry_id);if(!room)return;
  this.remember();const cached=this.drafts.get(entry_id);
  if(cached?.draft){Object.assign(this,cached);}else{this.workspaceKey='';await this.editRoom(room,false);if(!this.draft||this.entryId!==entry_id)return;}
  this.exteriorDraft=undefined;this.houseDraft=undefined;this.workspaceKey=entry_id;this.guideKind='room';this.guideFrom='home';this.guideAt='welcome';this.path(entry_id+'/guide');this.focusTop();
 }
 /** From a room's tabs: the guide on the same draft; leaving it comes back to the tabs, the changes kept. */
 private guideOnDraft(){this.guideKind='room';this.guideFrom='room';this.guideAt='welcome';this.error='';this.saved='';this.path((this.workspaceKey||'nouvelle')+'/guide');this.focusTop();}
 private focusTop(){void this.updateComplete.then(()=>{this.renderRoot.querySelector<HTMLElement>('h1')?.focus();});}
 private guideGo(key:string){this.guideAt=key;this.error='';this.saved='';this.focusTop();}
 private guideSkip(screen:GuideScreen){this.guideGo(nextScreen(this.guideState(),screen.key,1));}
 private guideDirty(){return this.guideKind==='house'?this.exteriorChanges()>0||JSON.stringify(this.houseDraft)!==this.houseOriginal:!this.entryId||this.changes()>0;}
 private leaveGuide(){
  if(this.guideKind==='room'&&this.guideFrom==='room'){this.go(this.stage);return;}
  if(this.guideDirty()){this.confirmDiscard=true;return;}
  this.closeGuide();
 }
 private closeGuide(to=''){this.drafts.delete(this.workspaceKey);this.workspaceKey='';this.guideAt=null;this.houseDraft=undefined;this.confirmDiscard=false;
  this.draft=undefined;this.exteriorDraft=undefined;this.discovery=undefined;this.entryId=undefined;this.error='';this.acknowledged=[];this.proposed=[];this.path(to);}
 /** The house as the guide shows it: its draft, changed here, never saved before the end. */
 private houseContext():HabitsContext{const f=this.houseDraft?.foyer??this.foyer();
  return {...this.habitsContext(f),foyer:f,change:next=>{if(this.houseDraft)this.houseDraft={...this.houseDraft,foyer:next};}};}
 private guideState():GuideState{
  if(this.guideKind==='house'){const h=this.houseDraft!;
   return {kind:'house',foyer:this.sheet().vitrage?{...h.foyer,vitrage:this.sheet().vitrage}:h.foyer,lights:h.lights,notify:h.notify,phones:!!this.snapshot?.home.notify_choices?.length,outside:!!this.weatherEntry||!!this.exteriorDraft?.outdoor_temperature,
    lightsFound:Object.keys(this.hass?.states??{}).some(id=>id.startsWith('light.'))};}
  const l=this.lights(),id=this.entryId;
  return {kind:'room',room:this.draft!,candidates:this.discovery?.candidates??{},ownLight:l.mode==='rooms'&&!!id,lightSet:!!id&&!!l.rooms[id]};
 }
 private guidePage(){const s=this.guideState(),list=guideScreens(s),screen=list.find(x=>x.key===this.guideAt)??list[0],house=s.kind==='house';
  return html`${pageHead({back:{label:!house&&this.guideFrom==='room'?t('Réglages de la pièce'):t('Quitter le guide'),onClick:()=>this.leaveGuide()},
   title:house?t('Votre maison'):this.draft!.name||t('Nouvelle pièce'),subtitle:t('Guide d’installation')})}
  ${guideFrame({state:s,at:screen.key,busy:this.busy,body:html`${this.guideBody(s,screen)}${this.errorBlock()}`,saveLabel:house||this.entryId?t('Enregistrer'):t('Créer la pièce'),
   go:k=>this.guideGo(k),save:()=>void (house?this.saveHouseGuide():this.saveRoomGuide()),skip:()=>this.guideSkip(screen)})}`;
 }
 private guideBody(s:GuideState,screen:GuideScreen):unknown{
  const [title,why]=askOf(screen.topic),head=(a=title,b=why)=>html`<h2 class="hb-title">${a}</h2><p class="muted">${b}</p>`;
  const sensors=(keys:string[])=>listSection(t('Capteurs'),keys.flatMap(k=>this.sensorRows(k)));
  switch(screen.topic){
   case 'welcome':return welcome({state:s,busy:this.busy,go:k=>this.guideGo(k),
    title:s.kind==='house'?t('Installons votre maison'):this.entryId?t('Le guide de « {name} »',{name:this.draft!.name}):t('Installons cette pièce'),
    intro:s.kind==='house'?t('Ce qui vaut pour toutes les pièces. Chaque pièce a ensuite son propre guide.'):this.entryId?'':t('Hestia-FB a déjà proposé ce qu’il a trouvé dans Home Assistant : vérifiez, corrigez, passez.')});
   // The house
   case 'outside':return html`${head()}${this.outdoorSection()}`;
   case 'house':{const ctx=this.houseContext();return html`${head()}${houseSection({...ctx,uses:this.houseUses(ctx.foyer)})}`;}
   case 'sleep':{const ctx=this.houseContext();return html`${head()}${sleepSection({foyer:ctx.foyer,busy:this.busy,change:ctx.change},ctx)}${listSection('',[weekdaysRow(ctx)])}`;}
   case 'notify':{const h=this.houseDraft!;return html`${head()}${notifySection({choices:this.snapshot?.home.notify_choices??[],targets:h.notify,busy:this.busy,change:notify=>{this.houseDraft={...this.houseDraft!,notify};}})}`;}
   case 'lights':{const l=this.houseDraft!.lights,set=(next:Lights)=>{this.houseDraft={...this.houseDraft!,lights:next};};
    return html`${head()}${listSection('',[listRow({label:t('Qui pilote la lumière'),value:segmented(t('Qui pilote la lumière'),[['home',t('Tout le logement')],['rooms',t('Pièce par pièce')]],l.mode,m=>set({...l,mode:m}),this.busy)})])}
     ${l.mode==='home'?lightEditor({hass:this.hass,picker:this.pickerTag===null?undefined:this.lightPicker,wled:this.wledOn(),rule:l.home,busy:this.busy,info:this.infoOf(l.home),users:this.lightUsers(),
      follows:[{value:'home',label:t('Tout le logement')},...(this.snapshot?.rooms??[]).map(r=>({value:r.entry_id,label:r.title}))],change:rule=>set({...l,home:rule})})
     :html`<p class="muted">${t('Chaque pièce choisit la sienne, dans son guide ou dans son onglet Notifications.')}</p>`}`;}
   // A room
   case 'measures':return html`${head()}${sensors(['indoor_temperature','indoor_humidity'])}`;
   case 'air':return html`${head()}${sensors(['co2','pm25','voc'])}`;
   case 'presence':return html`${head()}${listSection(t('Présence'),this.sensorRows('presence'))}`;
   case 'openings':return html`${head()}${this.openingsList()}`;
   case 'opening':{const id=screen.item!,c=this.discovery?.candidates.windows?.find(x=>x.entity_id===id);
    return html`${head(c?.name??id,t('Où il donne, ce qu’il est, son volet. L’exposition dit quand le soleil arrive sur lui.'))}${listSection('',this.openingRows(id))}`;}
   case 'heating':return html`${head()}${this.heatingStage()}`;
   case 'equipment':return html`${head()}${this.equipmentTab()}`;
   case 'room':return html`${head()}${this.roomPlace()}`;
   case 'notifications':return html`${head()}${this.notifications()}`;
   case 'recap':return s.kind==='house'?this.houseRecap()
    :html`${head(t('Tout est prêt'),t('Rien n’est enregistré avant le bouton ci-dessous. Tout se change ensuite dans les réglages de la pièce, ou en relançant ce guide.'))}${this.summary()}`;
  }
  return nothing;
 }
 /** The openings of a room in one list: each to remove, one to add; each is then described on its own screen. */
 private openingsList(){const d=this.draft!,all=this.discovery?.candidates.windows??[],free=all.filter(c=>!d.windows.includes(c.entity_id)).map(c=>c.entity_id);
  return listSection(t('Fenêtres et portes'),[...d.windows.map(id=>{const c=all.find(x=>x.entity_id===id);
    return listRow({label:c?.name??id,sub:c?measurement(c):t('Capteur introuvable ou incompatible · choisissez-en un autre'),value:html`<button type="button" class="nk-reset-s" ?disabled=${this.busy} @click=${()=>this.clear('windows',id)}>${t('Retirer')}</button>`});}),
   listRow({label:t('Ajouter un ouvrant'),sub:t('Le contact de la porte ou de la fenêtre.'),value:this.selector('windows',free,'','',v=>this.pick('windows',v))}),
   ...(d.windows.length?[]:[listRow({label:t('Pas de contact ici, c’est voulu'),sub:t('Hestia-FB ne le proposera plus.'),value:toggle(t('Pas de contact ici, c’est voulu'),d.windows_unmeasured===true,on=>this.draft={...this.draft!,windows_unmeasured:on})})])]);}
 /** The house's last screen: what it will be, in one list, then the sensors to confirm. */
 private houseRecap(){const h=this.houseDraft!,f={...FOYER_DEFAULTS,vitrage:'double' as const,...h.foyer},s=this.snapshot!,choices=s.home.notify_choices??[];
  const place=this.weatherEntry?s.hestia_weather?.places.find(p=>p.entry_id===this.weatherEntry)?.title??'':'';
  const glazing={simple:t('Simple vitrage'),double:t('Double vitrage'),triple:t('Triple vitrage')}[this.sheet().vitrage??f.vitrage],shutter={none:t('sans volets'),manual:t('volets à la main'),connected:t('volets motorisés')}[f.volet??'none'];
  const light=h.lights.mode==='rooms'?t('Pièce par pièce'):h.lights.home?String(this.hass?.states?.[h.lights.home.entity_id]?.attributes?.friendly_name??h.lights.home.entity_id):t('aucune');
  const row=(label:string,value:string)=>listRow({label,value});
  return html`<h2 class="hb-title">${t('Tout est prêt')}</h2><p class="muted">${t('Rien n’est enregistré avant le bouton ci-dessous. Tout se change ensuite dans Réglages et Extensions, ou en relançant ce guide.')}</p>
   ${listSection(t('Récapitulatif'),[row(t('Le dehors'),this.weatherEntry?t('Hestia Weather · {place}',{place}):exteriorSummary(this.exteriorDraft!)||t('Non renseigné')),
    row(t('Votre maison'),`${glazing} · ${shutter}`),row(t('Le sommeil'),`${f.sommeil.debut} – ${f.sommeil.fin}`),
    row(t('Qui est prévenu'),h.notify.map(id=>choices.find(c=>c.id===id)?.name??id).join(', ')||t('Personne')),row(t('La lumière du conseil'),light)])}
   ${this.confirmBlock()}<p class="notice">${t('Ensuite, chaque pièce a son guide, sur la vue d’ensemble.')}</p>`;}
 /** The house's guide saved: the outside first (it may ask to confirm a sensor), then the household, who is told, the lights;
  *  only what changed is sent, each with the command of its setting. A step that fails keeps the guide open on its draft. */
 private async saveHouseGuide(){const h=this.houseDraft;if(!h||!this.exteriorDraft)return;
  const before=JSON.parse(this.houseOriginal) as typeof h,generation=this.workspaceGeneration;this.busy=true;this.error='';
  try{
   if(this.exteriorChanges()>0){const config={sources:this.exteriorDraft,weather:this.weatherEntry};
    const validated=await this.ws<{warnings:{key:string;entity_id:string}[]}>({type:'hestia_comfort/validate_config',config,home:true});
    const missing=validated.warnings.map(w=>warningId(w.key,w.entity_id)).filter(id=>!this.acknowledged.includes(id));
    if(missing.length&&!this.confirmed){this.error=t('Cochez « J’ai vérifié, je confirme mes choix » juste au-dessus pour enregistrer.');return;}
    this.acknowledged=[...new Set([...this.acknowledged,...missing])];
    this.snapshot=await this.ws<Snapshot>({type:'hestia_comfort/save_config',config,home:true,revision:this.revision,acknowledged:this.acknowledged});
    this.revision=this.snapshot.revision;this.originalExterior=JSON.stringify([this.exteriorDraft,this.weatherEntry]);}
   const sent=(next:Partial<typeof h>)=>{Object.assign(before,next);this.houseOriginal=JSON.stringify(before);};
   if(JSON.stringify(h.foyer)!==JSON.stringify(before.foyer)){this.snapshot=await this.ws<Snapshot>({type:'hestia_comfort/set_foyer',foyer:h.foyer});sent({foyer:h.foyer});}
   if(JSON.stringify(h.notify)!==JSON.stringify(before.notify)){this.snapshot=await this.ws<Snapshot>({type:'hestia_comfort/set_notify',targets:h.notify});sent({notify:h.notify});}
   if(JSON.stringify(h.lights)!==JSON.stringify(before.lights)){this.snapshot=await this.ws<Snapshot>({type:'hestia_comfort/set_lights',lights:h.lights});sent({lights:h.lights});}
   if(generation!==this.workspaceGeneration)return;
   this.closeGuide('');this.saved=t('La maison est enregistrée. Chaque pièce a maintenant son guide, ci-dessous.');}
  catch(e){this.error=this.message(e);}finally{this.busy=false;}
 }
 /** A room's guide saved as its tabs are: the same checks, the same command. */
 private async saveRoomGuide(){const problem=this.problem(true);if(problem){this.error=problem;return;}
  if(this.pending().length&&!this.confirmed){this.error=t('Vérifiez les capteurs signalés, puis cochez « J’ai vérifié, je confirme mes choix » pour enregistrer.');return;}
  await this.save();
 }
 /** The general settings: the rooms, Hestia-FB's own bricks, then the other integrations Confort reads or could read. */
 /** What changed in the outside since the page opened, for the save bar. */
 private exteriorChanges(){if(!this.exteriorDraft||!this.originalExterior)return 0;const [sources,weather]=JSON.parse(this.originalExterior) as [Record<string,unknown>,string|null],now=this.exteriorDraft as unknown as Record<string,unknown>;
  return [...new Set([...Object.keys(sources),...Object.keys(now)])].filter(k=>JSON.stringify(sources[k])!==JSON.stringify(now[k])).length+((weather??null)!==(this.weatherEntry??null)?1:0);}
 /** « Extensions » (CAHIER-HUB.md § 5.4): where the outside comes from, in one choice, then the integrations Confort reads. */
 private exterior(){const h=this.health,ext=h?.extensions??[];if(this.extKey)return this.extensionPage(ext.find(x=>x.key===this.extKey));
  const row=(x:Extension)=>{const off=x.state==='off',missing=x.state==='missing';
   return listRow({label:x.beta?html`${x.name} <span class="nk-pill">${t('bêta')}</span>`:x.name,name:x.name,control:true,sub:missing?t('Pas installée'):off?t('Pas utilisée'):x.rooms.length?x.rooms.slice(0,3).join(', ')+(x.rooms.length>3?'…':''):x.state==='found'?t('Trouvée, pas encore liée'):x.use,
    value:missing?undefined:toggle(t('Utiliser {name}',{name:x.name}),!off,on=>void this.useExtension(x.key,on),this.busy),go:()=>this.path('extensions/'+x.key)});};
  return html`${pageHead({title:t('Extensions'),subtitle:t('D’où vient le dehors, et les intégrations que Confort lit.')})}
  ${this.outdoorSection()}
  ${h?themes.map(([label,keys])=>{const items=ext.filter(x=>!x.official&&(keys.length?keys.includes(x.key):!themes.some(([,k])=>k.includes(x.key))));return items.length?listSection(t(label),items.map(row)):nothing;}):html`<p class="muted" role="status">${t('Recherche des extensions…')}</p>`}
  ${this.confirmBlock()}${this.errorBlock()}
  ${saveBar({count:this.exteriorChanges(),busy:this.busy,cancel:()=>{const [sources,weather]=JSON.parse(this.originalExterior);this.exteriorDraft=sources;this.weatherEntry=weather;if(weather)void this.useWeather(weather,true);this.error='';},save:()=>void this.save(),done:this.saved===t('Enregistré')?this.saved:undefined})}`;}
 /** « Le dehors »: Hestia Weather gives it all; otherwise one sensor per measure, and the air of the day. Set once, for every room. */
 private outdoorSection(){const s=this.snapshot!,nw=s.hestia_weather,weather=!!this.weatherEntry,can=!!nw?.installed&&!!nw.places.length,spec=this.exteriorDraft!.pollution;
  const all=(key:string)=>this.discovery?.candidates[key]??[];
  const rows:unknown[]=[listRow({label:t('D’où vient le dehors'),sub:weather?t('Hestia Weather donne tout le dehors : mesures, prévisions, alertes et air.'):t('Une mesure par capteur, sans prévisions ni alertes.'),
   value:can?segmented(t('D’où vient le dehors'),[['weather','Hestia Weather'],['own',t('Vos capteurs')]],weather?'weather':'own',v=>v==='weather'?void this.useWeather(nw!.places[0].entry_id):this.ownSensors(),this.busy)
    :html`<a href=${hacsUrl('https://github.com/hestiaFB/hestia-weather-integration')} target="_blank" rel="noreferrer">${t('Installer Hestia Weather')}</a>`})];
  if(weather&&(nw?.places.length??0)>1)rows.push(listRow({label:t('Lieu Hestia Weather'),value:html`<select aria-label=${t('Lieu Hestia Weather')} @change=${(e:Event)=>void this.useWeather((e.target as HTMLSelectElement).value)}>${nw!.places.map(p=>html`<option value=${p.entry_id} ?selected=${p.entry_id===this.weatherEntry}>${p.title}</option>`)}</select>`}));
  if(!weather){
   for(const key of outdoorGroups.flatMap(([,k])=>k)){const id=this.selected(key)[0]??'',c=all(key).find(x=>x.entity_id===id),ids=all(key).map(x=>x.entity_id);if(!ids.length&&!id)continue;
    rows.push(listRow({label:t(labels[key]),sub:c?measurement(c):undefined,value:this.selector(key,ids,id,'',v=>{if(v===''||v==null){if(id)this.clear(key,id);}else this.pick(key,v);})}));}
   const air=this.discovery?.candidates.pollution??[],current=airSource(spec),choices=airChoices(s,air,current).filter(c=>c.available);
   rows.push(listRow({label:t('Air du dehors'),sub:t('Une précaution régionale du jour, pas une mesure à vos fenêtres.'),value:segmented(t('Air du dehors'),choices.map(c=>[c.value,c.label] as [string,string]),current,v=>{if(v===current)return;if(v==='none'){this.clear('pollution');return;}const first=air.find(c=>c.adapter===(v==='atmo'?'atmo_daily':'hestia_index'));if(first)this.choose('pollution',first);},this.busy)}));
   if(spec&&current!=='other'){const zones=air.filter(c=>c.adapter===spec.adapter);if(zones.length>1)rows.push(listRow({label:current==='atmo'?t('Zone Atmo France'):t('Lieu Hestia Weather'),value:this.selector('pollution',[...new Set([...(spec.entity_id?[spec.entity_id]:[]),...zones.map(z=>z.entity_id)])],spec.entity_id??'','',v=>{if(typeof v==='string'&&v)this.pick('pollution',v);})}));}}
  if(spec&&['atmo_daily','hestia_index','hestia_air'].includes(spec.adapter??''))rows.push(listRow({label:t('Ne pas aérer dès l’indice'),sub:t('Votre prudence, pas une consigne sanitaire.'),
   value:html`<select aria-label=${t('Ne pas aérer dès l’indice')} @change=${(e:Event)=>{this.exteriorDraft={...this.exteriorDraft!,pollution:{...spec,block_from:Number((e.target as HTMLSelectElement).value)}};}}>${[t('Moyen'),t('Dégradé'),t('Mauvais'),t('Très mauvais'),t('Extrêmement mauvais')].map((label,i)=>html`<option value=${i+2} ?selected=${(spec.block_from??4)===i+2}>${label}</option>`)}</select>`}));
  return listSection(t('Le dehors'),rows,{help:html`<p>${t('Une seule source pour toutes les pièces.')}</p>`});}
 /** One extension's page, on the model of Hestia Chauffage's (Frank, 30 Dec. 2026): the extension itself, whether it is
  *  used here and its version, why Confort uses it, what it reads there, where it serves, what Confort never does with it,
  *  what happens without it, and its links. The texts are in extensions-info.ts; the version comes from Home Assistant. */
 private extensionPage(x?:Extension){if(!x)return html`<p class="muted" role="status">${t('Chargement…')}</p>`;const off=x.state==='off',missing=x.state==='missing',info=EXT_INFO[x.key];
  const step=x.key==='versatile_thermostat'?'chauffage':['adaptive_cover_pro','cover_automatic','cover_extender'].includes(x.key)?'ouvertures':'',first=this.snapshot?.rooms[0];
  if(!missing&&!(x.key in this.versions)){this.versions={...this.versions,[x.key]:null};
   this.hass?.callWS<{version?:string}>({type:'manifest/get',integration:x.key}).then(m=>{this.versions={...this.versions,[x.key]:m?.version??null};}).catch(()=>{});}
  const version=this.versions[x.key];
  // Fixed texts of extensions-info.ts, never data: their <b> may be drawn as such.
  const para=(text:string)=>html`<p class="ext-p">${unsafeHTML(t(text))}</p>`;
  const box=(title:string,paras:string[])=>html`<section class="nk-lsec"><div class="nk-lsec-h"><h2>${title}</h2></div><div class="nk-list ext-box">${paras.map(para)}</div></section>`;
  const repo=info?.depot?`https://github.com/${info.depot}`:x.url;
  const install=x.key==='wled'?html`<a href="https://my.home-assistant.io/redirect/config_flow_start/?domain=wled" target="_blank" rel="noreferrer">${t('Ajouter dans Home Assistant')}</a>`:html`<a href=${info?.depot?hacsLink(info.depot):hacsUrl(x.url)} target="_blank" rel="noreferrer">${t('Installer avec HACS')}</a>`;
  const links=[
   ...(!missing?[html`<a class="ext-btn main" href=${'/config/integrations/integration/'+x.key} @click=${(e:Event)=>{e.preventDefault();history.pushState(null,'','/config/integrations/integration/'+x.key);window.dispatchEvent(new CustomEvent('location-changed'));}}>${t('Ouvrir dans Home Assistant')}</a>`]:[]),
   ...(repo?[html`<a class="ext-btn" href=${repo} target="_blank" rel="noreferrer">${t('Le projet sur GitHub')}</a>`]:[]),
   ...(info?.depot?[html`<a class="ext-btn" href=${`https://github.com/${info.depot}/issues`} target="_blank" rel="noreferrer">${t('Signaler un problème')}</a>`]:[])];
  return html`${pageHead({back:{label:t('Extensions'),onClick:()=>this.path('extensions')},title:x.name,subtitle:info?(info.auteur?t('{summary} Par {author}.',{summary:t(info.resume),author:info.auteur}):t(info.resume)):x.use})}
  ${listSection('',[...(x.beta?[listRow({label:html`<span class="nk-pill">${t('bêta')}</span>`,sub:t('Lecture nouvelle : vos retours sur GitHub la font progresser.')})]:[]),missing?listRow({label:t('Pas installée dans Home Assistant'),sub:x.key==='wled'?undefined:t('Elle s’installe par HACS. Confort la trouve ensuite seul.'),value:install})
   :listRow({label:t('Utiliser dans Confort'),sub:off?t('Confort l’ignore, sans rien désinstaller.'):undefined,value:toggle(t('Utiliser dans Confort'),!off,on=>void this.useExtension(x.key,on),this.busy)})])}
  ${info?box(t('L’extension'),info.extension):nothing}
  ${!missing?listSection(t('Chez vous'),[listRow({label:version?t('Installée, version {v}',{v:version}):t('Installée'),
    sub:off?t('Coupée dans Confort.'):x.state==='linked'?t('Confort la lit.'):x.text,value:x.state==='linked'?html`<span class="ext-ok">${t('✓ lue')}</span>`:undefined})]):nothing}
  ${info?box(missing?t('Pourquoi l’installer pour Confort'):t('Pourquoi Confort s’en sert'),info.pourquoi):listSection(t('Pourquoi Confort s’en sert'),[listRow({label:x.use})])}
  ${info?listSection(t('Ce que Confort lit'),info.lit.map(([what,why])=>listRow({label:html`<b>${t(what)}</b>`,sub:t(why)}))):nothing}
  ${!missing&&!off?listSection(t('Où elle sert'),x.rooms.length?x.rooms.map(n=>listRow({label:n})):x.state==='linked'?[listRow({label:t('Tout le logement'),value:x.text})]:[listRow({label:t('Nulle part pour l’instant.'),value:step&&first?html`<button type="button" class="nk-reset-s" @click=${()=>void this.openRoom(first.entry_id,step)}>${t('Lier dans une pièce')}</button>`:x.key==='wled'?html`<button type="button" class="nk-reset-s" @click=${()=>this.goSettings()}>${t('Régler')}</button>`:undefined})]):nothing}
  ${info?listSection(t('Ce que Confort ne fait jamais'),[listRow({label:html`<b>${t(info.jamais[0])}</b>`,sub:t(info.jamais[1])}),
    ...(info.astuce?[listRow({label:html`<b>${t('Astuce')}</b>`,sub:t(info.astuce)})]:[])]):nothing}
  ${x.without?listSection(t('Sans elle'),[listRow({label:x.without})]):nothing}
  ${links.length?html`<section class="nk-lsec"><div class="nk-lsec-h"><h2>${t('Liens')}</h2></div><div class="nk-list"><div class="ext-links">${links}</div></div></section>`:nothing}`;}
 /** Réglages généraux: the rooms to change or add, and how to show their cards; nothing here waits for a save. */
 private settingsPage(){if(this.lightPage)return this.lightScreen();
  return html`${pageHead({title:t('Réglages'),subtitle:t('Ce qui vaut pour toute la maison.'),actions:[{label:t('Le guide de la maison'),onClick:()=>void this.openHouseGuide(),disabled:this.busy}]})}
  ${notifySection({choices:this.snapshot?.home.notify_choices??[],targets:this.snapshot?.home.notify??[],busy:this.busy,change:next=>void this.saveNotify(next)})}
  ${sleepSection({foyer:this.foyer(),busy:this.busy,change:next=>void this.saveFoyer(next)},this.habitsContext())}
  ${listSection(t('Absence'),[weekdaysRow(this.habitsContext())])}
  ${houseSection({...this.habitsContext(),uses:this.houseUses()})}
  ${this.lightsCard()}
  ${this.errorBlock()}`;}
 /** « À propos » (socle 1.22): Confort's versions, its advice engine's, how to add a card, the project's links. */
 private aboutScreen(){const h=this.health,version=h?.version??'';
  const bricks=(h?.extensions??[]).filter(x=>x.official&&x.state==='linked').map(x=>x.name);
  return aboutPage({name:'Hestia Confort',repository,card:t('Tableau de bord → Ajouter une carte → Hestia Confort, ou Hestia Confort · logement.'),
   versions:[[t('Hestia Confort'),version||'—'],...(h?.engine?[[t('Moteur de conseil'),h.engine] as [string,string]]:[]),['API','hestia_comfort_api v1'],
    ...(h?.socle?[[t('Socle commun'),h.socle] as [string,string]]:[]),[t('Liaisons'),bricks.length?bricks.join(' · '):t('Aucune brique reliée')]]});}
 private foyer():Foyer{return this.snapshot?.home.foyer??{};}
 /** « Ma maison » as Confort reads it (home_sheet.py): its answers come before « Votre maison ». */
 private sheet():Sheet{return this.snapshot?.home.sheet??{};}
 /** A room as « Ma maison » knows it (socle 1.27); undefined for a room it does not know, which Confort still asks. */
 private sheetRoom(area_id:string|null|undefined){return area_id?this.snapshot?.home.sheet_rooms?.[area_id]:undefined;}
 /** A value said in « Ma maison », with the way there. */
 private saidInSheet(text:string){return html`<span class="hb-sheet">${text} · <button type="button" class="nk-reset-s" @click=${()=>this.openSheet()}>${t('Ma maison')}</button></span>`;}
 /** The hub's page « Ma maison », beside Confort's tab. */
 private openSheet(){const base=(this.route?.prefix??'/hestia/confort').replace(/\/[^/]*$/,'');history.pushState(null,'',base+'/maison');window.dispatchEvent(new CustomEvent('location-changed'));}
 private async saveFoyer(foyer:Foyer){this.busy=true;this.error='';
  try{this.snapshot=await this.ws<Snapshot>({type:'hestia_comfort/set_foyer',foyer});this.revision=this.snapshot.revision;}
  catch(e){this.error=this.message(e);}finally{this.busy=false;}}
 /** « Qui est prévenu », saved at once. */
 private async saveNotify(targets:string[]){this.busy=true;this.error='';
  try{this.snapshot=await this.ws<Snapshot>({type:'hestia_comfort/set_notify',targets});this.revision=this.snapshot.revision;}
  catch(e){this.error=this.message(e);}finally{this.busy=false;}}
 /** From the general settings to a room: their draft is kept for the way back. */
 private async openRoom(entry_id:string,section=''){const room=this.snapshot?.rooms.find(r=>r.entry_id===entry_id);if(!room)return;
  // They stay on screen while the room loads: no other page shows in between.
  this.remember();this.workspaceKey='';await this.editRoom(room);if(this.draft)this.exteriorDraft=undefined;else this.workspaceKey='pieces';const stage=roomSections.find(x=>x.path===section)?.stage;if(section&&stage!=null&&this.draft)this.go(stage);}
 /** One extension: what it is for, its state, and the one thing to do (link it, install it) when it is not used. */
 /** The lights that show the advice, saved at once: the whole home here, or room by room in each room's Notifications tab. */
 private lights():Lights{return this.snapshot?.home.lights??noLights();}
 private async saveLights(lights:Lights){this.busy=true;this.error='';
  try{this.snapshot=await this.ws<Snapshot>({type:'hestia_comfort/set_lights',lights});}
  catch(e){this.error=this.message(e);}finally{this.busy=false;}}
 /** A light's segments and LEDs, asked once per light; the editor draws without them until they come. */
 private infoOf(rule:LightRule|null){const id=rule?.entity_id;if(!id)return undefined;
  if(!(id in this.lightInfo)){this.lightInfo={...this.lightInfo,[id]:null};
   void this.ws<LightInfo>({type:'hestia_comfort/light_info',entity_id:id}).then(info=>{this.lightInfo={...this.lightInfo,[id]:info};},()=>undefined);}
  return this.lightInfo[id]??undefined;}
 /** Which segment shows which room, for the strip's board. */
 private lightUsers(){const l=this.lights(),users:Record<string,string>={};
  if(l.mode==='home'&&l.home)users[l.home.entity_id]=t('Confort · {room}',{room:t('Tout le logement')});
  if(l.mode==='rooms')for(const r of this.snapshot?.rooms??[])if(l.rooms[r.entry_id])users[l.rooms[r.entry_id].entity_id]=t('Confort · {room}',{room:r.title});
  return users;}
 /** « Lumières »: who drives the light, then the light itself on its own page (or in each room's Notifications). */
 private lightsCard(){const l=this.lights(),rooms=this.snapshot?.rooms??[];
  const name=(r?:LightRule|null)=>r?String(this.hass?.states?.[r.entity_id]?.attributes?.friendly_name??r.entity_id):t('aucune');
  return listSection(t('Lumières'),[listRow({label:t('Qui pilote la lumière'),value:segmented(t('Qui pilote la lumière'),[['home',t('Tout le logement')],['rooms',t('Pièce par pièce')]],l.mode,m=>void this.saveLights({...l,mode:m}),this.busy)}),
   ...(l.mode==='home'?[listRow({label:t('Lumière'),value:name(l.home),go:()=>this.path('reglages/lumiere')})]:rooms.map(r=>listRow({label:r.title,value:name(l.rooms[r.entry_id]),go:()=>void this.openRoom(r.entry_id,'notifications')})))],
   {help:html`<p>${t('Une lumière prend la couleur du conseil : bleu tout va bien, vert à saisir, orange un geste.')}</p>`});}
 /** The light of the whole home, with its rule, its colours and its effects. */
 private lightScreen(){const l=this.lights(),rooms=this.snapshot?.rooms??[];
  return html`${pageHead({back:{label:t('Réglages'),onClick:()=>this.path('reglages')},title:t('Lumière')})}
  ${lightEditor({hass:this.hass,picker:this.pickerTag===null?undefined:this.lightPicker,wled:this.wledOn(),rule:l.home,busy:this.busy,info:this.infoOf(l.home),users:this.lightUsers(),follows:[{value:'home',label:t('Tout le logement')},...rooms.map(r=>({value:r.entry_id,label:r.title}))],change:rule=>void this.saveLights({...l,home:rule})})}
  ${this.errorBlock()}`;}
 /** To the general settings, the draft open here kept for later, as when opening another room. */
 private goSettings(){this.remember();this.workspaceKey='';this.draft=undefined;this.exteriorDraft=undefined;this.path('reglages');}
 /** WLED used: installed in Home Assistant and not turned off in Extensions. */
 private wledOn(){return this.uses('wled')&&Object.values(this.hass?.entities??{}).some(e=>e.platform==='wled');}
 /** A room's Notifications tab: its own light when the lights go room by room; the phone will come later. */
 private notifications(){const l=this.lights(),id=this.entryId;
  const light=l.mode==='home'?frame(t('Lumière'),html`${noteBox(t('Bon à savoir'),t('La lumière est réglée pour tout le logement, dans Réglages généraux.'))}<button class="nk-edit" ?disabled=${this.busy} @click=${()=>this.goSettings()}>${t('Ouvrir le réglage')}</button>`,{className:'nk-field-section nk-plain'})
   :!id?frame(t('Lumière'),html`<p class="hint">${t('Créez d’abord la pièce : sa lumière se règle ensuite ici.')}</p>`,{className:'nk-field-section nk-plain'})
   :lightEditor({hass:this.hass,picker:this.pickerTag===null?undefined:this.lightPicker,wled:this.wledOn(),rule:l.rooms[id]??null,busy:this.busy,info:this.infoOf(l.rooms[id]??null),users:this.lightUsers(),taken:this.snapshot?.rooms.find(r=>r.entry_id!==id&&l.rooms[r.entry_id]&&l.rooms[r.entry_id].entity_id===l.rooms[id]?.entity_id)?.title,change:rule=>{const rooms={...l.rooms};if(rule)rooms[id]={...rule,follow:id};else delete rooms[id];void this.saveLights({...l,rooms});}});
  return light;}
 /** A third-party integration used or not, for every room; saved at once, without touching the other settings. */
 private async useExtension(key:string,enabled:boolean){this.busy=true;
  try{this.snapshot=await this.ws<Snapshot>({type:'hestia_comfort/set_extension',key,enabled});this.revision=this.snapshot.revision;await this.loadHealth();}
  catch(e){this.error=(e as {message?:string}).message??t('Le réglage n’a pas pu être enregistré.');}finally{this.busy=false;}}
 /** False when the person turned this integration off in the general settings. */
 private uses(key:string){return !(this.snapshot?.home.disabled??[]).includes(key);}
 private card(id:string){
  // The card is a dashboard resource, absent from a page opened straight on the panel: it comes with the panel's own version.
  if(!customElements.get('hestia-comfort-card')){
   if(this.cardLoad==='idle'){this.cardLoad='loading';import(/* @vite-ignore */ new URL('hestia-comfort-card.js'+new URL(import.meta.url).search,import.meta.url).href).then(()=>this.cardLoad='done',()=>this.cardLoad='failed');}
   return html`<p class="notice">${this.cardLoad==='failed'?t('L’aperçu de la carte apparaîtra après un rechargement de la page.'):t('Chargement de l’aperçu…')}</p>`;}
  if(this.previewCard?.id!==id){const el=document.createElement('hestia-comfort-card') as HTMLElement&{hass?:unknown;setConfig?:(c:object)=>void};el.setConfig?.({type:'custom:hestia-comfort-card',entry_id:id,format:'full'});el.hass=this.hass;this.previewCard={id,el};}
  return this.previewCard!.el;
 }
 private previewScreen(){const s=this.snapshot!,room=s.rooms.find(r=>r.entry_id===this.preview);if(!room)return this.home();
  return html`<h1 tabindex="-1">${this.previewEdited?t('{name} : modifications enregistrées',{name:room.title}):t('{name} est prêt',{name:room.title})}</h1><p>${t('Voici sa carte confort, telle qu’elle apparaîtra sur votre tableau de bord. Les conseils se mettent à jour en quelques secondes.')}</p><div class="preview">${this.card(room.entry_id)}</div>
   <h2>${t('Ajouter la carte à un tableau de bord')}</h2><ol class="howto"><li>${t('Ouvrez votre tableau de bord, puis le crayon')} <strong>${t('Modifier')}</strong>.</li><li><strong>${t('Ajouter une carte')}</strong>${t(', puis cherchez')} <strong>${t('Hestia Confort')}</strong>${t('. Pour toutes les pièces d’un coup :')} <strong>${t('Hestia Confort · logement')}</strong>.</li><li>${t('Choisissez la pièce')} <strong>${room.title}</strong> ${t('et enregistrez.')}</li></ol>
   ${!s.home.configured?html`<p class="notice">${t('Pour comparer avec le dehors (fraîcheur, pluie, vent, soleil), configurez maintenant l’extérieur du logement.')}</p>`:nothing}
   <div class="actions">${!s.home.configured?html`<button class="primary" @click=${()=>this.editExterior()}>${t('Configurer l’extérieur')}</button>`:nothing}<button class=${s.home.configured?'primary':''} @click=${()=>{this.preview=undefined;this.path('');}}>${t('Retour à Mon logement')}</button></div>`;}
 private foundRooms(){const list=this.overview!;const n=this.picked.length;
  return html`<section class="start"><h2>${t('Vos pièces trouvées')}</h2><p>${t('Voici les pièces trouvées dans Home Assistant. Décochez celles à ne pas suivre : vous pourrez tout retoucher ensuite, pièce par pièce.')}</p>
   <div class="found">${list.map(a=>{const ok=typeof a.suggestions.indoor_temperature==='string';return html`<div class="found-row"><label class="check"><input type="checkbox" ?disabled=${!ok} .checked=${this.picked.includes(a.area_id)} @change=${(e:Event)=>{const on=(e.target as HTMLInputElement).checked;this.picked=on?[...this.picked,a.area_id]:this.picked.filter(x=>x!==a.area_id);}}><span><strong>${a.name}</strong><span class="hint">${ok?this.detected(a.suggestions):a.temperatures>1?t('Plusieurs températures : à choisir'):t('Aucune température trouvée')}</span></span></label>${ok?nothing:html`<button @click=${()=>this.start(a)}>${t('Configurer')}</button>`}</div>`;})}</div>
   ${this.errorBlock()}<button class="primary" ?disabled=${this.busy||!n} @click=${()=>this.createAll()}>${n?(n>1?t('Créer les {n} pièces',{n}):t('Créer la pièce')):t('Cochez une pièce')}</button></section>`;}
 private home(){const s=this.snapshot!;const living=livingArea(s.areas,new Set(s.rooms.map(r=>r.config.area_id).filter((a):a is string=>!!a)));
  return html`
  ${this.head()}
  ${!s.rooms.length&&this.overview?.some(a=>typeof a.suggestions.indoor_temperature==='string')?this.foundRooms():!s.rooms.length?html`<section class="start"><h2>${t('Commençons par le Salon')}</h2>${living?html`<p>${t('La pièce « {name} » existe dans Home Assistant. Il vous proposera ses capteurs ; vous gardez, retirez ou complétez.',{name:living.name})}</p><div class="actions"><button class="primary" @click=${()=>this.start(living,'',true)}>${t('Suivre le guide')}</button><button @click=${()=>this.start(living)}>${t('Configurer le Salon')}</button></div>`:html`<p>${t('Aucune pièce « Salon » dans Home Assistant : une pièce libre est créée et vous choisissez ses capteurs.')}</p><div class="actions"><button class="primary" @click=${()=>this.start(null,t('Salon'),true)}>${t('Suivre le guide')}</button><button @click=${()=>this.start(null,t('Salon'))}>${t('Créer le Salon')}</button></div>`}</section>`:html`<div class="room-list">${s.rooms.map(room=>html`<section class="room"><div><h3>${room.title}</h3><p class="hint">${coverage(room.config)}${room.config.area_id?'':' · '+t('pièce libre')}</p>${!room.loaded?html`<p class="warning hint">${t('Le calcul de cette pièce n’est pas chargé. Vérifiez ses capteurs et les journaux de l’intégration.')}</p>`:nothing}</div><button ?disabled=${this.busy} @click=${()=>this.editRoom(room)}>${t('Configurer')}</button></section>`)}</div>`}
  ${frame(s.rooms.length?t('Ajouter une pièce'):this.overview?t('Une pièce sans pièce Home Assistant ?'):t('Ou commencer par une autre pièce'),this.addRoom())}
  ${s.rooms.length?html`${frame(t('Les cartes'),html`<p>${t('Dans un tableau de bord :')} <strong>${t('Ajouter une carte')}</strong>${t(', puis')} <strong>${t('Hestia Confort')}</strong> ${t('pour une pièce, ou')} <strong>${t('Hestia Confort · logement')}</strong> ${t('pour la synthèse de toutes les pièces.')}</p>`)}`:nothing}${this.health?html`${this.health.todo.length?frame(t('À régler'),html`<ul class="hl-lines">${this.health.todo.map(l=>this.hline(l))}</ul>`,{className:'todo'}):nothing}${this.health.tips.length?frame(t('À améliorer'),html`<ul class="hl-lines">${this.health.tips.map(l=>this.hline(l))}</ul>`):nothing}<p><button @click=${()=>this.path('')}>${t('Retour à l’accueil Confort')}</button></p>`:this.healthError?html`<p class="notice" role="alert">${t('Le bilan technique n’a pas pu être chargé.')} <button @click=${()=>void this.loadHealth()}>${t('Réessayer')}</button></p>`:html`<p class="muted" role="status">${t('Actualisation du bilan…')}</p>`}`;}
 protected render(){if(this.hass?.user?.is_admin===false)return html`<main><h1>${t('Hestia Confort')}</h1><p>${t('La configuration du logement est réservée aux administrateurs Home Assistant.')}</p></main>`;
  const editing=!!(this.draft||this.exteriorDraft);
  // Inside the shared « Hestia-FB » panel, its header and tabs replace this one.
  const header=this.hasAttribute('embedded')?nothing:html`<header><button aria-label=${t('Ouvrir le menu Home Assistant')} @click=${()=>this.menu()}><span class="menu-icon"></span></button><strong>${t('Hestia Confort')}</strong></header>`;
  return html`${header}<main class=${(this.page==='health'||this.page==='review')&&!editing&&!this.preview&&this.snapshot?.rooms.length?'wide':''}>${this.confirmDiscard?html`<section class="notice" role="alertdialog" aria-label=${t('Abandonner le brouillon')}><h2>${t('Quitter sans enregistrer ?')}</h2><p>${t('Vos choix de cette page seront perdus.')}</p><div class="actions"><button @click=${()=>this.confirmDiscard=false}>${t('Continuer la configuration')}</button><button @click=${()=>this.discard()}>${t('Quitter sans enregistrer')}</button></div></section>`:nothing}
   ${!editing?html`${this.errorBlock()}${this.error&&!this.snapshot?html`<button @click=${()=>this.load()}>${t('Réessayer')}</button>`:nothing}`:nothing}${this.saved&&this.saved!==t('Enregistré')?html`<p class="notice success" role="status">${this.saved}</p>`:nothing}${this.busy&&!this.snapshot?html`<p class="loading" role="status">${t('Chargement de votre logement…')}</p>`:nothing}
   ${this.snapshot?(this.guideAt!==null&&(this.guideKind==='house'?this.exteriorDraft&&this.houseDraft:this.draft)?this.guidePage():this.exteriorDraft?this.exterior():this.draft?this.wizard():this.preview?this.previewScreen():this.opening?html`<p class="muted" role="status">${t('Chargement…')}</p>`:this.page==='settings'?this.settingsPage():this.page==='pieces'?this.roomsPage():this.page==='about'?this.aboutScreen():this.page==='review'?html`<hestia-comfort-review .hass=${this.hass} .room=${this.reviewRoom} @review-navigate=${(e:CustomEvent<string>)=>this.path(e.detail)}></hestia-comfort-review>`:this.page==='health'&&this.snapshot.rooms.length?this.healthScreen():this.home()):nothing}${this.busy&&this.snapshot?html`<p class="busy" role="status">${t('Un instant…')}</p>`:nothing}</main>`;
 }
}
