/** The page of one extension, on the model of Hestia Chauffage's (1.4.0b3, validated by Frank on 21 Dec. 2026): a page on
 *  the extension itself, what it is, why Confort uses it, what it reads there, what it never does, and its links.
 *  Texts only, in fr() for the English dictionary: what is found at home (installed, used, its version, its rooms)
 *  comes from Confort (health.py) and from Home Assistant. `<b>` is allowed: fixed text, never data. */
import {fr} from './socle/ui';

export type ExtInfo={
 /** Who makes it, as its project says. */
 auteur?:string;
 /** One line under the title. */
 resume:string;
 /** What the extension is and how it works, a few short paragraphs. */
 extension:string[];
 /** Why Confort uses it. */
 pourquoi:string[];
 /** What Confort reads there: [what, what for]. */
 lit:[string,string][];
 /** What Confort never does with it: [title, words]. */
 jamais:[string,string];
 /** Its GitHub repository (owner/name): the project, its issues, and HACS. */
 depot?:string;
 /** Installed by HACS (not built into Home Assistant). */
 hacs?:boolean;
 /** A tip, when there is one. */
 astuce?:string;
};

const COVERS_WHY=[fr('Confort rattache chaque volet qu’elle pilote à la fenêtre de sa pièce, et sait ainsi si le volet est fermé parce que le soleil tape, parce que vous l’avez repris à la main, ou parce qu’elle est en pause.'),
 fr('Aujourd’hui, Confort ne fait que les reconnaître et les montrer ici, pièce par pièce. Ils serviront aux <b>conseils de chaleur</b> de l’été : ne pas conseiller « fermez le volet » quand elle s’en charge déjà, et dire quand le soleil chauffe la pièce malgré elle.')];
const COVERS_NEVER:[string,string]=[fr('Aucun volet commandé'),fr('Confort ne bouge aucun volet et ne change aucun de ses réglages. Il lit seulement ses entités, reconnues par leur intégration, jamais par leur nom.')];
const ALARM_READS:[string,string][]=[
 [fr('Absence ou vacances'),fr('Maison vide : aucune notification, et « Personne » à côté d’une pièce qui n’est pas confortable. Le niveau, lui, ne change jamais.')],
 [fr('Nuit'),fr('Vous dormez : aucune notification pour l’air, seulement ce qui ne peut pas attendre.')],
 [fr('Désarmée, ou armée en partie'),fr('Quelqu’un est là. Si tous les téléphones sont partis, Confort croit les téléphones : l’alarme a peut-être été oubliée.')]];

