# Guide d’utilisation

Hestia Confort dit, pour chaque pièce, quoi faire et pourquoi. Ce guide explique comment le régler et comment lire ses conseils.

- [Premiers pas](#premiers-pas)
- [L’extérieur](#lextérieur)
- [Les pièces](#les-pièces)
- [Lire les conseils](#lire-les-conseils)
- [Le bilan du logement](#le-bilan-du-logement)
- [Fenêtres, chauffage, VMC, purificateur, volets](#fenêtres-chauffage-vmc-purificateur-volets)
- [Chaque pièce apprend](#chaque-pièce-apprend)
- [Pour vos automatisations](#pour-vos-automatisations)
- [La lumière du conseil](#la-lumière-du-conseil)

Un souci ? Voir le [dépannage](depannage.md).

## Premiers pas

1. Installez **Hestia Comfort** depuis HACS, puis redémarrez Home Assistant ([installation](../README.md#installation)).
2. **Paramètres → Appareils et services → Ajouter une intégration → Hestia Comfort.**
3. Ouvrez **Hestia-FB** dans la barre latérale, onglet **Confort**.
4. Hestia-FB propose toutes les pièces où il trouve une température. Décochez celles à ne pas suivre, puis créez-les d’un coup.
5. Réglez l’extérieur une fois, dans **Réglages généraux**.
6. Ajoutez la carte à un tableau de bord : **Ajouter une carte → Hestia Confort**.

Seule la température de la pièce est obligatoire. Chaque capteur ajouté rend les conseils plus justes.

Rien n’est enregistré avant **Enregistrer**. Vous pouvez revenir à chaque onglet avant.

### Le guide d’installation

Plutôt une question à la fois ? Le **guide d’installation** passe par les mêmes réglages, avec la raison de chacun.

- **Le guide de la maison** : le dehors, la maison (vitrage, volets, murs, plage de confort), le sommeil, vos habitudes, le nombre de conseils et la lumière du conseil.
- **Le guide d’une pièce** : la température et l’humidité, l’air, la présence, les fenêtres et portes (un écran par ouvrant), le chauffage, la VMC et les équipements, puis la pièce elle-même.

On l’ouvre depuis la vue d’ensemble (bloc « Guide d’installation »), la page **Pièces** (« Ajouter avec le guide »), une pièce (« Ouvrir le guide ») ou **Réglages** (« Le guide de la maison »). Le guide utilise le même brouillon que les onglets : rien n’est enregistré avant sa dernière étape. Les réglages fins (durées des conseils, poêle, « Différent du foyer ») restent dans les onglets et dans Réglages.

## L’extérieur

L’extérieur se règle une seule fois, dans **Confort → Réglages généraux**. Il sert à toutes les pièces.

### Avec Hestia Weather

Si [Hestia Weather](https://github.com/hestiaFB/hestia-weather-integration) est installé, choisissez **Hestia Weather** puis votre lieu.

Confort reprend alors, sans rien à choisir :

- la station de votre lieu : température, humidité, pluie, vent, soleil ;
- les prévisions : « Refermez avant la pluie », « Aérez vers 22 h », fraîcheur de la nuit ;
- les vigilances et les orages ;
- la qualité de l’air du jour.

Les mesures sont seulement affichées, avec leur valeur du moment. Pour en changer : changez la station dans Hestia Weather, ou choisissez **Vos propres capteurs**.

**La liaison se règle des deux côtés.** Dans Hestia Weather 2.9.0 ou plus récent, **Réglages → Extensions → Hestia Confort** : un interrupteur relie le lieu à Confort. Choisir **Vos propres capteurs** dans Confort la coupe aussi côté Weather. Les deux disent toujours la même chose. Coupée, Confort garde les capteurs du dehors comme les siens, sans l’air de Hestia Weather.

L’air du dehors suit la source choisie dans Hestia Weather : Atmo France ou une station WAQI. Changez-la dans Weather : Confort suit. Il faut Hestia Weather 2.5.7 ou plus récent. Dans Confort, seul le niveau de prudence se règle. Pour ne pas tenir compte de l’air, désactivez la qualité de l’air dans Hestia Weather.

### Avec vos propres capteurs

Choisissez **Vos propres capteurs**, puis le capteur de chaque mesure ; sa valeur du moment s’affiche à côté. Toutes sont facultatives :

| Mesure | À quoi elle sert |
| --- | --- |
| Température et humidité | Savoir si l’air du dehors rafraîchit ou assèche |
| Pluie (en mm/h, la pluie en cours) | Faire refermer les fenêtres exposées |
| Rafales | Ne rien laisser ouvert par vent fort |
| Direction du vent | Dire quelles fenêtres ouvrir pour faire traverser l’air |
| Ensoleillement (W/m²) | Repérer le soleil qui chauffe une façade |
| Qualité de l’air | Éviter d’aérer quand l’air du dehors est mauvais |

Pour la qualité de l’air, trois choix : **Atmo France**, l’indice de **Hestia Weather**, ou aucune.

L’indice du jour est une précaution. Il ne mesure pas l’air devant vos fenêtres.

Une mesure absente reste inconnue : Hestia-FB conseille quand même et le dit sur la carte.

## Les pièces

Le menu de gauche de l’onglet **Confort** a trois pages :

- **Accueil** se lit seulement : vos pièces et leur apprentissage, l’état des extensions, les versions et les liens utiles. Appuyez sur une pièce pour voir son bilan.
- **Bilan du logement** : la note de confort sur douze mois ([plus bas](#le-bilan-du-logement)).
- **Réglages généraux** : tout ce qui se modifie. **Modifier** ouvre les réglages d’une pièce ; **Ajouter une pièce** propose vos pièces Home Assistant pas encore suivies, ou une pièce libre.

La rubrique **Extensions** des Réglages généraux a trois parties :

- **Extensions officielles Hestia-FB** : Hestia Weather, ou vos propres capteurs pour le dehors ([L’extérieur](#lextérieur)).
- **Extensions tierces** : Versatile Thermostat, Adaptive Cover Pro et Alarmo. Chacune dit à quoi elle sert, dans quelles pièces, et a un interrupteur. Coupée, elle n’est lue dans aucune pièce, et les réglages des pièces le disent.
- **Détectées, pas encore lues par Confort** : les intégrations de votre Home Assistant qui pourraient aider, Scheduler par exemple. **Demander** ouvre une demande toute prête sur GitHub ; rien n’est envoyé sans vous.

![Les extensions dans les Réglages généraux : officielles, tierces avec leur interrupteur, et détectées à proposer](images/hestia-comfort-extensions.png)

![Les réglages d’une pièce : l’onglet Ouvertures](images/hestia-comfort-reglages.png)

### Hestia-FB part de vos pièces Home Assistant

Vous avez déjà rangé vos appareils par pièce dans Home Assistant ? Hestia-FB s’en sert. Presque tout est prérempli.

- **Les pièces** : Hestia-FB propose chaque pièce Home Assistant qui a un thermomètre. Vous cochez, il les crée d’un coup.
- **Les capteurs** : pour chaque mesure, il propose ceux de la pièce. Un capteur compte s’il est rangé dans la pièce, lui ou son appareil.
- **La température et l’humidité de la pièce** : si vous les avez choisies dans Home Assistant, Hestia-FB les prend en premier.
- **L’étage** : celui de la pièce dans Home Assistant.

Vous vérifiez, vous gardez, vous changez. Rien n’est choisi sans vous.

Plusieurs capteurs possibles ? Hestia-FB les montre tous et vous choisissez.

Un capteur d’une autre pièce, ou d’un appareil dehors, demande une confirmation.

Un capteur mal rangé ? Corrigez sa pièce dans Home Assistant : Hestia-FB le proposera au bon endroit. Vous pouvez aussi choisir n’importe quel capteur avec le sélecteur de Home Assistant.

Une pièce ajoutée plus tard dans Home Assistant apparaît dans **À améliorer** : « Bureau pas encore suivie ».

Hestia-FB ne devine rien d’un nom : il suit le rangement de Home Assistant et la nature des capteurs.

### Pièce libre

Une pièce sans pièce Home Assistant : « Étage », « Suite parentale »… Vous choisissez les capteurs et, si besoin, l’étage.

Les pièces extérieures (Jardin, Terrasse…) ne sont pas proposées comme pièces.

### Six onglets par pièce

Chaque pièce a six onglets, détaillés ci-dessous. Le cadre **À quoi sert cette étape ?** explique chacun.

### Température

- La température : la seule mesure obligatoire.
- L’humidité : facultative, elle repère un air humide ou sec.
- Votre plage de confort : 20 à 24 °C l’hiver, jusqu’à 26 °C l’été par défaut.
- La plage d’été arrive en douceur, quand les 7 derniers jours se réchauffent.
- La plage d’humidité : minimum 40 % et maximum 60 % proposés, réglables pour chaque pièce. Le maximum déjà choisi est conservé.

Un écart jusqu’à 3 points reste discret : « Légèrement humide » ou « Légèrement sec », sans compter la pièce parmi celles à surveiller pour ce seul écart. Entre 3 et 10 points, la carte indique « Air humide » ou « Air sec » ; au-delà de 10 points, « Très humide » ou « Très sec ». Ce sont des paliers d’affichage Hestia-FB, pas des seuils sanitaires. À 60,6 % avec un maximum de 60 %, la carte indique donc « Légèrement humide ».

L’état affiché suit la mesure actuelle, même après une humidité plus élevée. Une amélioration et un écart durable sont précisés dans « À savoir ». Le conseil reste lié à un geste utile : ouvrir n’est pas conseillé pour un léger dépassement seul, et un risque estimé sur les murs froids reste expliqué séparément. Pour un air sec, la carte précise si l’air extérieur assécherait davantage ou pourrait augmenter l’humidité ; sans mesure extérieure, elle ne suppose aucun effet.

### Ouvertures

Pour chaque fenêtre ou porte qui donne dehors :

- son contact (ouvert ou fermé) ;
- son exposition : N, NE, E, SE, S, SO, O, NO ;
- son type : fenêtre, porte-fenêtre, vasistas, porte ;
- s’il est abrité par une avancée de toit ou un balcon ;
- son volet : aucun, manuel ou connecté ([les volets](#volets)).

Les dimensions sont facultatives. Elles affinent l’ombre et la durée d’aération.

Depuis la 3.5.0b1, l’angle exact d’un côté se dit une fois dans « Ma maison » (par exemple sud à 172°). Chaque fenêtre de ce côté le prend, et sa page le montre « d’après Ma maison ». Dans une pièce où la fiche ne donne qu’un côté, une fenêtre sans exposition prend ce côté. L’**Angle précis** de « Pour aller plus loin » reste pour un côté que la fiche ne mesure pas, et Confort le recopie alors dans la fiche.

Pas de contact dans une pièce, et c’est voulu (un garage, une pièce jamais aérée) ? Cochez **Pas de contact de fenêtre ici, c’est voulu** : la suggestion « ouvrants non mesurés » disparaît pour cette pièce.

### Air intérieur

Tout est facultatif :

- **CO₂** : aérer ferait du bien à 800 ppm, aérer à 1 000, attention à 1 500.
- **Particules fines PM2.5** : signalement à 15 µg/m³.
- **COV** : un seuil seulement si votre capteur est reconnu (indice 150 pour une IKEA VINDSTYRKA).
- **Purificateur** et **Ventilation (VMC)**, avec sa grande vitesse si elle en a une.

Chaque seuil est expliqué avec ses sources : [les repères](SEUILS.md).

### Présence

Des détecteurs de présence ou de mouvement, facultatifs.

Une pièce vide adapte ses conseils. Son suivi continue : une fenêtre ouverte reste signalée.

Un détecteur de mouvement silencieux ne prouve pas que la pièce est vide. Délai avant de la considérer vide : 5 minutes par défaut. Pendant ce délai, la carte dit « personne depuis 3 min ».

**Personnes de la pièce** : cochez les personnes de Home Assistant à qui sert la pièce. Une pour une chambre, plusieurs pour une pièce commune. La pièce compte comme vide quand elles sont toutes absentes, même si d’autres sont à la maison : pas de « Rallumez le chauffage » dans la chambre de quelqu’un qui est parti, et un avertissement si sa fenêtre est restée ouverte. Sans case cochée, toute la maison compte.

**Alarme** : Alarmo est reconnu tout seul. Pour ne pas en tenir compte, coupez-le dans **Réglages généraux → Extensions**. Armée en absence ou en vacances, la maison est vide, et une fenêtre ouverte devient urgente : « Refermez ». En mode nuit, une fenêtre ouverte est signalée, sauf celle que vous avez dit laisser ouverte exprès pour dormir au frais.

### Chauffage

**Pièce chauffée**, en tête de l’onglet : éteint, Hestia-FB ne conseille jamais de réchauffer la pièce et ne lit pas son chauffage. Le thermostat et ses réglages s’effacent ; ils sont gardés si vous le rallumez.

Ensuite, le thermostat ou la vanne de la pièce. Hestia-FB sait alors si le chauffage tourne. Il évite de conseiller d’ouvrir pendant qu’il chauffe.

**Quand conseiller de rallumer** : sous le minimum de la pièce, Hestia-FB le dit d’abord dans « À savoir ». « Rallumez le chauffage » n’apparaît que si la pièce reste plus bas que la **tolérance** (1 °C par défaut, de 0 à 5 °C) pendant 30 minutes, avec quelqu’un à la maison et le chauffage coupé, et qu’elle ne se réchauffe pas d’elle-même (le soleil, par exemple).

Un thermostat qui ne dit pas ce qu’il fait (sans « action » dans Home Assistant) est au moins lu « coupé » quand son mode est arrêt.

**Indicateur de chauffe** (facultatif) : pour un thermostat qui ne dit pas s’il chauffe, choisissez ce qui le dit à sa place : une vanne, un relais, un état de marche. Un capteur oui/non, un `input_boolean` ou un capteur qui dit `heating`, `open`, `on` (en marche) ou `idle`, `close`, `off` (au repos) conviennent. Il peut venir d’un autre appareil que le thermostat.

« Chauffage observé » se lit alors dans cet ordre :

| Situation | Chauffage observé |
|---|---|
| Thermostat indisponible | Inconnu |
| Thermostat en mode arrêt | Arrêté |
| Indicateur en marche / au repos | Chauffe en cours / Au repos |
| Indicateur muet ou absent | l’action du thermostat (`hvac_action`), sinon Inconnu |

L’attribut `source` de « Chauffage observé » dit d’où vient l’état : `indicateur`, `hvac_action` ou `mode`. L’apprentissage du chauffage suit aussi l’indicateur.

**Avec Versatile Thermostat**, reconnu tout seul, l’onglet montre ses consignes et propose de prendre sa **consigne comme minimum** de la pièce (coché par défaut) : le minimum suit ce que le thermostat vise, en confort ou en éco. Une pièce à 18 °C quand il vise 17 °C en éco n’est donc pas « trop fraîche ». Le hors-gel protège sans être un confort : la température confort reste alors le minimum, mais Hestia-FB ne demande pas de rallumer. Hestia-FB lit aussi :

- pourquoi il est arrêté : seul un arrêt à la main appelle « Rallumez ». Arrêté par une fenêtre ouverte, par son arrêt automatique, un mode central ou un délestage, il repartira seul : la carte l’explique ;
- son préréglage : en éco, hors-gel ou absence, une pièce plus fraîche est voulue, Hestia-FB ne demande pas de rallumer ;
- la pente de la température, tant que le jumeau de la pièce apprend ;
- la présence ou le mouvement qu’il suit, pour une pièce sans détecteur à elle ;
- la fenêtre ouverte qu’il détecte, dite dans « À savoir » quand aucun contact de la pièce ne le dit.

Il ne commande rien.

### La pièce

- Le nom de la pièce et sa pièce Home Assistant.
- L’étage : repris de Home Assistant, ou à choisir pour une pièce libre.
- **Même air** : cochez les pièces ouvertes sur celle-ci, sans mur ni porte entre elles (un salon ouvert sur sa cuisine). Leurs fenêtres comptent pour les deux, elles n’ont qu’une carte, et jamais deux gestes contraires. Depuis la 3.4.0b2, cela se dit dans « Ma maison » (« Relier deux pièces ouvertes ») pour une pièce rattachée à une zone Home Assistant ; la page de la pièce le montre, avec sa case « Pièce chauffée », sa surface et sa hauteur. Les cases restent dans Confort pour une pièce libre, sans zone.
- Les réglages avancés, facultatifs : rafales (45 km/h), gel (1 °C), soleil sur une façade (250 W/m²), faible lumière (100 lux), ancienneté des mesures (3 h).

Un capteur à vérifier demande une confirmation. Elle est retenue ensuite.

## Lire les conseils

Un conseil n’est pas une certitude. Hestia Confort apprend chaque jour comment réagit chaque pièce, et se trompe parfois, surtout les premiers jours. Fiez-vous aussi à ce que vous sentez, et signalez un conseil faux avec **Ce conseil ne va pas**.

### La carte d’une pièce

**En haut, le conseil.** Quelques mots, puis la raison :

> **Aérez 45 min vers 14 h 30**
> L’humidité devrait passer à 62 % au lieu de 70 %.

À droite, un pictogramme. En dessous, la fenêtre à ouvrir ; quand la pièce en a plusieurs, la partie à ouvrir (« côté Cuisine »).

**Un geste au plus par créneau.** La journée a trois créneaux, réglés sur vos habitudes : le matin (du réveil à midi), l’après-midi (jusqu’au soir) et le soir (jusqu’au coucher). Au début de chaque créneau, Hestia-FB choisit pour chaque pièce le geste qui aide le plus, et son meilleur moment, à la demi-heure près. Ce geste ne change plus pendant le créneau. Le geste de la nuit est dit le soir : « Cette nuit, pensez à… ».

**Les urgences, à toute heure.** Quand une mesure dépasse nettement sa limite, la carte le dit tout de suite, avec la mesure : « CO₂ 1 450 ppm : l’air redevient sain en 15 min ». Elles comptent le CO₂ (au-dessus de 1 400 ppm), les particules fines (au-dessus de 25 µg/m³), les COV (au-dessus de l’indice 250) et l’humidité très au-dessus de la normale de la pièce. Une urgence dure tant que la mesure n’est pas redescendue (sous 1 100 ppm, 15 µg/m³, l’indice 150). Si personne ne la suit en 45 minutes, elle se met de côté deux heures, sauf si la mesure s’aggrave.

**À quel point il est sûr.** « L’humidité devrait passer à 62 % » : le moteur l’a déjà vu marcher dans cette pièce. « pourrait » : pas encore. « sans doute » : le moteur n’en est pas tout à fait sûr. Depuis la 3.5.0b2, un geste n’est demandé que si son effet est prouvé dans la pièce. Sinon, la mesure est dite dans « À savoir », par exemple « COV élevé (420) : aérer n’a pas encore montré d’effet ici ». Une pièce prouve un geste en le montrant : sur des aérations passées, les vôtres comprises, ou pendant celle en cours.

**La couleur** dit s’il y a quelque chose à faire :

| Couleur | Étiquette | Sens |
| --- | --- | --- |
| Bleu | Tout va bien | Rien à faire |
| Bleu | Au mieux | Une mesure hors de votre plage, mais aucun geste ne ferait mieux ; « À savoir » dit pourquoi |
| Bleu | En cours | Une aération suivie : la carte dit quand refermer |
| Vert | Bon moment | Le geste du créneau : « Aérez 45 min vers 14 h 30 » |
| Orange | À faire | Une urgence, ou une fenêtre à refermer maintenant |
| Rouge | Attention | La sécurité d’abord : « Fermez, il pleut », rafales, alarme armée |
| Gris | À vérifier, Démarrage | Mesures en chargement, absentes ou incomplètes |

Hestia-FB ne parle que pour un geste qui aide. Sinon : « Rien à faire », avec le prochain bon moment quand il y en a un.

- **Aérer seulement si c’est mieux qu’attendre** : la durée d’aération est apprise pièce par pièce.
- **Pas d’« Aérez » en pleine nuit** : la carte attend le réveil et dit à partir de quelle heure aérer.
- **« Ouvrez pour réchauffer »** quand il fait nettement plus doux dehors qu’une pièce fraîche.
- **« Chauffez un peu plus »** quand des murs plus chauds suffisent à écarter la moisissure.
- **« Rallumez le chauffage »** pour une pièce nettement froide, chauffage coupé ([Chauffage](#chauffage)).

**Dessous, « À savoir »** : ce qui est utile à savoir, sans geste à faire, le plus important d’abord. Une idée par ligne : risque de moisissure sur les murs froids, air humide dehors, même air qu’une autre pièce, VMC en marche, résultat de la dernière aération (« humidité 76 → 70 % »). Il dit aussi les bonnes fenêtres à ouvrir, selon le vent, les façades et la taille des ouvrants ; une fenêtre où la pluie entrerait est écartée.

**« Aujourd’hui », sous le conseil** : la journée de la pièce. Ce qui est fait, avec ce que ça a donné, ce qui ne l’est pas (sans reproche), puis la suite heure par heure.

**Pendant l’aération**, la carte dit « Aération en cours », pourquoi, et quand refermer : « refermez vers 15 h 15 ». Puis « Laissez ouvert encore 10 min », et « Refermez ». Le conseil reste affiché jusqu’au bout, même si la fenêtre a été refermée puis rouverte dans les 3 minutes.

**La nuit**, une petite lune : pas d’aération proposée avant votre réveil. Une fenêtre ouverte ou un appareil allumé restent signalés.

**Le soleil d’hiver.** En saison de chauffe, quand un grand soleil est prévu sur une fenêtre, « À savoir » le dit comme un bonus de chaleur, avec ses heures selon l’orientation : « Grand soleil sur la fenêtre sud jusqu’à 16 h 35 : un bonus de chaleur ». Avec un volet connecté fermé : « ouvrez le volet pour en profiter ». Avec un volet sans capteur : « si les volets sont ouverts ». Rien quand la météo annonce un ciel nuageux.

**L’échelle de température** place la pièce dans votre plage :

- la bande bleue : votre plage du jour ;
- le trait sombre : le minimum et le maximum des dernières 24 h ;
- le rond vide : la température dehors.

**Les mesures** sont des tuiles : humidité, CO₂, fenêtres, soleil, chauffage, VMC… Une mesure hors de votre plage n’est encadrée en ambre que si un geste est conseillé.

**Détails** rassemble les sources, la tendance, l’apprentissage (« Séchage ») et ce qui manque.

Un appui sur une tuile de mesure ouvre son historique dans Home Assistant. Le bouton **i** explique le conseil.

### La carte du logement

C’est le format **Complète** de la carte Hestia Confort.

- Les conseils de toutes les pièces, le plus urgent d’abord, avec le nom de la pièce.
- **Bilan** : le confort, la chaleur, l’humidité et l’air du jour, de la semaine ou du mois.
- **Températures** : une ligne par pièce, avec votre plage.
- **Pièces** : la température et le geste de chaque pièce.
- **Détails** : par où commencer pour rafraîchir, l’air qui traverse, l’écart entre étages, le soleil qui entre.

Chaque section se replie d’un appui sur son titre, comme sur Hestia Weather.

Avec des étages Home Assistant, les pièces sont regroupées par étage. De plain-pied, tout est dans **Mon logement**.

Hestia-FB peut proposer deux fenêtres à ouvrir ensemble :

- sur deux façades opposées : l’air traverse ;
- sur deux étages : effet cheminée, même sans vent.

Il suppose que l’air passe librement entre les pièces. Il ne garantit pas le courant d’air.

### Choisir un format

Dans l’éditeur de la carte, choisissez d’abord le format.

Carte d’une pièce :

| Format | Ce qu’il montre |
| --- | --- |
| Pièce complète | Le bandeau conseil, puis En ce moment, Appareils, Bon à savoir et Détails, chaque section repliable |
| Tuile d’une pièce | Le conseil et ses pastilles ; elle se déplie d’un appui |
| Tuile dépliée | La même, ouverte au départ |
| Mini | Une ligne : le conseil et la température |
| Mesures | Les tuiles de la pièce, sans conseil |
| Alerte | Visible seulement quand un geste est conseillé |

Le logement, sur la même carte : complète, tuile du logement, liste des pièces, mini ou alerte.

Carte du bilan : résumé (la note, les thèmes et le conseil le plus important ; un appui ouvre le bilan complet) ou complet.

Un appui long sur une tuile ouvre la carte complète en fenêtre, une page de votre choix, ou rien. Sur mini et alerte, un simple appui suffit.

Ensuite, les réglages suivent les quatre sections de la carte, numérotées dans le même ordre :

1. **Bandeau conseil** : faire défiler les conseils, ce qui défile après le conseil (équipements en marche, meilleur moment plus tard), les repères de l’échelle de température, et le **graphique « Prochaines heures »** avec ses sujets (température, humidité).
2. **À savoir** : afficher ou non, les sujets gardés (humidité, chauffage, soleil, fenêtres, équipements, personnes et alarme, prévisions, apprentissage) et le nombre de lignes.
3. **Mesures** : afficher ou non, les rubriques dans l’ordre voulu, dépliées ou non au départ.
4. **Détails techniques** : afficher ou non, les lignes gardées (plage, créneau, fenêtres, volets, personnes, séchage, tendance, capteurs), dépliés ou non.

Puis l’apparence (animations, verre dépoli) et l’appui long. Pour une tuile, un premier groupe règle ses pastilles et ce qui s’ouvre d’un appui (échelle, graphique, mesures, détails) ; chaque section garde les réglages ci-dessus.

**Le graphique « Prochaines heures »**, sous l’échelle : la pièce sans le geste conseillé (en pointillé gris) et avec (en couleur), une frise qui dit quand. Son sujet suit le conseil : rafraîchir la nuit en été, aérer sans perdre la chaleur en hiver, laisser le soleil réchauffer, assécher. Quand la température et l’humidité ont chacune quelque chose à montrer, deux onglets : celui du conseil d’abord. Il n’apparaît que quand il aide ; c’est une tendance, pas une mesure.

La carte suit le thème de Home Assistant, clair ou sombre.

## Le bilan du logement

Le bilan dit si le logement a été confortable sur les **douze derniers mois**. Il est dans le menu de gauche de l’onglet **Confort**, sous **Accueil**, et sur la carte **Hestia Confort · bilan**.

![Le bilan du logement : la note, la chaleur, l’humidité et l’air, les conseils et la note de chaque pièce](images/hestia-comfort-bilan.png)

**La note, de A à E**, pour le logement et pour chaque pièce. Chaque heure est classée selon la norme européenne EN 16798-1 et reçoit des points : 100 en confort élevé, 75 en confort normal, 50 en confort modéré, 0 en dehors. La note est la moyenne, de 0 à 100 :

| Note | Points |
| --- | --- |
| A | 85 et plus |
| B | 70 à 84 |
| C | 55 à 69 |
| D | 40 à 54 |
| E | moins de 40 |

Une pièce est notée sur ce qu’elle mesure, le logement sur la moyenne de ses pièces. Il faut deux semaines de mesures pour noter un thème.

**Trois thèmes** : la chaleur, l’humidité et l’air, chacun avec sa note et ses graphiques. Une phrase résume le logement : « confortable toute l’année », « un peu frais l’hiver », ou son point faible.

**La fiche d’une pièce** : sa note mois par mois, et sa journée type l’hiver et l’été.

**Nos conseils** n’apparaissent que pour un problème qui dure : chauffer une pièce restée trop froide, faire tourner la VMC ou aérer une pièce trop humide, ouvrir la nuit après un été chaud. Rien quand tout va bien.

Le bilan lit l’historique de Home Assistant : les statistiques à long terme gardent les mois passés.

## Fenêtres, chauffage, VMC, purificateur, volets

Hestia-FB observe vos équipements. Il ne les commande jamais, sauf la lumière que vous lui confiez pour montrer le conseil ([La lumière du conseil](#la-lumière-du-conseil)).

### Fenêtres

- Une fenêtre qui s’ouvre apparaît sur la carte en une à deux secondes.
- Le conseil attend 30 secondes, pour ignorer un contact qui rebondit.
- **Pluie** : Hestia-FB fait fermer les ouvrants exposés. Ceux qui sont abrités peuvent rester ouverts.
- **Vent fort** : au-delà de 45 km/h de rafales, rien ne reste ouvert.
- **Gel** : pas d’aération prolongée sous 1 °C.
- **Soleil** : Hestia-FB signale la fenêtre ouverte par laquelle le soleil chauffe la pièce. En hiver, un grand soleil prévu est dit comme un bonus de chaleur.
- Avec le vent, il dit quelles fenêtres ouvrir pour faire traverser l’air.

### Chauffage

- La tuile Chauffage montre s’il chauffe, et son mode (hors gel, éco, confort…).
- Pendant qu’il chauffe, Hestia-FB limite l’aération.
- Un CO₂ élevé garde une aération courte : l’air doit quand même être renouvelé.

### VMC

- La tuile Ventilation dit si elle tourne, et si elle est en grande vitesse.
- Quand ouvrir la fenêtre sécherait peu, Hestia-FB propose plutôt : « Lancez la VMC ».
- Dans **Équipements**, choisissez son **Fonctionnement** :
  - **En continu** : une VMC classique. Sa petite vitesse ne s’arrête jamais ; « VMC conseillée » reste allumée.
  - **À la demande** : un extracteur, lancé quand il aide (air trop humide alors que dehors est plus sec, ou trop de CO₂). Jamais pendant la nuit de la pièce. Une heure de marche sans effet le met au repos deux heures, puis plus.
- **Turbo conseillé** : avec une grande vitesse, il s’allume pendant une douche (dans une pièce qui en a une) ou quand le conseil dit « Lancez la VMC rapide ». La nuit, une douche ne lance le turbo que 20 minutes.
- Une VMC arrêtée à la main pendant qu’elle était conseillée : vous avez raison, rien n’est redemandé pendant deux heures, sauf une nouvelle douche.

### Purificateur

- Il filtre les particules : un purificateur en marche est un remède en cours.
- Il ne retire pas le CO₂ : l’aération reste conseillée si le CO₂ monte.

### Volets

Chaque ouvrant peut avoir :

- **aucun volet** ;
- **un volet manuel** (bois, battant…) : Hestia-FB ne connaît pas sa position. Il conseille sous condition : « Si le volet est ouvert, fermez-le côté ouest » ;
- **un volet connecté** : Hestia-FB lit sa position, et son automatisme ou sa dérogation si vous les choisissez.

En été, Hestia-FB conseille de protéger les façades au soleil. En hiver, il dit le grand soleil comme un bonus de chaleur ; avec un volet connecté fermé : « ouvrez le volet pour en profiter ».

Avec une avancée de toit et ses dimensions, l’ombre est estimée. Sans dimensions, un modèle simple est utilisé.

Avec un « Obstacle en face » (une maison voisine, un mur, un grand arbre), Confort sait quand le soleil passe au-dessus. « Un peu » cache le soleil d’hiver du matin et du soir, « Beaucoup » tout le soleil d’hiver, « Presque tout » aussi le soleil du printemps et de l’automne. Le soleil haut de l’été passe au-dessus. L’obstacle compte sur toute la largeur de la façade.

### Avec Adaptive Cover Pro

Si [Adaptive Cover Pro](https://github.com/jrhubott/adaptive-cover-pro) pilote un volet, Hestia-FB le reconnaît dès que vous choisissez ce volet dans **Ouvertures**. Le panneau affiche alors « Piloté par Adaptive Cover Pro » et la liste de ce qu’il lit.

Ce que Hestia-FB lit tout seul :

| Dans Adaptive Cover Pro | Ce qu’en fait Hestia-FB |
|---|---|
| Integration Enabled, Automatic Control, Sun Tracking | Les trois allumés : Adaptive Cover Pro pilote, Hestia-FB ne vous demande rien. Un seul coupé : Hestia-FB reprend ses conseils et dit lequel. |
| Manual Override Detection, Dérogation manuelle | Vous avez repris la main : Hestia-FB la respecte. Détection coupée : Hestia-FB ignore ce signal. |
| Climate Mode | Coupé dans une pièce trop chaude : Hestia-FB signale qu’il ne ferme pas contre la chaleur. |
| Soleil devant | Plus précis que la façade seule : sans soleil devant la fenêtre, rien à fermer. |
| Début et fin du soleil | Pièce déjà trop chaude : « à fermer avant 13 h 50 », si Adaptive Cover Pro ne pilote pas. |
| Position cible, raison | Visibles dans les détails de la carte. |
| Orientation, largeur, hauteur de la fenêtre | Reprises pour le calcul du soleil et de l’ombre. Une valeur saisie dans Hestia-FB reste prioritaire. |

Une fonction qu’Adaptive Cover Pro laisse indisponible (par exemple le mode climat non configuré) est simplement ignorée : ce n’est pas une panne.

Sur la carte de la pièce, la tuile **Volet** donne la position et une courte note : « automatique », « automatique · soleil devant », « automatisme coupé », « à fermer avant 13 h 50 » ou « à la main jusqu’à 15 h 00 ».

Seule l’avancée de toit reste à saisir : Adaptive Cover Pro ne la connaît pas.

## Chaque pièce apprend

Une aération ne remplace jamais tout l’air. Chaque pièce sèche à sa façon.

Hestia-FB relit les ouvertures des 10 derniers jours. Il retient, pour chaque pièce :

- à quelle vitesse elle sèche ;
- l’humidité qui reste ;
- l’humidité qui revient après la fermeture.

Les nouvelles aérations s’ajoutent ensuite, jusqu’à 90 jours.

Ce que ça change :

- **Une promesse réaliste** : « 76 % d’humidité, environ 70 % après l’aération ».
- **La durée de la pièce** : 20 min dans une buanderie qui sèche vite, une heure dans une chambre qui sèche mal.
- **Pas de geste inutile** : si aérer ne gagne presque rien, Hestia-FB ne le demande pas. Il propose la VMC si la pièce en a une.
- **Le bon moment** : « Aérez vers 22 h » quand l’air du soir sera plus sec (avec Hestia Weather).
- **Les murs** : le jumeau apprend aussi la masse de la pièce, qui suit l’air en quelques heures. Dix minutes d’aération refroidissent l’air, pas les murs ; une nuit entière, oui.
- **La nuit simulée** (avec Hestia Weather, d’après la méthode de [NADIR](https://solal3105.github.io/NADIR2/methodologie.html), de Solal Gendrin ([son dépôt](https://github.com/solal3105/NADIR2))) : quand la pièce a chaud, Hestia-FB simule les 30 prochaines heures, fenêtres fermées puis ouvertes aux bons moments. Il pèse le soleil qui entrerait volets relevés contre l’air frais, n’ouvre ni sous la pluie ni sous votre minimum. « À savoir » dit alors : « Cette nuit : ouvrez de 22 h à 7 h · 1,8 °C de mieux demain au plus chaud », et signale un air humide. Fiable à l’heure près, pas à la décimale.

Dans **Détails**, la ligne **Séchage** dit sur combien d’aérations la pièce a appris.

### Apprentissage optimal

Hestia-FB rejoue chaque jour les prévisions de la pièce sur les dernières 24 heures. L’apprentissage est **optimal** après 7 jours de mesures, quand ces prévisions tiennent à ±0,5 °C et ±3 % d’humidité.

Chaque nuit, la pièce refait sa carte d’identité : sa normale (une pièce humide par nature n’a plus de conseil chaque jour pour son humidité), son isolation, son chauffage. Le conseil dit à quel point il est sûr : « devrait » pour un effet déjà vu dans la pièce, « pourrait » sinon. Les premiers jours, Hestia-FB conseille peu : il attend d’avoir vu chaque geste marcher chez vous.

Chaque aération conseillée et suivie est mesurée : la carte montre son résultat pendant 24 h, l’accueil Confort le bilan de la semaine.

Quand l’humidité d’une pièce monte souvent à la même heure, ou qu’une fenêtre reste ouverte la nuit, l’accueil pose une question : Oui, Non ou Je ne sais pas. Une cause n’est jamais devinée : seul un « Oui » la nomme.

L’accueil Confort montre où en est chaque pièce : optimal, en cours, à affiner ou à vérifier, avec ce qui lui reste à apprendre et la précision de ses prévisions.

Pour apprendre, une pièce a besoin :

- d’un contact de fenêtre ;
- de sa température et de son humidité ;
- de la température et de l’humidité du dehors (à défaut, les prévisions des jours passés) ;
- de l’historique de Home Assistant (l’enregistreur, actif par défaut).

Une ouverture de moins de 10 minutes ne compte pas. Avant d’avoir appris, Hestia-FB suppose une pièce ordinaire, avec prudence.

**L’apprentissage reste à 0 % ?** Il manque alors une de ces mesures, ou son historique. Confort le dit, avec ce qu’il faut régler : sur la page d’accueil de l’onglet Confort (« points à régler »), sur la page Apprentissage de la pièce, sur la carte (« Apprentissage arrêté ») et dans **Paramètres › Réparations**. Le capteur « Apprentissage » de la pièce le porte aussi, dans son attribut `bloque`. Les causes les plus courantes :

- **Un lieu Hestia Weather sans station.** Depuis le moteur 3.23.0, la pièce apprend quand même, avec les prévisions d’Open-Meteo des jours passés (« Appris avec les prévisions »). C’est moins fin qu’un vrai capteur du dehors (une station, un thermomètre au nord) : pour mieux, choisissez une température et une humidité extérieures dans **Extérieur**. Seule la position arrondie au dixième de degré part vers Open-Meteo, comme pour les prévisions.
- **Un capteur exclu de l’historique** (`exclude` ou `include` du `recorder:` dans `configuration.yaml`) : retirez-le des exclusions.
- **Un historique gardé moins de 3 jours** (`purge_keep_days`) : remettez 10, la valeur par défaut.

Sans humidité dans la pièce ou dehors, seule la température est apprise. Une fois réglé, le message part du panneau tout de suite, l’apprentissage démarre tout seul à son passage suivant (6 heures au plus), et la réparation disparaît alors.

### Participer à l’amélioration du moteur

Sur l’accueil Confort, **Participez à l’amélioration du moteur** prépare un rapport à télécharger : ce que le moteur a prévu et mesuré, ce que chaque pièce a appris, et les conseils signalés avec **Ce conseil ne va pas**.

- Le rapport est anonyme : les pièces deviennent « Pièce 1, Pièce 2… », les entités « entité 1, entité 2… ». Ni l’adresse du logement, ni les personnes, ni l’historique brut n’y figurent.
- Rien ne quitte Home Assistant tout seul : vous téléchargez le rapport, puis vous le joignez à une issue GitHub si vous le voulez.
- À côté du rapport, **Ce qui le rendrait plus utile** liste ce qui manque chez vous (un capteur, plus d’historique). Ces lignes nomment vos pièces : elles restent pour vous et ne vont pas dans le rapport.

## Pour vos automatisations

Les entités disent **exactement ce que dit la carte** : même conseil, même pastille, même couleur.

### Une pièce seule

| Entité | Ce qu’elle dit |
| --- | --- |
| **Conseil** | Le titre de la carte : Rien à faire · Aérez 10 min · Refermez · Lancez la VMC… En attributs : `geste` (stable, pour les automatisations), `precision` (la fenêtre visée, l’heure avant la pluie), `pastille` |
| **État** | La pastille, en valeur stable : `calm` (Tout va bien, En cours), `best` (Au mieux), `benefit` (Bon moment), `action` (À faire), `urgent` (Attention), `neutral` (À vérifier) |
| **Couleur** | La couleur de la carte, en `#rrggbb`. En attributs : `rgb_color`, et `hs_color` saturée pour une lumière |
| **Humidité** | Dans votre plage · Légèrement humide · Air humide · Très humide · (et sec) |
| **Apprentissage** | En % |
| **Chauffage observé** | Chauffe en cours · Au repos · Arrêté · Rafraîchit · Inconnu · Non configuré (attribut `source` : indicateur, hvac_action ou mode) |
| **Geste à faire** | Oui quand la carte demande un geste maintenant |
| **Aération conseillée** | Oui quand la carte dit d’ouvrir |
| **Fenêtres à refermer** | Oui quand la carte dit de refermer |
| **VMC conseillée** | Oui quand la petite vitesse de la VMC doit tourner : toujours en « En continu », quand elle aide en « À la demande » ([VMC](#vmc)) |
| **Turbo conseillé** | Oui pendant une douche, ou quand la carte dit « Lancez la VMC rapide » ; seulement dans la pièce qui a la grande vitesse |
| **Trop humide** | Oui au-dessus de votre plage d’humidité |

Valeurs de `geste` : `none`, `open`, `keep_open`, `close`, `keep_closed`, `later`, `ventilation`, `heat`, `covers`, `check_outside`, `check_sensors`.

En diagnostic (masquées) : **Raison** (le terme du moteur), **Couverture des données**, et les prévisions du jumeau dans 1 h.

### Des pièces qui partagent le même air

« Salon · Cuisine » a son propre appareil, avec **Conseil**, **État**, **Couleur** et les quatre oui/non de geste.
Il porte aussi les mesures de la pièce où « Même air » est coché (« Humidité · Salon »…). L’autre pièce garde son appareil avec ses mesures : Humidité, Trop humide, Apprentissage, Chauffage observé.

### Mon logement

| Entité | Ce qu’elle dit |
| --- | --- |
| **Pièces demandant un geste** | Leur nombre ; leurs noms en attribut |
| **Conseil** | Le geste le plus important : « Chambre P : Lancez la VMC », ou Rien à faire |
| **Couleur** | La couleur de la pièce la plus importante |
| **Un geste à faire** | Oui dès qu’une pièce demande un geste |

### Exemples

Des LED aux couleurs de la carte :

```yaml
triggers:
  - trigger: state
    entity_id: sensor.mon_logement_couleur
actions:
  - action: light.turn_on
    target:
      entity_id: light.led_notification
    data:
      hs_color: "{{ state_attr('sensor.mon_logement_couleur', 'hs_color') }}"
```

La VMC qui suit le conseil :

```yaml
triggers:
  - trigger: state
    entity_id: binary_sensor.chambre_p_vmc_conseillee
actions:
  - action: "fan.turn_{{ trigger.to_state.state }}"
    target:
      entity_id: fan.vmc
```

Un message sur le téléphone à chaque nouveau conseil :

```yaml
triggers:
  - trigger: event
    event_type: hestia_comfort_conseil
actions:
  - action: notify.mobile_app_mon_telephone
    data:
      title: "{{ trigger.event.data.piece }}"
      message: "{{ trigger.event.data.titre }} — {{ trigger.event.data.phrase }}"
```

L’événement `hestia_comfort_conseil` part une fois par nouveau conseil d’un créneau, d’une urgence ou de sécurité, jamais pour « Rien à faire ». Ses données : `piece`, `famille` (`creneau`, `urgence` ou `securite`), `titre`, `phrase`, `a_essayer` (toujours vide depuis la 3.5.0b2), `nuit`.

Hestia-FB ne commande que la lumière du conseil : ces automatisations restent les vôtres.

## La lumière du conseil

Un bandeau WLED ou une ampoule couleur peut montrer le conseil, pour tout le logement ou pièce par pièce. Réglez-la dans **Extensions → Lumières**, ou dans l’onglet Notifications d’une pièce.

- Chaque état a sa couleur et son effet : bleu calme, vert qui respire pour un bon moment, orange pour un geste à faire, rouge qui clignote pour « Attention ».
- Vous choisissez quand elle peut s’allumer : la nuit ou non, seulement quand quelqu’un est là.
- C’est la seule chose que Hestia Confort commande.
