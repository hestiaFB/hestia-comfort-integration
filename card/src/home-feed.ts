import {isHomeSynthesis,isView} from './view';
import type {Absent,Connection,Home,Unsubscribe,View} from './types';

type Event={version?:number;changed?:unknown[];order?:unknown[];home?:unknown;reload?:boolean};
export type Room=View|Absent;
type Listener={home:(rooms:Room[],home:Home|null)=>void;problem:(code:string)=>void};
const isAbsent=(x:unknown):x is Absent=>!!x&&typeof x==='object'&&(x as Absent).unavailable===true&&typeof (x as Absent).entry_id==='string';
export const absent=(r:Room):r is Absent=>'unavailable' in r;

/** The home as one: every room once, then only those that changed. One subscription per page, whatever the number of
 *  cards; a card added later gets what is already known, and the last one gone closes it. */
class Feed {
  listeners=new Set<Listener>();
  private rooms=new Map<string,Room>();
  private order:string[]=[];
  private home:Home|null=null;
  private known=false;
  private generation=0;
  private unsubscribe?:Unsubscribe;
  private retry?:ReturnType<typeof setTimeout>;
  constructor(private connection:Connection){}
  add(listener:Listener){this.listeners.add(listener);if(this.known)listener.home(this.list(),this.home);else if(this.listeners.size===1)this.open();}
  remove(listener:Listener){this.listeners.delete(listener);if(!this.listeners.size)this.close();}
  private list(){return this.order.map(id=>this.rooms.get(id)).filter((r):r is Room=>!!r);}
  private open(){
    const generation=++this.generation;
    this.connection.subscribeMessage<Event>(event=>{if(generation===this.generation)this.read(event);},{type:'hestia_comfort/home_subscribe',changes:true})
      .then(remove=>{if(generation!==this.generation)void remove();else this.unsubscribe=remove;},
        (e:{code?:string})=>{if(generation===this.generation)this.fail(e?.code??'connection');});
  }
  private read(event:Event){
    if(event.reload){this.fail('reload');return;}
    if(event.version!==2||!Array.isArray(event.changed)||!Array.isArray(event.order)||!(event.home===null||isHomeSynthesis(event.home))){for(const l of this.listeners)l.problem('version');return;}
    for(const room of event.changed)if(isView(room)||isAbsent(room))this.rooms.set(room.entry_id,room);
    this.order=event.order.filter((id):id is string=>typeof id==='string');this.home=event.home as Home|null;this.known=true;
    for(const l of this.listeners)l.home(this.list(),this.home);
  }
  /** Lost, or the rooms reload: asked again in a few seconds. */
  private fail(code:string){
    this.close();for(const l of this.listeners)l.problem(code);
    if(this.listeners.size)this.retry=setTimeout(()=>{this.retry=undefined;if(this.listeners.size)this.open();},4000);
  }
  private close(){
    this.generation++;clearTimeout(this.retry);this.retry=undefined;this.known=false;this.rooms.clear();
    const remove=this.unsubscribe;this.unsubscribe=undefined;
    if(remove)void Promise.resolve().then(()=>remove()).catch(()=>{});
  }
}
const feeds=new WeakMap<Connection,Feed>();
/** Follow the home; the returned function stops. */
export function followHome(connection:Connection,home:Listener['home'],problem:Listener['problem']):()=>void {
  let feed=feeds.get(connection);
  if(!feed){feed=new Feed(connection);feeds.set(connection,feed);}
  const listener={home,problem};feed.add(listener);
  return ()=>feed.remove(listener);
}
