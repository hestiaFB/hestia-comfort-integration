// Pictures of every card over the invented rooms: npm run preview [-- /a/folder]. Light, dark, English and a phone.
import {createServer} from 'node:http';
import {once} from 'node:events';
import {readFile,mkdir} from 'node:fs/promises';
import {join,extname,normalize} from 'node:path';
import {fileURLToPath} from 'node:url';
import {chromium} from 'playwright';

const root=fileURLToPath(new URL('../../',import.meta.url)),out=process.argv[2]??join(root,'card/preview/images');
const TYPES={'.html':'text/html','.js':'text/javascript','.json':'application/json','.woff2':'font/woff2'};
const server=createServer(async(req,res)=>{
  let path=normalize(decodeURIComponent(new URL(req.url,'http://x').pathname)).replace('/hestia_comfort-assets/','/custom_components/hestia_comfort/frontend/');
  if(path.endsWith('/'))path+='index.html';
  try{const body=await readFile(join(root,path));res.setHeader('Content-Type',TYPES[extname(path)]??'application/octet-stream');res.end(body);}catch{res.writeHead(404);res.end();}
});
server.listen(0,'127.0.0.1');await once(server,'listening');
await mkdir(out,{recursive:true});
const browser=await chromium.launch(),errors=[];
await Promise.all([['clair',1240,''],['sombre',1240,'theme=dark&'],['anglais',1240,'lang=en&'],['telephone',360,''],['tamise-clair',1240,'couleurs=tamisees&'],['tamise-sombre',1240,'theme=dark&couleurs=tamisees&']].map(async([name,width,query])=>{
  const context=await browser.newContext({viewport:{width,height:900},timezoneId:'UTC',locale:query.includes('en')?'en-GB':'fr-FR'}),page=await context.newPage();
  page.on('pageerror',e=>errors.push(`${name} : ${e.message}`));
  await page.clock.setFixedTime(new Date('2026-12-20T13:20:00Z'));
  await page.goto(`http://127.0.0.1:${server.address().port}/card/preview/?${query}still`);
  await page.waitForSelector('body[data-ready]',{timeout:10000});await page.evaluate(()=>document.fonts.ready);
  const wide=await page.evaluate(()=>[...document.querySelectorAll('hestia-comfort-card')].filter(c=>{const h=c.shadowRoot.querySelector('ha-card');return h&&[...h.querySelectorAll('*')].some(e=>e.getBoundingClientRect().right>h.getBoundingClientRect().right+1);}).map(c=>c.parentElement.innerText.split('\n')[0]));
  if(wide.length)errors.push(`${name} : dépasse à droite : ${wide.join(', ')}`);
  await page.screenshot({path:join(out,name+'.png'),fullPage:true});
}));
await browser.close();server.close();
if(errors.length){console.error(errors.join('\n'));process.exit(1);}
console.log('Images dans',out);
