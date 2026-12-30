import {html,LitElement,unsafeCSS,nothing,type PropertyValues,type TemplateResult} from 'lit';
import {property,state} from 'lit/decorators.js';
import charte from './ui/hestia-charte.css';
import crest from './ui/crest.css';
import style from './ui/cards.css';
import clock from './ui/clock.css';
import {icon} from './ui/icons';
import {LiveView} from './live';
import {followHome,absent,type Room} from './home-feed';
import {hassMatters} from './hass-change';
import {setLanguage,guessLanguage,t,fr} from './i18n';
import {cleanConfig,isHome,pressOf,PROBLEMS,type Advice,type Config,type Home,type HomeAssistant,type Input,type View} from './types';
import {lookOf,plain} from './look';
import * as cards from './cards';
import './editor';
import './review-card';

// Manrope, the cards' font: declared once in the page, as the hub does, from the integration's files.
if(!document.getElementById('hestia-hub-fonts')){const style=document.createElement('style');style.id='hestia-hub-fonts';
  style.textContent=[400,500,600,700].map(w=>`@font-face{font-family:Manrope;src:url('/hestia_comfort-assets/manrope-${w}.woff2') format('woff2');font-weight:${w};font-display:swap}`).join('');document.head.append(style);}
// Its light weights, for the large thin figures: the variable font, apart from the hub's, which has none of them.
if(!document.getElementById('hestia-light-fonts')){const style=document.createElement('style');style.id='hestia-light-fonts';
  style.textContent="@font-face{font-family:Manrope;src:url('/hestia_comfort-assets/manrope-variable.woff2') format('woff2');font-weight:200 300;font-display:swap}";document.head.append(style);}

/** The one card of Hestia Confort: the whole home or a room, in the shape chosen (types.ts FORMATS). */
export class HestiaComfortCard extends LitElement {
  static styles=[unsafeCSS(charte),unsafeCSS(crest),unsafeCSS(style),unsafeCSS(clock)];
  @property({attribute:false}) hass?:HomeAssistant;
  /** Set by Home Assistant in the card editor's preview and while the dashboard is edited. */
  @property({type:Boolean}) preview=false;
  @property({type:Boolean}) editMode=false;
  @state() private config?:Config;
  @state() private view?:View;
  @state() private rooms:Room[]=[];
  @state() private home?:Home;
  @state() private problem?:string;
  /** The room shown over the page, or « home ». */
  @state() private shown?:string;
  @state() private unfolded=false;
  /** The parts folded or opened by hand, kept while the page lives: the card's own, then the ones of the window over it. */
  @state() private folds:Record<string,boolean>={};
  @state() private overFolds:Record<string,boolean>={};
  /** A tile shown with its parts. */
  @state() private wide=false;
  /** The hour picked on the home's clock. */
  @state() private hour:number|null=null;
  @state() private hovered:number|null=null;
  /** The advice just answered « C'est voulu », until the next one comes. */
  @state() private noted:string|null=null;
  private live=new LiveView(v=>{this.view=v;this.problem=undefined;},code=>{this.problem=code;},()=>{this.view=undefined;});
  private leave?:()=>void;
  private followed?:string;
  private opener?:HTMLElement|null;
  private timer?:ReturnType<typeof setTimeout>;
  private held=false;

