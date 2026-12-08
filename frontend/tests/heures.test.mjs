// Hours typed as text (Hestia Énergie issue 52: native pickers close the Home Assistant app for Mac).
import {test,after} from 'node:test';
import assert from 'node:assert/strict';
import {mkdtempSync,rmSync,readFileSync} from 'node:fs';
import {tmpdir} from 'node:os';
import {join} from 'node:path';
import {pathToFileURL,fileURLToPath} from 'node:url';
import {build} from 'esbuild';

const temp=mkdtempSync(join(tmpdir(),'hestia-heures-'));
after(()=>rmSync(temp,{recursive:true,force:true}));
await build({entryPoints:[fileURLToPath(new URL('../heures.ts',import.meta.url))],bundle:true,platform:'node',format:'esm',outdir:temp,outExtension:{'.js':'.mjs'},logLevel:'silent'});
const {normHm}=await import(pathToFileURL(join(temp,'heures.mjs')).href);

test('an hour is read however it is typed',()=>{
  for(const [typed,hm] of [['22:00','22:00'],['22','22:00'],['22h','22:00'],['22h30','22:30'],['22 h 30','22:30'],['2230','22:30'],['7:5','07:05'],['0','00:00'],['6.15','06:15'],['','']])
    assert.equal(normHm(typed),hm,typed);
});
test('an impossible hour is refused',()=>{
  for(const typed of ['24:00','12:60','abc','1:2:3','99'])assert.equal(normHm(typed),null,typed);
});
test('no native time or date input is left in the panel',()=>{
  for(const file of ['panel.ts','foyer.ts','habitudes.ts','guide.ts','lights.ts','learning3.ts','fieldtrial.ts','sketch.ts'])
    assert.doesNotMatch(readFileSync(fileURLToPath(new URL('../'+file,import.meta.url)),'utf8'),/type=["']?(time|date|datetime-local)\b/,file);
});