export const EXT_INFO:Record<string,ExtInfo>={
 hestia_weather:{auteur:'Hestia-FB',depot:'hestiaFB/hestia-weather-integration',hacs:true,
  resume:fr('La brique météo de Hestia-FB : le temps local, les prévisions, les vigilances et l’air.'),
  extension:[fr('Hestia Weather décrit le temps de votre maison : la mesure de votre station si vous en avez une, sinon les prévisions corrigées, heure par heure. Il donne aussi les rafales, la pluie, la pollution de l’air et la saison.')],
  pourquoi:[fr('Un geste dans une pièce dépend du dehors : on n’aère pas de la même façon par 2 °C, sous la pluie ou dans la tempête. Confort lit Hestia Weather <b>par son interface</b>, sans jamais lire ses réglages, pour toutes les pièces à la fois. Une brique par décision : Weather décrit le temps, Confort décide du geste.')],
  lit:[
   [fr('Température et humidité dehors'),fr('Quand refermer, une fenêtre oubliée par le froid, et le chiffre de dehors sur les cartes.')],
   [fr('Vent et rafales'),fr('« Quelques minutes suffisent » par vent fort, « Attendez que le vent tombe » dans la tempête.')],
   [fr('Pluie'),fr('Aérer par une fenêtre que la pluie n’atteint pas, ou attendre.')],
   [fr('Pollution de l’air'),fr('Ne pas conseiller d’ouvrir quand l’air dehors est mauvais.')],
   [fr('Station de la maison'),fr('Quand une mesure vient de votre station, elle passe avant les prévisions.')]],
  jamais:[fr('Une brique, une décision'),fr('Confort ne lit que ce que Weather publie pour les autres briques, jamais ses réglages, et ne lui envoie rien.')]},

 versatile_thermostat:{auteur:'jmcollin78',depot:'jmcollin78/versatile_thermostat',hacs:true,
  resume:fr('Le thermostat de chaque pièce, pour radiateurs, clims et vannes.'),
  extension:[fr('Versatile Thermostat crée un thermostat par pièce au-dessus de ce qui chauffe vraiment : un radiateur sur une prise ou un fil pilote, une clim, une tête thermostatique. Il dose la chauffe, gère des préréglages et réagit seul à une fenêtre ouverte ou au délestage.')],
  pourquoi:[fr('Confort juge le confort sur les mesures de la pièce, jamais sur la consigne ni le mode du thermostat : c’est l’affaire de Hestia Chauffage. Il a seulement besoin de savoir <b>si le chauffage tourne en ce moment</b>, et Versatile Thermostat le dit mieux qu’un thermostat ordinaire.')],
  lit:[
   [fr('Le chauffage tourne ou non'),fr('« Le chauffage tourne encore » sur une fenêtre oubliée, et « Le chauffage tourne » quand la pièce est fraîche.')],
   [fr('Le thermostat éteint'),fr('Une pièce dont le thermostat est coupé n’est pas dite « en chauffe ».')]],
  jamais:[fr('Rien n’est envoyé au thermostat'),fr('Ni consigne, ni préréglage, ni allumage. Le niveau de confort ne dépend jamais du thermostat ni de son mode.')],
  astuce:fr('Si un relais ou une vanne dit mieux que le thermostat quand le radiateur chauffe vraiment, choisissez-le comme témoin à côté du chauffage, dans la pièce.')},

 adaptive_cover_pro:{auteur:'jrhubott',depot:'jrhubott/adaptive-cover-pro',hacs:true,
  resume:fr('Des volets qui suivent le soleil, façade par façade.'),
  extension:[fr('Adaptive Cover Pro calcule la position de chaque volet selon la course du soleil et l’orientation de la fenêtre : il descend le volet juste assez pour garder le soleil dehors, et le remonte quand le soleil est passé. Une reprise à la main le met en pause pour un temps.')],
  pourquoi:COVERS_WHY,
  lit:[
   [fr('Marche et pause'),fr('S’il pilote le volet en ce moment, ou si une main l’a repris.')],
   [fr('Soleil en face'),fr('Si le soleil est devant la fenêtre, et de quelle heure à quelle heure.')],
   [fr('Position visée'),fr('Où il veut mettre le volet, et pourquoi.')]],
  jamais:COVERS_NEVER},

 cover_automatic:{auteur:'crandler',depot:'crandler/CoverAutomatic',hacs:true,
  resume:fr('Des volets pilotés par façade, règles et scénarios.'),
  extension:[fr('CoverAutomatic pilote les volets par façade : le soleil, la chaleur, l’heure, la présence. Ses règles et ses scénarios décident de la position, et il se met en pause quand on reprend un volet à la main.')],
  pourquoi:COVERS_WHY,
  lit:[
   [fr('Marche et pause'),fr('S’il pilote le volet en ce moment, ou si une main l’a repris.')],
   [fr('Soleil et ombrage'),fr('Si le volet est fermé pour le soleil, et jusqu’à quand.')],
   [fr('Position visée'),fr('Où il veut mettre le volet, et pourquoi.')]],
  jamais:COVERS_NEVER},

 cover_extender:{auteur:'Pulpyyyy',depot:'Pulpyyyy/cover-extender',hacs:true,
  resume:fr('Des modes, un verrou et l’ombrage pour les volets.'),
  extension:[fr('Cover Extender ajoute aux volets des modes (automatique, manuel), un verrou contre les ordres des automatisations, et un ombrage au soleil.')],
  pourquoi:COVERS_WHY,
  lit:[
   [fr('Mode et verrou'),fr('Si le volet suit l’automatique, ou s’il est tenu à la main.')],
   [fr('Ombrage'),fr('Si le volet est fermé pour le soleil.')]],
  jamais:COVERS_NEVER},

 wled:{auteur:'Aircoookie',depot:'wled/WLED',
  resume:fr('Des bandeaux LED, leurs effets et leurs segments.'),
  extension:[fr('WLED fait tourner un bandeau LED sur une petite carte Wi-Fi. Home Assistant l’ajoute de lui-même : une lumière par bandeau, une par segment, et ses effets (respiration, vague…) avec leur vitesse.')],
  pourquoi:[fr('Confort ne commande qu’une chose dans la maison : <b>la couleur d’une lumière</b>, pour dire son conseil sans regarder un écran. Avec WLED, chaque pièce peut avoir son segment, et un conseil qui presse peut respirer au lieu de rester fixe.')],
  lit:[
   [fr('Segments'),fr('Un segment par pièce, quand Réglages › Lumière dit « Pièce par pièce ».')],
   [fr('Effets et vitesse'),fr('Proposés pour chaque couleur de conseil ; la vitesse d’origine est remise ensuite.')]],
  jamais:[fr('Seulement la couleur du conseil'),fr('Confort allume la lumière choisie dans Réglages › Lumière, à la couleur du conseil, puis remet ce qu’elle faisait avant. Rien d’autre n’est changé dans WLED.')],
  astuce:fr('Coupez « Utiliser WLED » pour garder ses bandeaux comme des ampoules couleur ordinaires.')},

 alarmo:{auteur:'nielsfaber',depot:'nielsfaber/alarmo',hacs:true,
  resume:fr('Une alarme complète dans Home Assistant, avec ses modes absence, nuit et vacances.'),
  extension:[fr('Alarmo fait de Home Assistant une alarme : des capteurs, des modes (absence, nuit, vacances, maison), un code. Son panneau dit à tout moment comment la maison est armée.')],
  pourquoi:[fr('L’alarme sait mieux que personne si la maison est vide ou si l’on dort. Confort lit son mode pour <b>ne pas prévenir pour rien</b> : pas de notification dans une maison vide, pas d’alerte pour l’air la nuit.')],
  lit:ALARM_READS,
  jamais:[fr('Rien n’est envoyé à l’alarme'),fr('Ni armement, ni désarmement. Confort lit seulement le mode du panneau.')]},

 aegis_ajax:{auteur:'bvis',depot:'bvis/aegis-hass',hacs:true,
  resume:fr('Une alarme Ajax dans Home Assistant.'),
  extension:[fr('Aegis for Ajax relie une centrale Ajax à Home Assistant : un panneau pour la maison entière, et un par groupe.')],
  pourquoi:[fr('L’alarme sait mieux que personne si la maison est vide ou si l’on dort. Confort lit le panneau de la maison entière pour <b>ne pas prévenir pour rien</b> : un groupe armé ne veut pas dire que la maison est vide.')],
  lit:ALARM_READS,
  jamais:[fr('Rien n’est envoyé à l’alarme'),fr('Ni armement, ni désarmement. Confort lit seulement le mode du panneau.')]},
};

/** HACS's page of a repository, opened in the user's Home Assistant. */
export const hacsLink=(repo:string)=>{const [owner,name]=repo.split('/');return `https://my.home-assistant.io/redirect/hacs_repository/?owner=${encodeURIComponent(owner)}&repository=${encodeURIComponent(name)}&category=integration`;};
