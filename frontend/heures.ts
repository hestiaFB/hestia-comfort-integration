// Hours typed as plain text (Hestia Énergie issue 52): a native time input closes the Home Assistant app for Mac.
/** « 22:00 » from what was typed (« 22 », « 22h », « 22h30 », « 2230 », « 7:5 »); '' for an empty box, null when unreadable. */
export const normHm=(s:string):string|null=>{const t=s.trim().toLowerCase().replace(/\s/g,'');if(!t)return '';
 const m=/^(\d{1,2})(?:[:h.]?(\d{1,2})?)?$/.exec(t)??/^(\d{2})(\d{2})$/.exec(t);if(!m)return null;
 const h=Number(m[1]),mi=Number(m[2]??0);return h<24&&mi<60?`${String(h).padStart(2,'0')}:${String(mi).padStart(2,'0')}`:null;};