  setConfig(input:Input){
    const next=cleanConfig(input),key=this.feed(next);
    if(this.config&&this.feed(this.config)!==key){this.stop();this.view=undefined;this.home=undefined;this.rooms=[];this.problem=undefined;}
    this.config=next;
  }
  /** What the card listens to: the whole home, or one room. */
  private feed=(c:Config)=>isHome(c.format,c.entry_id)?'home':'room:'+(c.entry_id??'');
  static getConfigElement(){return document.createElement('hestia-comfort-card-editor');}
  static getStubConfig(){return {type:'custom:hestia-comfort-card',format:'home'};}
  getCardSize(){return ({home:9,full:10,home_tile:4,tile:4,home_list:1+this.rooms.length,nights:4,week:5,home_week:4,measures:6,today:3,night:3,know:4,air:3,temperature:3,humidity:3,mini:1,alert:1,home_mini:1,home_alert:1} as Record<string,number>)[this.config?.format??'home'];}
  getGridOptions(){return {columns:12,rows:'auto',min_columns:6};}
  connectedCallback(){super.connectedCallback();this.connect();}
  disconnectedCallback(){super.disconnectedCallback();clearTimeout(this.timer);this.stop();this.close();}
  private stop(){this.live.stop();this.leave?.();this.leave=undefined;this.followed=undefined;}
  private connect(){
    const connection=this.hass?.connection;if(!this.isConnected||!connection||!this.config)return;
    const wanted=this.feed(this.config);
    if(wanted!=='home'){this.live.start(connection,this.config.entry_id);return;}
    if(this.followed===wanted&&this.connection===connection)return;
    this.leave?.();this.followed=wanted;this.connection=connection;
    this.leave=followHome(connection,(rooms,home)=>{this.rooms=rooms;this.home=home??{advice:null,week:null};this.problem=undefined;},code=>{if(code!=='reload'||!this.home)this.home=undefined;this.problem=code;});
  }
  private connection?:unknown;
  protected shouldUpdate(changed:PropertyValues){return hassMatters(changed,this.hass);}
  // The words follow Home Assistant's language, set before each drawing.
  protected willUpdate(){setLanguage(this.hass?.language);}
  protected updated(changed:PropertyValues){
    if(changed.has('hass')||changed.has('config'))this.connect();
    const c=this.config,forced=c?.theme==='light'||c?.theme==='dark'?c.theme:undefined;
    this.setAttribute('theme',forced??(this.hass?.themes?.darkMode===false?'light':'dark'));
    if(forced)this.setAttribute('forced',forced);else this.removeAttribute('forced');
    this.toggleAttribute('still',c?.animations===false);
    // The muted colours come from the charter, on this attribute (27 December).
    if(c?.couleurs==='tamisees')this.setAttribute('couleurs','tamisees');else this.removeAttribute('couleurs');
    const dialog=this.renderRoot.querySelector<HTMLDialogElement>('dialog');
    if(this.shown&&dialog&&!dialog.open)dialog.showModal();
  }
  private acts=(modal=false):cards.Acts=>({noted:this.noted,all:this.unfolded||modal,unfold:()=>{this.unfolded=true;},
    folds:modal?this.overFolds:this.folds,fold:(part,open)=>{if(modal)this.overFolds={...this.overFolds,[part]:open};else this.folds={...this.folds,[part]:open};},
    hour:this.hour,pick:h=>{this.hour=h;},hovered:this.hovered,peek:h=>{this.hovered=h;},
    wanted:this.hass?.connection.sendMessagePromise?(a:Advice)=>void this.want(a):undefined,open:modal?undefined:entry=>this.popup(entry)});
  private async want(a:Advice){
    this.noted=a.room+a.subject;
    try{await this.hass!.connection.sendMessagePromise!({type:'hestia_comfort/respond',entry_id:a.room,subject:a.subject});}
    catch{this.noted=null;}
  }
  private popup(what:string){this.opener=this.renderRoot.querySelector<HTMLElement>(':focus');this.overFolds={};this.shown=what;}
  private close(){this.renderRoot?.querySelector<HTMLDialogElement>('dialog')?.close();this.shown=undefined;this.opener?.focus();this.opener=undefined;}
  private go(path:string){history.pushState(null,'',path);window.dispatchEvent(new CustomEvent('location-changed',{detail:{replace:false}}));}
  private press(which:'tap'|'hold'){
    const c=this.config!,what=pressOf(c,which);
    if(what==='toggle')this.wide=!this.wide;else if(what==='page')this.go(c.hold_path!);else if(what==='popup')this.popup(isHome(c.format,c.entry_id)?'home':'room');
  }
  private down=(e:PointerEvent)=>{if(e.button)return;this.held=false;clearTimeout(this.timer);if(pressOf(this.config!,'hold')!=='none')this.timer=setTimeout(()=>{this.held=true;this.press('hold');},500);};
  private up=()=>clearTimeout(this.timer);
  private tap=(e:Event)=>{
    if(this.held){this.held=false;e.preventDefault();return;}
    if(!(e.target as Element).closest('button,a,[data-see],[data-hour]'))this.press('tap');
  };
  /** A measure opens its entity in Home Assistant, with its history. Ours is closed first: it would stay over it.
   *  Heard on the way down, before the tap changes what is drawn. */
  private see=(e:Event)=>{
    const from=(e.target as Element).closest<HTMLElement>('[data-see]'),key=(e as KeyboardEvent).key;
    if(!from||this.held||(e.type==='keydown'&&key!=='Enter'&&key!==' '))return;
    e.preventDefault();if(this.shown)this.close();
    this.dispatchEvent(new CustomEvent('hass-more-info',{detail:{entityId:from.dataset.see},bubbles:true,composed:true}));
  };
  protected createRenderRoot(){const root=super.createRenderRoot();root.addEventListener('click',this.see,true);root.addEventListener('keydown',this.see,true);return root;}
  private draw(now:Date):TemplateResult|null {
    const c=this.config!,acts=this.acts(),v=this.view!,look=lookOf(c),open=pressOf(c,'tap')==='toggle'?this.wide:null;
    const title=c.title||(isHome(c.format,c.entry_id)?t('Mon logement'):v.title);
    switch(c.format){
      case 'home':return cards.homeCard(this.rooms,this.home!,title,look,acts,now);
      case 'home_tile':return cards.homeTile(this.rooms,this.home!,title,look,acts,open);
      case 'home_list':return cards.homeList(this.rooms,c.title||t('Vos pièces'),look,acts);
      case 'home_mini':return cards.homeMini(this.rooms,this.home!,title,look);
      case 'home_alert':return cards.homeAlert(this.home!);
      case 'home_week':return cards.homeWeek(this.rooms,this.home!,title,look);
      case 'nights':return cards.nights(c.entry_id?[v]:this.rooms.filter((r):r is View=>!absent(r)),look);
      case 'full':return cards.room(v,title,look,acts,now);
      case 'tile':return cards.tile(v,title,look,acts,now,open);
      case 'mini':return cards.mini(v,title,look);
      case 'alert':return cards.alert(v,title);
      default:return cards.piece(v,title,c.format,look,acts,now);
    }
  }
  private over(now:Date){
    if(!this.shown)return nothing;
    const acts=this.acts(true),room=this.shown==='room'?this.view:this.rooms.find((r):r is View=>r.entry_id===this.shown&&!absent(r));
    return this.shown==='home'?this.home?cards.homeCard(this.rooms,this.home,this.config!.title||t('Mon logement'),{...plain('home'),hero_temperature:lookOf(this.config!).hero_temperature},{...acts,open:entry=>{this.shown=entry;}},now):nothing
      :room?cards.room(room,room.title,plain('full'),acts,now):nothing;
  }
  protected render(){
    const c=this.config;if(!c)return nothing;
    if(isHome(c.format,c.entry_id)?!this.home:!this.view)return this.waiting();
    const now=new Date(),drawn=this.draw(now);
    // An alert with nothing to say takes no room on the dashboard, and says so while the dashboard is edited.
    const editing=this.preview||this.editMode;this.toggleAttribute('empty',!drawn&&!editing);
    if(!drawn)return editing?html`<ha-card class="carte mini mot"><p>${t('Alerte : visible seulement quand il y a un geste à faire.')}</p></ha-card>`:nothing;
    const tappable=pressOf(c,'tap')!=='none',dialog=html`<dialog aria-label=${t('Hestia Confort')} @close=${()=>{this.shown=undefined;}} @click=${(e:Event)=>{if(e.target===e.currentTarget)this.close();}}>
      <button type="button" class="fermer" aria-label=${t('Fermer')} @click=${()=>this.close()}>${icon('close')}</button>${this.over(now)}</dialog>`;
    if(!tappable&&pressOf(c,'hold')==='none')return html`${drawn}${dialog}`;
    return html`<div class=${tappable?'prise':''} role=${tappable?'button':nothing} aria-expanded=${pressOf(c,'tap')==='toggle'?String(this.wide):nothing} tabindex=${tappable?0:nothing} @click=${this.tap} @pointerdown=${this.down} @pointerup=${this.up} @pointerleave=${this.up} @pointercancel=${this.up}
      @contextmenu=${(e:Event)=>{if(this.held)e.preventDefault();}} @keydown=${(e:KeyboardEvent)=>{if(tappable&&e.target===e.currentTarget&&(e.key==='Enter'||e.key===' ')){e.preventDefault();this.press('tap');}}}>${drawn}</div>${dialog}`;
  }
  private waiting(){
    const [title,text]=this.problem?PROBLEMS[this.problem]??PROBLEMS.connection:[fr('Hestia Confort'),fr('Lecture des pièces…')];
    return html`<ha-card class="carte mot" data-c="neutral" role="status"><h2>${t(title)}</h2><p>${t(text)}</p>
      ${this.problem==='not_configured'&&this.hass?.user?.is_admin?html`<div class="rangee"><button type="button" @click=${()=>this.go('/hestia/confort')}>${t('Ouvrir Hestia Confort')}</button></div>`:nothing}</ha-card>`;
  }
}
/** The home card of 3.x: no longer offered, still there for the dashboards that use it. */
export class HestiaComfortHomeCard extends HestiaComfortCard {
  setConfig(input:Input){super.setConfig(cleanConfig(input,true));}
  static getStubConfig(){return {type:'custom:hestia-comfort-home-card',format:'full'};}
}
// The integration bundles this card; an older copy declared as a resource must not break the page.
if(!customElements.get('hestia-comfort-card'))customElements.define('hestia-comfort-card',HestiaComfortCard);
if(!customElements.get('hestia-comfort-home-card'))customElements.define('hestia-comfort-home-card',HestiaComfortHomeCard);
declare global {interface Window {customCards?:Array<Record<string,unknown>>}}
window.customCards??=[];
// The « Add card » list is written at load, before the card gets Home Assistant: the page's language then.
guessLanguage();
if(!window.customCards.some(c=>c.type==='hestia-comfort-card'))window.customCards.push({type:'hestia-comfort-card',name:t('Hestia Confort'),description:t('Tout le logement ou une pièce : ce qu’il y a à faire, et si on y est bien.')});
