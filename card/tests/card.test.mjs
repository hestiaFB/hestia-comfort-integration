import {test,after} from 'node:test';
import assert from 'node:assert/strict';
import {readFile,mkdtemp,rm} from 'node:fs/promises';
import {tmpdir} from 'node:os';
import {join} from 'node:path';
import {pathToFileURL,fileURLToPath} from 'node:url';
import {build} from 'esbuild';
const root=new URL('../',import.meta.url),temp=await mkdtemp(join(tmpdir(),'hestia-comfort-card-'));
await build({entryPoints:['src/types.ts','src/look.ts','src/view.ts','src/live.ts','src/home-feed.ts','src/parts.ts','src/cards.ts','src/editor.ts','src/hass-change.ts'].map(p=>fileURLToPath(new URL(p,root))),outdir:temp,
  bundle:true,platform:'node',format:'esm',outExtension:{'.js':'.mjs'},logLevel:'silent'});
// The editor registers its element: nothing to register here.
globalThis.customElements??={get:()=>class{}};
const load=name=>import(pathToFileURL(join(temp,name+'.mjs')));
const {cleanConfig,cleanReviewConfig,isHome,pressOf,FORMATS,KINDS}=await load('types');
const {lookOf,plain,known,placed,LISTS,CHOICES,TOGGLES}=await load('look');
const {isView,isHomeSynthesis,acting}=await load('view');
const {LiveView}=await load('live');
const {followHome}=await load('home-feed');
const parts=await load('parts'),cards=await load('cards');
const {saved,fromForm,roomChoices}=await load('editor');
const {hassMatters}=await load('hass-change');
// The invented rooms, as the real engine describes them (card/preview/exemples.py).
const examples=JSON.parse(await readFile(new URL('../preview/exemples.json',import.meta.url),'utf8'));
const room=(example,id)=>structuredClone(examples[example].rooms.find(r=>r.entry_id===id)??examples[example].rooms[0]);
const fresh=()=>({...room('repas','salon'),computed_at:new Date().toISOString()});
const flush=()=>new Promise(resolve=>setImmediate(resolve));
/** The words of a Lit template, as shown. */
const flat=x=>x==null||typeof x==='symbol'||typeof x==='function'?'':Array.isArray(x)?x.map(flat).join(''):typeof x==='object'?x.strings?x.strings.map((s,i)=>s+(i<x.values.length?flat(x.values[i]):'')).join(''):'':String(x);
const words=x=>flat(x).replace(/<[^>]*>/g,' ').replace(/\s+/g,' ');
const acts={noted:null,all:false,unfold(){},wanted(){},open(){},folds:{},fold(){}},every={...{noted:null,all:false,unfold(){},wanted(){},open(){},fold(){}},folds:Object.fromEntries(['rooms','nights','why','night','today','week','know'].map(k=>[k,true]))},now=new Date(2026,11,20,13,20);
/** A shape's settings: its usual ones with some changed; and « both », the usual ones, then everything else chosen. */
const full=change=>({...plain('full'),...change});
const both=format=>[plain(format),{...plain(format),...Object.fromEntries(LISTS.map(k=>[k,[...known(format,k)].reverse()])),...Object.fromEntries(Object.entries(CHOICES).map(([k,v])=>[k,v.at(-1)])),
  ...Object.fromEntries(TOGGLES.map(k=>[k,false]))}];
after(()=>rm(temp,{recursive:true,force:true}));

