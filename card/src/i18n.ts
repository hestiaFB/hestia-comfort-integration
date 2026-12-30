// The card's words follow Home Assistant's language, with the hub's own method (socle i18n.ts): French is the source,
// written in the code, and t() gives the user's language. The card's dictionaries are added to the hub's below.
import {t,fr,setLanguage,addDictionary,currentLanguage,currentLocale} from '../../frontend/socle/i18n';
import {EN} from './i18n/en';

addDictionary('en',EN);
export {t,fr,setLanguage,currentLanguage,currentLocale};

/** Before the card gets Home Assistant (the « Add card » list is written at load): the language the page was opened in. */
export function guessLanguage():void{
 let lang:string|undefined;
 try{lang=(document.querySelector('home-assistant') as unknown as {hass?:{language?:string}}|null)?.hass?.language;}catch{/* not in Home Assistant */}
 try{lang??=JSON.parse(localStorage.getItem('selectedLanguage')??'null')??undefined;}catch{/* private browsing */}
 setLanguage(lang||document.documentElement.lang||navigator.language);
}