test('every invented room and home is one this card can show',()=>{
  for(const [name,home] of Object.entries(examples)){assert.ok(isHomeSynthesis(home.home),name);for(const v of home.rooms)assert.ok(isView(v),`${name} ${v.title}`);}
});
test('another version, or a view without its words, is refused',()=>{
  for(const mutate of [v=>v.version=1,v=>v.level.state='confortable',v=>delete v.advice,v=>v.computed_at='bad',v=>v.advice.title={fr:'Aérez'}]){const v=fresh();mutate(v);assert.equal(isView(v),false);}
});
test('the card draws its scales with the engine’s own limits (engine/level.py)',async()=>{
  const source=await readFile(new URL('../../custom_components/hestia_comfort/engine/level.py',import.meta.url),'utf8');
  const pair=name=>{const m=source.match(new RegExp(`^${name} = \\{False: \\(([^)]*)\\), True: \\(([^)]*)\\)\\}`,'m'));return {awake:m[1].split(',').map(Number),asleep:m[2].split(',').map(Number)};};
  const list=name=>source.match(new RegExp(`^${name} = \\(([^)]*)\\)`,'m'))[1].split(',').map(Number);
  assert.deepEqual(parts.COLD,pair('COLD'));assert.deepEqual(parts.HOT,pair('HOT'));assert.deepEqual(parts.CO2,list('CO2'));assert.deepEqual(parts.PM25,list('PM25'));
  assert.equal(parts.VOC,Number(source.match(/^VOC_USUAL = ([\d.]+)/m)[1]));
});
test('what asks for a gesture is the same as in the engine (engine/verdict.py)',async()=>{
  const source=await readFile(new URL('../../custom_components/hestia_comfort/engine/verdict.py',import.meta.url),'utf8');
  const known=JSON.parse('['+source.match(/^ACTING = \(([^)]*)\)/m)[1]+']');
  for(const gesture of [...known,'none','keep_open','check_sensors'])assert.equal(acting({gesture}),known.includes(gesture),gesture);
});

// ---- Settings: no dashboard of 3.x breaks ----

test('a card of 3.x keeps its shape, or takes the one that replaces it',()=>{
  const of=format=>cleanConfig({type:'custom:hestia-comfort-card',entry_id:'a',format}).format;
  for(const f of ['home','full','tile','home_list','mini','alert','home_mini','home_alert','home_tile','air','temperature','humidity','measures'])assert.equal(of(f),f);
  assert.equal(of('feel'),'temperature');assert.equal(of('openings'),'know');
  for(const f of ['intermediate','heating','horizon'])assert.equal(of(f),'tile');
  assert.throws(()=>of('bad'));
});
test('the settings that no longer exist are dropped, what Home Assistant adds is kept',()=>{
  const c=cleanConfig({type:'custom:hestia-comfort-card',entry_id:'a',format:'full',modules:['air'],show_horizon:true,insight_max:3,sections:['themes','curve'],visibility:[{condition:'user'}],grid_options:{columns:6}});
  assert.deepEqual(c,{type:'custom:hestia-comfort-card',entry_id:'a',format:'full',visibility:[{condition:'user'}],grid_options:{columns:6}});
  assert.deepEqual(lookOf(c).sections,['why','night','today','week','know']);
  assert.deepEqual(lookOf(cleanConfig({format:'home',sections:['rooms','themes','rooms']})).sections,['rooms']);
});
test('the old home card is this one, in its home shapes',()=>{
  const of=format=>cleanConfig({type:'custom:hestia-comfort-home-card',format},true).format;
  assert.deepEqual([undefined,'full','tile','list','mini','alert'].map(of),['home','home','home_tile','home_list','home_mini','home_alert']);
});
test('every shape has its kind once, and the home’s ask for no room',()=>{
  assert.deepEqual(Object.values(KINDS).flat().sort(),[...FORMATS].sort());
  assert.ok(isHome('home_mini')&&isHome('nights')&&!isHome('nights','a')&&!isHome('tile'));
});
test('a tap opens the full card, except on a card that already shows everything',()=>{
  assert.equal(pressOf({format:'tile'},'tap'),'toggle');assert.equal(pressOf({format:'mini'},'tap'),'popup');assert.equal(pressOf({format:'home'},'tap'),'none');assert.equal(pressOf({format:'tile'},'hold'),'popup');assert.equal(pressOf({format:'mini'},'hold'),'none');
  assert.equal(cleanConfig({format:'mini',tap_action:'toggle'}).tap_action,undefined);assert.equal(cleanConfig({format:'tile',hold_action:'toggle'}).hold_action,undefined);
  assert.equal(pressOf({format:'tile',tap_action:'page'},'tap'),'none');assert.equal(pressOf({format:'tile',tap_action:'page',hold_path:'/x'},'tap'),'page');
});
test('the editor saves only what was chosen',()=>{
  const c=cleanConfig({type:'custom:hestia-comfort-card',format:'full',entry_id:'a'});
  assert.deepEqual(saved(c,{title:'',sections:['why','night','today','week','know'],folded:['night','today','week','know'],tap_action:'none',hold_action:'none',animations:true}),c);
  assert.deepEqual(saved(c,{sections:['know'],animations:false}),{...c,sections:['know'],animations:false});
  assert.deepEqual(roomChoices([{entry_id:'b',title:'Salon'},{entry_id:'a',title:'Bureau'}]).map(x=>x.label),['Bureau','Salon']);
});

test('a setting that does not exist is dropped, one that is only the default is not saved',()=>{
  const base={type:'custom:hestia-comfort-card',format:'full',entry_id:'a'};
  assert.deepEqual(cleanConfig({...base,measures:['co2','x','co2'],week_parts:['rooms'],measure_style:'bad',show_level:'no',rooms_hidden:[],mini_values:['conseil']}),{...base,measures:['co2']});
  for(const f of FORMATS){const c=cleanConfig({...base,format:f});assert.deepEqual(saved(c,plain(f)),c,f);}
  // A line can do without any figure; a list elsewhere cannot be empty.
  assert.deepEqual(lookOf(cleanConfig({...base,format:'mini',mini_values:[]})).mini_values,[]);
  assert.deepEqual(lookOf(cleanConfig({...base,know_parts:[]})).know_parts,plain('full').know_parts);
});
test('the form keeps the order, and saves the rooms left out, not those kept',()=>{
  const c=cleanConfig({type:'custom:hestia-comfort-card',format:'home',rooms_hidden:['gone','b']}),look=lookOf(c);
  assert.deepEqual(fromForm(c,{...look,kind:'large',rooms:['b','c']},['a','b','c']).rooms_hidden,['gone','a']);
  assert.deepEqual(placed(['co2','temperature'],['co2','temperature','humidity'],['temperature','humidity','co2']),['co2','temperature','humidity']);
  assert.deepEqual(placed(['temperature','co2'],['temperature','co2','humidity'],['temperature','humidity','co2']),['temperature','humidity','co2']);
});

// ---- What the cards say ----

test('the home says its one advice, then the rooms, the least comfortable first',()=>{
  const {rooms,home}=examples.repas,shown=words(cards.homeCard(rooms,home,'Mon logement',plain('home'),every));
  assert.match(shown,/Mon logement 18,8 °C toute la maison · 6 °C dehors .*Salon Aérez L’air est chargé : 1 620 ppm .*1 620 ppm/);
  assert.match(shown,/Salon Aérez · inconfortable, air chargé .* Bureau acceptable, un peu frais .* Garage non chauffé, sans niveau .* Et 2 pièces confortables/);
  assert.match(shown,/Chambre nord Air renfermé les trois quarts de la nuit/);
});
test('« Rien à faire » keeps the measure when a limit is passed',()=>{
  assert.match(words(cards.tile(room('canicule','salon'),'Salon',plain('tile'),acts,now,false)),/Rien à faire Il fait chaud : 28,6 °C/);
});
test('a room’s scales keep their order: what is felt first, then the air',()=>{
  for(const [style,last] of [['scales','Odeurs'],['rings',' COV ']]){
    const said=words(cards.room(room('fumee','cuisine'),'x',full({sections:['why'],measure_style:style}),acts,now)).split('Pourquoi')[1],at=['Température','Humidité','CO₂','Particules',last].map(x=>said.indexOf(x));
    assert.ok(at[0]>=0);assert.deepEqual([...at].sort((a,b)=>a-b),at);
  }
});
test('an unheated room has neither level nor scale, and says why',()=>{
  const shown=words(cards.room(room('repas','garage'),'Garage',full({sections:['why','today','know']}),acts,now));
  assert.match(shown,/non chauffée n’a pas de niveau/);assert.doesNotMatch(shown,/Pourquoi|Aujourd’hui/);
});
test('what is not measured is said',()=>{assert.match(words(cards.room(room('thermometre','amis'),'x',full({sections:['why']}),acts,now)),/L’air n’est pas mesuré/);});
test('a room sharing the air of another names the one the advice is about',()=>{
  assert.match(words(cards.tile(room('partage','cuisine'),'Cuisine',plain('tile'),acts,now,false)),/Salon Aérez .* 1 620 ppm .*Confortable/);
});
test('« Rien à faire » can be left out, a gesture never',()=>{
  const quiet={show_calm:false},of=(v)=>words(cards.tile(v,'x',{...plain('tile'),...quiet},acts,now,false));
  assert.doesNotMatch(of(room('calme','bureau')),/Rien à faire/);assert.match(of(room('repas','salon')),/Aérez/);assert.match(of(room('muets','salon')),/Mesures en attente/);
  assert.match(words(cards.homeCard(examples.repas.rooms,examples.repas.home,'x',{...plain('home'),...quiet,rooms_hidden:['salon']},acts)),/Aérez/);
});
test('the rooms are chosen, sorted and valued as asked',()=>{
  const {rooms,home}=examples.repas,of=change=>words(cards.homeCard(rooms,home,'x',{...plain('home'),sections:['rooms'],...change},acts)),at=(s,...names)=>names.map(n=>s.lastIndexOf(n));
  assert.doesNotMatch(of({rooms_shown:'all'}),/Et 2 pièces/);
  assert.doesNotMatch(of({rooms_shown:'uncomfortable'}),/Garage|Chambre/);
  assert.doesNotMatch(of({rooms_hidden:['bureau']}),/Bureau/);
  const names=at(of({rooms_shown:'all',rooms_order:'name'}),'Bureau','Chambre bleue','Garage','Salon');assert.deepEqual([...names].sort((a,b)=>a-b),names);
  assert.doesNotMatch(of({room_value:'temperature'}),/Vos pièces.*1 620 ppm/);
});
test('the humidity is said once, wherever it is chosen',()=>{
  const v=room('repas','salon'),count=l=>words(cards.room(v,'x',full(l),every,now)).split('Humidité').length-1;
  assert.equal(count({}),1);assert.equal(count({measures:['temperature']}),1);assert.equal(count({sections:['know']}),1);assert.equal(count({sections:['why']}),1);
});
test('the shares of a day add up to a hundred',()=>{
  assert.deepEqual(cards.sharesOf('000111222--x'),[34,33,33,0]);assert.deepEqual(cards.sharesOf('---'),[0,0,0,0]);
});
test('a part folds under its title, and still says the essential',()=>{
  const v=room('reveil','nord'),afternoon=new Date(2026,11,20,15),of=(folds,change={})=>words(cards.room(v,'x',full(change),{...acts,folds},afternoon));
  assert.match(of({}),/Pourquoi la moins bonne compte .*Température .*La nuit dernière D · Air renfermé les trois quarts de la nuit .*Aujourd’hui .*Cette semaine B · /);
  assert.doesNotMatch(of({}),/22 h à 7 h/);assert.match(of({night:true}),/22 h à 7 h/);assert.match(of({why:false}),/Pourquoi confortable/);
  assert.match(of({},{folded:[]}),/22 h à 7 h/);assert.deepEqual(lookOf(cleanConfig({format:'full',folded:[]})).folded,[]);
});
test('a tile shows its parts only once unfolded',()=>{
  const of=open=>words(cards.tile(room('repas','salon'),'x',plain('tile'),acts,now,open));
  assert.doesNotMatch(of(false),/Pourquoi/);assert.match(of(true),/Pourquoi inconfortable, air chargé .*À savoir/);
});
test('an alert card shows only a gesture to make',()=>{
  assert.ok(cards.alert(room('pluie','sud'),'x'));assert.equal(cards.alert(room('pluie','bureau'),'x'),null);
  assert.ok(cards.homeAlert(examples.pluie.home));assert.equal(cards.homeAlert(examples.calme.home),null);
});
test('a bedroom’s night comes first in the morning only',()=>{
  const v=room('reveil','nord'),at=h=>words(cards.room(v,'x',full({sections:['why','night']}),acts,new Date(2026,11,20,h)));
  assert.ok(at(8).indexOf('La nuit dernière')<at(8).indexOf('Pourquoi'));assert.ok(at(15).indexOf('La nuit dernière')>at(15).indexOf('Pourquoi'));
});
test('every card of every invented home can be drawn',()=>{
  for(const {rooms,home} of Object.values(examples)){
    const all=[...rooms,{version:2,entry_id:'z',title:'Muette',unavailable:true}];
    for(const card of [...both('home').map(l=>cards.homeCard(all,home,'x',l,every)),...both('home_tile').map(l=>cards.homeTile(all,home,'x',l,every,true)),...both('home_list').map(l=>cards.homeList(all,'x',l,acts)),
      ...both('home_mini').map(l=>cards.homeMini(all,home,'x',l)),...both('nights').map(l=>cards.nights(rooms,l)),...both('home_week').map(l=>cards.homeWeek(all,home,'x',l)),
      ...rooms.flatMap(v=>[...both('full').map(l=>cards.room(v,'x',l,every,now)),...both('tile').map(l=>cards.tile(v,'x',l,every,now,true)),...both('mini').map(l=>cards.mini(v,'x',l)),
        ...KINDS.piece.filter(f=>!isHome(f,'a')&&f!=='nights').flatMap(f=>both(f).map(l=>cards.piece(v,'x',f,l,acts,now)))])])
      assert.doesNotMatch(words(card),/undefined|NaN|null|\[object/);
  }
});

// ---- Listening ----

test('the home is asked once per page, then only the rooms that changed are read',async()=>{
  let send,asked=0,closed=0;const connection={subscribeMessage:async(cb,m)=>{send=cb;asked++;assert.equal(m.changes,true);return ()=>{closed++;};}};
  const seen=[],late=[],stop=followHome(connection,rooms=>seen.push(rooms.map(r=>r.title)),()=>{});await flush();
  const {rooms,home}=examples.repas;send({version:2,changed:rooms,order:rooms.map(r=>r.entry_id),home});
  const stop2=followHome(connection,rooms=>late.push(rooms.length),()=>{});await flush();
  assert.equal(asked,1);assert.deepEqual(late,[rooms.length]);
  send({version:2,changed:[{...rooms[0],title:'Séjour'}],order:rooms.slice(0,2).map(r=>r.entry_id),home});
  assert.deepEqual(seen.at(-1),['Séjour',rooms[1].title]);
  stop();await flush();assert.equal(closed,0);stop2();await flush();assert.equal(closed,1);
});
test('late old-room callbacks and pending subscriptions cannot leak',async()=>{
  let finish,oldCallback,newCallback,removed=0,shown=[];
  const old={subscribeMessage:async cb=>{oldCallback=cb;return await new Promise(resolve=>finish=resolve);}};
  const next={subscribeMessage:async cb=>{newCallback=cb;return ()=>removed++;}};
  const live=new LiveView(v=>shown.push(v.entry_id),()=>{},()=>{});
  try {
    live.start(old,'old');live.start(next,'new');
    oldCallback({version:1,view:{...fresh(),entry_id:'old'}});
    newCallback({version:1,view:{...fresh(),entry_id:'new'}});
    finish(()=>removed++);await flush();
    assert.deepEqual(shown,['new']);assert.equal(removed,1);
    live.stop();await flush();assert.equal(removed,2);
  }finally{live.stop();}
});
test('same connection and room has one subscription',async()=>{
  let starts=0;const conn={subscribeMessage:async()=>{starts++;return ()=>{};}};
  const live=new LiveView(()=>{},()=>{},()=>{});
  try {live.start(conn,'salon');live.start(conn,'salon');await flush();assert.equal(starts,1);}finally{live.stop();}
});
test('reload immediately invalidates old callbacks during the retry delay',async()=>{
  let cb,starts=0,shown=0;const conn={subscribeMessage:async callback=>{starts++;cb=callback;return ()=>{};}};
  const live=new LiveView(()=>shown++,()=>{},()=>{});
  try {
    live.start(conn,'salon');await flush();
    cb({version:1,view:{...fresh(),entry_id:'salon'}});assert.equal(shown,1);
    cb({version:1,reload:true});cb({version:1,view:{...fresh(),entry_id:'salon'}});
    live.start(conn,'salon');assert.equal(shown,1);assert.equal(starts,1);
  }finally{live.stop();}
});
test('two cards of a room share one subscription, kept while one of them listens (PLAN-OPTIMISATION.md, point 13)',async()=>{
  let active=0,send;const conn={subscribeMessage:async(cb)=>{active++;send=cb;return ()=>active--;}};
  const seen={a:0,b:0,c:0};
  const a=new LiveView(()=>seen.a++,()=>{},()=>{}),b=new LiveView(()=>seen.b++,()=>{},()=>{}),c=new LiveView(()=>seen.c++,()=>{},()=>{});
  try {
    a.start(conn,'salon');b.start(conn,'salon');await flush();assert.equal(active,1);
    const v=fresh();v.entry_id='salon';send({version:1,view:v});assert.deepEqual([seen.a,seen.b],[1,1]);
    // A card added later gets the last view at once.
    c.start(conn,'salon');await flush();await flush();assert.equal(active,1);assert.equal(seen.c,1);
    a.stop();c.stop();await flush();assert.equal(active,1);
  }
  finally{a.stop();b.stop();c.stop();await flush();assert.equal(active,0);}
});
test('the review card is a summary unless « full » is chosen, its title trimmed',()=>{
  assert.deepEqual(cleanReviewConfig({type:'custom:hestia-comfort-review-card'}),{type:'custom:hestia-comfort-review-card',format:'summary'});
  assert.deepEqual(cleanReviewConfig({type:'custom:hestia-comfort-review-card',format:'full',title:'  Maison  '}),{type:'custom:hestia-comfort-review-card',format:'full',title:'Maison'});
  assert.equal(cleanReviewConfig({type:'custom:hestia-comfort-review-card',format:'grand',title:' '}).format,'summary');
  assert.throws(()=>cleanReviewConfig({type:'custom:hestia-comfort-card'}));
});
test('a new hass from an unrelated state change does not redraw the cards',()=>{
  const connection={},hass={connection,themes:{darkMode:true},user:{is_admin:true}};
  const changed=old=>new Map([['hass',old]]);
  assert.equal(hassMatters(changed({...hass,states:{}}),{...hass,states:{a:1}}),false);
  assert.equal(hassMatters(changed(hass),{...hass,themes:{darkMode:false}}),true);
  assert.equal(hassMatters(changed(hass),{...hass,connection:{}}),true);
  assert.equal(hassMatters(changed(undefined),hass),true);
  assert.equal(hassMatters(new Map([['hass',hass],['config',{}]]),hass),true);
});
test('the night has its hours, each at its own place, whatever the hours of sleep',()=>{
  const of=(from,to)=>parts.nightMarks(from,to,x=>x).map(([x,h])=>`${Math.round(x*100)} ${h}`);
  assert.deepEqual(of('22:00','09:00'),['0 22:00','18 0 h','45 3 h','73 6 h','100 09:00']);
  assert.deepEqual(of('22:30','07:00'),['0 22:30','18 0 h','53 3 h','100 07:00']);
  assert.deepEqual(of('08:00','16:00'),['0 08:00','50 12 h','100 16:00']);
  assert.match(words(cards.piece(room('reveil','nord'),'','night',plain('night'),acts,new Date())),/22 h 0 h 3 h 7 h/);
});
test('VOC say the sensor’s figure, the room’s usual one and the limit',()=>{
  const kitchen=room('fumee','cuisine'),of=change=>words(parts.measure('voc',{...kitchen,level:{...kitchen.level,parts:{voc:{level:0,value:111,usual:107,...change}}},...(change.unit?{observations:{voc:{unit:change.unit}}}:{})}));
  assert.match(of({}),/Odeurs \(COV\) comme d’habitude .*111 .*107 d’habitude 161/);
  assert.match(of({value:.42,usual:.2,level:1,unit:'mg/m³'}),/plus que d’habitude, acceptable .*0,42 mg\/m³ .*0,2 d’habitude 0,3/);
  assert.doesNotMatch(of({unit:'VOC index'}),/index/);
});
test('the home’s temperature: outside, the mean of every room, of the heated ones, or none',()=>{
  const at=(id,value,heated=true)=>{const v=room('repas','salon');return {...v,entry_id:id,heated,outdoor:6,level:{...v.level,parts:value===null?{}:{temperature:{level:0,value}}}};};
  const rooms=[at('a',21),at('b',20),at('c',10,false),at('d',null)],home=examples.repas.home;
  const of=change=>words(cards.homeTile(rooms,home,'Chez moi',lookOf(cleanConfig({format:'home_tile',...change})),acts,null));
  assert.match(of({}),/Chez moi 6 °C dehors/);
  assert.match(of({hero_temperature:'home'}),/ 17 °C toute la maison .*6 °C dehors/);
  assert.match(of({hero_temperature:'heated',rooms_hidden:['a']}),/ 20,5 °C pièces chauffées .*6 °C dehors/);
  assert.doesNotMatch(of({hero_temperature:'none'}),/°C|dehors/);
  assert.match(words(cards.homeMini(rooms,home,'Chez moi',lookOf(cleanConfig({format:'home_mini',mini_values:['heated','home']})))),/20,5 °C .*17 °C/);
});
test('the rings: a quarter for each level on every ring, VOC stop at « acceptable »',()=>{
  const at=(key,value,usual)=>Math.round(parts.placed(key,{level:0,value,usual})*100)/100;
  assert.deepEqual([350,400,700,1000,1500,2000,9000].map(x=>at('co2',x)),[0,0,.5,1,2,3,3.98]);
  assert.deepEqual([0,15,35,75].map(x=>at('pm25',x)),[0,1,2,3]);
  assert.deepEqual([0,75,150,900].map(x=>at('voc',x,100)),[0,.5,1,1.98]);
});
test('the rings say each measure, where it goes and the least good level; one tap shows the scales',()=>{
  const v=room('fumee','cuisine'),opened=[],of=(air,folds={})=>{const x=structuredClone(v);x.level.parts={...x.level.parts,...air};return words(cards.piece(x,'x','air',plain('air'),{...acts,folds,fold:(...a)=>opened.push(a)},now));};
  const said=of({co2:{level:0,value:790,trend:'down'},pm25:{level:2,value:52,trend:'up'},voc:{level:1,value:170,usual:100}});
  assert.match(said,/CO₂ 790 ppm ↓ Particules 52 µg\/m³ ↑ COV 170 .*Inconfortable/);assert.match(said,/voir les seuils/);assert.doesNotMatch(said,/si ça dure/);
  // Past a limit for a few minutes: shown, and said not to count yet.
  assert.match(of({co2:{level:0,value:680},pm25:{level:0,value:32},voc:{level:0,value:120,usual:100}}),/Acceptable si ça dure/);
  assert.match(of({pm25:{level:0,value:32}},{air:true}),/voir les anneaux .*Particules acceptable si ça dure .*35 /);
  // A room that only measures its CO₂ has one ring; the choice « scales » has none.
  assert.doesNotMatch(words(parts.rings(['co2'],v,'Air')),/COV|Particules/);
  assert.doesNotMatch(words(cards.piece(v,'x','air',{...plain('air'),measure_style:'scales'},acts,now)),/voir les/);
  assert.equal(plain('temperature').measure_style,'scales');
});
test('a tap on a measure opens its own entity; nothing to open, nothing to tap',()=>{
  const opens=x=>{const found=[];const walk=x=>{if(Array.isArray(x))x.forEach(walk);else if(x?.strings){x.values.forEach((v,i)=>{if(x.strings[i].endsWith('data-see=')&&typeof v==='string')found.push(v);walk(v);});}};walk(x);return [...new Set(found)];};
  const v=room('fumee','cuisine'),every={...acts,folds:{why:true,today:true,week:true,know:true}};
  assert.deepEqual(opens(cards.room(v,'x',plain('full'),every,now)).sort(),['sensor.cuisine_co2','sensor.cuisine_indoor_humidity','sensor.cuisine_indoor_temperature','sensor.cuisine_niveau','sensor.cuisine_outdoor_temperature','sensor.cuisine_pm25','sensor.cuisine_voc']);
  // The ring opens its measure, the room's own only.
  const ringed=x=>opens(cards.room(x,'x',full({sections:['week'],show_temperature:false,show_level:false}),acts,now));
  assert.deepEqual(ringed(v),['sensor.cuisine_pm25']);assert.deepEqual(ringed(room('partage','cuisine')),[]);
  // A folded tile keeps its tap to unfold.
  assert.deepEqual(opens(cards.tile(v,'x',plain('tile'),acts,now,false)),[]);
  for(const source of [null,'hestia','weather'])assert.deepEqual(opens(cards.piece({...v,observations:{indoor_humidity:{source}}},'x','humidity',plain('humidity'),acts,now)),[]);
});
test('several windows unfold, a line each; one alone opens its history',()=>{
  const of=(list,folds={})=>words(cards.piece({...room('repas','salon'),openings:{total:list.length,open:list.filter(w=>w.open).map(w=>w.name),since:null,list}},'x','know',plain('know'),{...acts,folds},now));
  const two=[{entity_id:'binary_sensor.a',name:'Baie',open:true},{entity_id:'binary_sensor.b',name:'Velux',open:false}];
  assert.doesNotMatch(of(two),/Velux/);assert.match(of(two,{windows:true}),/Baie .*ouverte .*Velux .*fermée/);assert.doesNotMatch(of(two.slice(0,1),{windows:true}),/ouverte/);
});
test('the advice’s ring shows the measure it is about, a full one when there is none',()=>{
  const of=(example,id)=>flat(cards.tile(room(example,id),'x',plain('tile'),acts,now,false));
  // The level's quarter: 1 620 ppm is « inconfortable », in the third one.
  assert.match(of('repas','salon'),/class="fait" data-tone=2 [^]*<b>1.620<\/b><small>ppm<\/small>/);
  assert.match(of('fumee','cuisine'),/<b>52<\/b><small>µg\/m³<\/small>/);assert.match(of('humide','nord'),/<b>76<\/b><small>%<\/small>/);
  for(const [example,id] of [['calme','salon'],['pluie','sud']]){assert.match(of(example,id),/class="tour"/);assert.doesNotMatch(of(example,id),/class="fait"/);}
  assert.doesNotMatch(of('muets','salon'),/class="tour"|class="fait"/);
});
test('a temperature that bothers is written once, in the ring',()=>{
  const count=(v,change={})=>flat(cards.tile(v,'x',{...plain('tile'),show_range:false,...change},acts,now,false)).split(/<b>28,6(?: °C)?<\/b>/).length-1,hot=room('canicule','salon');
  assert.equal(count(hot),1);assert.equal(count(hot,{show_calm:false}),1);assert.equal(count(hot,{show_calm:false,show_temperature:false}),0);
});
test('the ring’s place follows the level, on the cold side as on the hot one',()=>{
  const at=(key,value,asleep=false)=>Math.round(parts.placed(key,{level:0,value},asleep)*100)/100;
  assert.deepEqual([23,20,18,16,26,28,30].map(x=>at('temperature',x)),[0,1,2,3,1,2,3]);assert.deepEqual([17,24].map(x=>at('temperature',x,true)),[1,1]);
  assert.deepEqual([50,30,70].map(x=>at('humidity',x)),[0,1,1]);
});
test('the home’s tile keeps the ring of the room its advice names; the complete card has the day’s clock',()=>{
  const tile=(name,every=examples[name])=>cards.homeTile(every.rooms,every.home,'x',plain('home_tile'),acts,null);
  assert.match(flat(tile('canicule')),/<b>28,6<\/b><small>°C<\/small>/);assert.match(flat(tile('calme')),/class="tour"/);
  const every=examples.calme,at=new Date('2026-12-20T13:20:00'),full=flat(cards.homeCard(every.rooms,every.home,'x',plain('home'),acts,at));
  assert.equal((full.match(/<g class="h /g)??[]).length,24,'one bar an hour');
  assert.doesNotMatch(full,/class="cadran"/,'no ring beside the clock');
  assert.match(full,/class="parties"/);assert.match(full,/Aujourd’hui/);
  // An hour picked shows its level and its room in the middle.
  const picked=flat(cards.homeCard(every.rooms,every.home,'x',plain('home'),{...acts,hour:9},at));
  assert.match(picked,/aujourd’hui, 9 h/);
});

test('Couleurs tamisées : écrites seulement si choisies, sur toutes les cartes et le bilan', ()=>{
  const c=cleanConfig({type:'custom:hestia-comfort-card',format:'full',entry_id:'salon'});
  assert.equal(lookOf(c).couleurs,'normales');
  assert.deepEqual(saved(c,{couleurs:'normales'}),c);
  assert.deepEqual(saved(c,{couleurs:'tamisees'}),{...c,couleurs:'tamisees'});
  assert.equal(cleanConfig({...c,couleurs:'vives'}).couleurs,undefined);
  for(const f of FORMATS)assert.equal(cleanConfig({...c,format:f,couleurs:'tamisees'}).couleurs,'tamisees',f);
  assert.equal(cleanReviewConfig({type:'custom:hestia-comfort-review-card',couleurs:'tamisees'}).couleurs,'tamisees');
  assert.equal(cleanReviewConfig({type:'custom:hestia-comfort-review-card',couleurs:'normales'}).couleurs,undefined);
});
