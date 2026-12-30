# Moteur de conseil — Changelog

Le moteur de conseil de Hestia Confort a son propre numéro de version, à part de celui de Confort. Il est affiché dans « Versions et liens » et écrit dans chaque conseil gardé.

Chaque version de Confort dit quelle version du moteur elle contient. Le détail technique de chaque version est dans [docs/dev/MOTEUR-VERSIONS.md](docs/dev/MOTEUR-VERSIONS.md).

## 4.0.2 — 30 décembre 2026

Dans Confort 4.0.0b3.

### Améliorations

- « Ma maison » dit si la maison est vide en journée. Confort ne garde que les heures.

## 4.0.1 — 30 décembre 2026

Dans Confort 4.0.0b2.

### Corrections

- L'alarme, puis les personnes, disent si la maison est vide. Les heures « Souvent vide » ne servent que si ni l'une ni les autres ne parlent.
- Quand tous les téléphones sont partis, la maison est vide. Avant, sans alarme armée, Confort ne le voyait pas.

### Améliorations

- L'alarme Ajax, par l'extension Aegis, est lue comme Alarmo.

## 4.0.0 — 27 décembre 2026

Dans Confort 4.0.0b1.

Un nouveau moteur, écrit de zéro. L'ancien apprenait, prévoyait et demandait des preuves avant de parler. Il pouvait ainsi taire un air très chargé. Le nouveau part des mesures, et d'elles seules.

### Nouveautés

- Le niveau de confort de chaque pièce : le pire de la température et de l'air. Les mêmes limites partout, rien à apprendre.
- L'humidité compte dans le niveau quand elle dure deux heures, « acceptable » au pire.
- « Personne » à côté du niveau quand la pièce est vide. Le niveau ne change ni pour ça, ni pour le mode du thermostat.
- La note de chaque nuit, dans chaque chambre, et la note de la semaine.
- « Aérez » regarde le vent et la pluie avant de parler, et « Fermez » ne le contredit pas tant que l'air n'est pas renouvelé.
- Le CO₂, les particules et les COV disent s'ils montent ou baissent depuis une demi-heure.
- Pendant une aération, le CO₂ dit quand refermer. Sans contact de fenêtre, une aération se voit à la baisse du CO₂.

### Ce qui change

- Six raisons de parler, dans cet ordre : la pluie, les rafales, une fenêtre oubliée au froid, l'air très chargé, la fumée, l'aération en cours.
- L'air est signalé à 1 500 ppm de CO₂ depuis dix minutes, avec deux rappels au plus au-dessus de 2 000. Une seule notification à la fois pour l'air de toute la maison.
- Une habitude (trois jours sur quatorze à la même heure) reste sur la carte et n'est notifiée que si elle est pire que d'habitude.
- La fumée est signalée à 35 µg/m³ depuis vingt minutes, ou à 100 µg/m³ pendant quatre des dix dernières minutes.
- Une mesure qui manque enlève un conseil, elle n'en crée jamais. Un capteur muet garde sa dernière mesure cinq minutes : ni le niveau ni le conseil ne changent à cause d'un redémarrage.
- « Laissez ouvert » attend deux minutes d'ouverture, sauf quand Confort a demandé d'aérer.

### Retiré

- L'apprentissage, les prévisions, la preuve de l'effet, les créneaux, « À essayer ».
- Les alertes d'humidité et de COV, les conseils de chauffage et de poêle.

Essayé sur 13 logements inventés pendant un an : aucune alerte manquée, une notification par semaine ou moins dans douze d'entre eux. Un appartement de six personnes à la VMC bouchée en a un peu plus de deux par semaine.

## 3.25.0 — 19 décembre 2026

Dans Confort 3.5.0b2.

### Ce qui change

- Une seule règle : un geste ne va dans la bannière que si son effet est prouvé dans la pièce. Prouvé veut dire que la pièce l'a montré, sur des aérations passées ou pendant celle en cours. Avant, il suffisait que les mesures du moment le laissent attendre.
- Cette règle vaut aussi pour les urgences. Une mesure au-dessus de son seuil qu'aucun geste n'a encore fait baisser dans la pièce n'est plus une urgence. Elle est dite dans « À savoir », par exemple « COV élevé (420) : aérer n'a pas encore montré d'effet ici ». Rien n'est caché, mais rien n'est demandé non plus. Du 6 au 19 décembre à la maison, le Salon · Cuisine a reçu 49 urgences COV, souvent à l'heure des repas. Les aérations y ont fait monter le COV au lieu de le faire baisser : −36 prévu, +20 mesuré.
- « À essayer » n'est plus montré. En 14 jours, 29 gestes avaient été proposés à essayer, et aucun n'a été fait.

## 3.24.1 — 4 décembre 2026

Dans Confort 3.4.0b3 et 3.4.0.

### Améliorations

- Une fenêtre peut avoir un « Obstacle en face » : une maison voisine, un mur, un grand arbre. Le moteur sait alors que le soleil bas de l'hiver reste derrière, et que le soleil haut de l'été passe au-dessus. Le soleil qui entre, la prévision, les heures de soleil et les volets en tiennent compte.

## 3.24.0 — 3 décembre 2026

Dans Confort 3.4.0b1.

### Améliorations

- Le moteur lit « Ma maison » : vitrage, murs, isolation, ventilation et nombre d'habitants. La réponse de la fiche passe avant celle de Confort.
- Une nouvelle pièce part de valeurs plus justes avant sa première nuit d'apprentissage : plus d'air du dehors avec une VMC (presque toute la chaleur rendue avec une double flux), plus ou moins de CO₂ et d'humidité selon le nombre d'habitants. Ce qu'une pièce a déjà appris ne change pas.

## 3.23.3 — 3 décembre 2026

Dans Confort 3.4.0b1, avec la 3.24.0.

### Corrections

- Le poêle n'est plus compté dans la prévision des autres pièces jusqu'au bout de la journée. Elles le suivent une heure, puis sa chaleur s'efface en une heure. Avant, une chambre annonçait jusqu'à 25,7 °C quand le poêle tournait le matin, pour 20,8 °C mesurés. La salle de bain avait le même défaut le soir.

## 3.23.2 — 3 décembre 2026

Dans Confort 3.3.0 (le moteur reste en bêta).

### Améliorations

- Une urgence pas suivie reste dite. Tant que la mesure est au-dessus de son seuil, la pièce montre « Toujours utile » en orange, avec le geste, au lieu de « Rien à faire ».
- Une urgence garde son premier geste, et le côté de la maison où ouvrir, tant qu'il fait encore au moins la moitié de ce que ferait le meilleur.
- Le poêle au-dessus de sa consigne n'est plus un geste sous 26 °C : c'est un fait dans « À savoir » (« 23,8 °C : le poêle chauffe toute la maison »). Un poêle chauffe toute la maison, pas seulement sa pièce. « Coupez le poêle » reste au-delà de 26 °C.

## 3.23.1 — 27 novembre 2026

Dans Confort 3.2.3b1.

### Améliorations

- Une urgence ne revient plus juste après une autre. Une fois une urgence finie (la mesure redescendue, ou l'aération faite), aucune autre n'est montrée pendant une heure, sauf si la mesure dépasse franchement son seuil (par exemple le COV au-dessus de 350 au lieu de 250). Le 27 novembre au Salon · Cuisine, les particules à 13 h 32 puis le COV à 13 h 42 faisaient deux demandes en dix minutes.
- La phrase sous « Rien à faire » garde son sujet au moins 30 minutes. Ses chiffres suivent toujours les mesures. Au Salon · Cuisine, elle changeait 11 à 20 fois par jour, entre le COV, la plage et « rien de mieux ».

## 3.23.0 — 25 novembre 2026

Dans Confort 3.2.0.

### Nouveautés

- Une maison sans capteur du dehors apprend quand même. C'est le cas d'un lieu Hestia Weather sans station. Les jours passés sont pris des prévisions d'Open-Meteo, heure par heure : température et humidité. Avant, ses pièces restaient à 0 % pendant des semaines (retour du forum, 25 novembre). C'est moins fin qu'un vrai capteur à la maison, et la pièce le dit. Un capteur choisi dans Extérieur passe toujours en premier.

## 3.22.6 — 23 novembre 2026

Dans Confort 3.1.4.

### Corrections

- Quand l'alarme est en mode absent, plus de geste de chauffage ni d'appareil : personne n'est là pour le faire. Le 23 novembre à la maison, « Remettez le chauffage à 20 °C » est resté de 8 h à 15 h, alarme en absent et chauffage mis en hors gel exprès. Avant, l'absence ne retirait que les fenêtres à ouvrir.
- Une urgence COV ou particules ne se contredit plus : « Aérez 20 min » dit « le COV retombe avant la fin », et plus « le COV retombe en 5 min ». Quand il faut plus longtemps, « le COV mettra plus longtemps à retomber », sans heure. Le 23 novembre, la même urgence a changé de phrase cinq fois en 25 minutes (« en 15 min », « vers 8 h 30 », « en 15 min », « vers 8 h 45 », « en 10 min »), parce que la prévision d'un capteur de COV bouge beaucoup.

## 3.22.5 — 21 novembre 2026

Dans Confort 3.1.2.

### Corrections

- La fenêtre ouverte compte depuis le moment où elle a bougé. Au Salon · Cuisine, le 21 novembre à la maison, la carte disait encore « Aérez » deux minutes et demie après l'ouverture.
- Dans un air partagé, la mesure la plus haute des pièces compte, et l'aération ouvre là où elle est prise. Le même jour, « Refermez, particules 9 µg/m³ » a été dit sur le capteur du salon, celui de la cuisine étant à 24.
- « Ouvrez aussi » (le courant d'air) est calculé avec les fenêtres refermées à la fin de l'aération habituelle, comme ne rien faire. Laissées ouvertes jusqu'au soir dans le calcul, elles coûtaient des heures de chauffage et le courant d'air n'était jamais proposé. Pendant une aération gardée, il est proposé à essayer quand il fait clairement mieux.
- Un créneau gardé par une version plus ancienne, sans ses mots « une fois le moment venu », est refait pour la suite du créneau (Chambre A : « vers 8 h 15 » encore lu à 10 h 57 après la mise à jour). « À essayer » a aussi ses mots une fois le moment venu.

## 3.22.4 — 21 novembre 2026

Dans Confort 3.1.1.

### Corrections

- « Prochain bon moment : cet après-midi vers 12 h » devient « Prochain bon moment : vers midi ». L'après-midi du moteur commence à midi, mais midi ne se dit pas « cet après-midi » (Chambre A, au labo le 21 novembre).

## 3.22.3 — 21 novembre 2026

Dans Confort 3.1.0b19.

### Corrections

- Une urgence ne s'efface plus pour revenir cinq minutes plus tard. Au Salon · Cuisine, le 21 novembre au labo, la carte a dit « Aérez 5 min », puis « Rien à faire » (« les particules repassent seules »), puis de nouveau « Aérez 5 min », fenêtres fermées ; les particules étaient encore hautes vingt minutes après. Le geste demandé reste tant qu'il ne fait pas pire que ne rien faire, jusqu'à ce que la mesure redescende vraiment.

## 3.22.2 — 20 novembre 2026

Dans Confort 3.1.0b19. Demande Hestia Weather 4.2 (le ciel de maintenant) ; avec une Weather plus ancienne, rien ne change.

### Corrections

- Le ciel de maintenant compte : si Hestia Weather voit un ciel nuageux, pas de « Grand soleil » pour l'heure en cours et les deux suivantes, même si la prévision heure par heure annonce du soleil. Le 20 novembre à 13 h 19, toutes les prévisions disaient « ensoleillé » de 14 h à 16 h sous un ciel gris.

## 3.22.1 — 20 novembre 2026

Dans Confort 3.1.0b19.

### Corrections

- Plus de « Grand soleil » par temps gris. Le 20 novembre après-midi, la carte l'annonçait au labo alors que Météo-France disait « nuageux » : la prévision chiffrée du soleil attendait 320 à 395 W/m², la station en a mesuré 100 à 150. Maintenant, une heure que Hestia Weather dit nuageuse, couverte ou à éclaircies ne compte pas comme du grand soleil. La prévision est aussi corrigée par ce que la station a mesuré, quand elle voit le soleil.

## 3.22.0 — 20 novembre 2026

Dans Confort 3.1.0b19.

### Ce qui change

- En saison de chauffe, le soleil est dit comme un bonus de chaleur, sans chiffre : « Grand soleil sur la fenêtre sud jusqu'à 16 h 35 : un bonus de chaleur ». Avant le soleil, « de 11 h à 16 h 35 ». La ligne apparaît quand un grand soleil est prévu sur les heures où il touche la fenêtre, selon son orientation, et part quand il n'y en a plus. Avec des volets sans capteur : « … si les volets sont ouverts ». Volet relié fermé : « … : ouvrez le volet pour en profiter ».
- Les chiffres de 3.21 (kWh de chauffage en moins, °C au coucher) sont retirés : ils venaient de ce que le moteur apprend de chaque pièce, trop incertain pour le soleil. La Chambre A, plein sud, n'avait jamais sa ligne : le moteur la croyait 30 fois moins sensible au soleil que la Chambre M, alors que le 19 novembre les deux ont pris presque autant (+0,8 et +1,0 °C).
- Hors saison de chauffe, rien ne change : le soleil est dit quand il réchauffe la pièce d'au moins 0,5 °C.
- Moins de calcul : en saison de chauffe, le soleil ne demande plus de simulation jusqu'au coucher.

## 3.21.2 — 20 novembre 2026

Dans Confort 3.1.0b19.

### Corrections

- Une pièce qui se réchauffe au soleil le dit de nouveau (« +0,8 °C dans la pièce »), même quand le soleil n'épargne pas de chauffage ce soir. En 3.21.0 et 3.21.1, la nouvelle règle avait remplacé l'ancienne au lieu de s'y ajouter.

## 3.21.1 — 20 novembre 2026

Dans Confort 3.1.0b19.

### Corrections

- La ligne du soleil s'affiche aussi dans une pièce plus chaude que sa consigne : le soleil n'y épargne pas de chauffage, mais il garde la pièce plus chaude jusqu'au coucher (« environ +0,6 °C au coucher »). Au labo, le 20 novembre à 9 h 43, aucune pièce n'en parlait.

## 3.21.0 — 20 novembre 2026

Dans Confort 3.1.0b19.

### Ce qui change

- En saison de chauffe, le soleil compte comme un gain dans « Bon à savoir » : « Soleil sur la fenêtre sud jusqu'à 16 h 35 : environ 0,6 kWh de chauffage en moins ce soir ». Avant, la ligne n'apparaissait que si le soleil réchauffait la pièce d'au moins 0,5 °C tout de suite, et la Chambre A exposée sud n'en parlait pas.
- Sans thermostat : « … : environ +0,4 °C au coucher ». Avec des volets sans capteur : « … si les volets sont ouverts ». Volet relié fermé : « … : ouvrez le volet pour en profiter (environ 0,6 kWh) ».
- Les gestes du bandeau ne changent pas. Au-dessus du maximum et en été, le soleil reste jugé comme avant.


Dans Confort 3.1.0b19.

### Ce qui change

- Pendant une aération lancée pour une raison (une urgence ou le bon moment du créneau), la carte garde cette raison et dit quand refermer : « Aération en cours · COV 268 · refermez vers 8 h 45 ». Elle ne dit plus « Rien à faire » tant que la raison n'est pas réglée. Raison réglée ou temps écoulé : « Refermez », avec ce que l'aération a fait (« Aérée 20 min : 67 % → 61 % »).
- Si le COV, le CO₂ ou les particules sont encore trop hauts à la fin, l'aération continue 5 minutes de plus, jusqu'à la plus longue aération de votre foyer.
- « Aérez » nomme la partie à ouvrir quand la pièce en a plusieurs : « Aérez 5 min côté Cuisine » pour le COV mesuré dans la cuisine. Le courant d'air (ouvrir aussi l'autre côté) vient en second, jamais en premier.
- La promesse du créneau ne bouge plus : « 55 % d'humidité une heure après l'aération au lieu de 70 % », au lieu d'une heure qui reculait toute la matinée.

### Corrections

- Une fenêtre ouverte compte comme une aération dès sa première minute passée, et la carte se met à jour aussitôt, au lieu d'attendre jusqu'à 5 minutes.
- Fenêtre refermée puis rouverte dans les 3 minutes : c'est la même aération, avec le même compte à rebours.
- Après un redémarrage de Home Assistant, l'aération en cours continue.
- Fenêtre ouverte, plus de « l'humidité repasse seule sous 60 % » : la phrase dit « fenêtre ouverte ».

## 3.19.4 — 19 novembre 2026

Dans Confort 3.1.0b18.

### Corrections

- Une urgence garde la durée qu'elle a demandée tant que cette durée aide presque autant. Exemple : au labo, le 18 novembre, la Chambre P a reçu « Aérez 30 min », puis 25, 20 et 25 min en 35 minutes.
- Pendant le créneau, la phrase reste sur le même sujet tant que le geste l'améliore. Exemple : au labo, le 18 novembre, « Aérez 30 min » en Chambre AL a parlé tour à tour de l'humidité et de la moisissure, 6 fois en une heure.
- Après une courte aération, le moment où l'air redevient sain est dit en heure : « Aérez 5 min : le COV devrait retomber vers 10 h », au lieu de « … en 30 min », qui semblait contredire les 5 minutes.

## 3.19.3 — 19 novembre 2026

Dans Confort 3.1.0b17.

### Corrections

- Sans capteur de température dehors, par exemple avec un lieu Hestia Weather sans station, le moteur prend la prévision pour le dehors. Avant, il ne donnait jamais de conseil et les cartes restaient sur « Conseil en attente », sans message d'erreur.
- Une carte qui n'a toujours pas de conseil après le démarrage dit pourquoi : « Pas de température du dehors » ou « Pas de température lue dans cette pièce », au lieu de « Le moteur redémarre » sans fin.

## 3.19.2 — 18 novembre 2026

Dans Confort 3.1.0b16.

### Corrections

- Sous « Rien à faire », la phrase ne change plus quand il se met à pleuvoir ou que la maison passe en mode absence. « Gardez fermé : il pleut » ne s'affiche que si la pluie empêche un vrai geste ; sinon, la pluie est dite dans « À savoir ». Exemple : le 18 novembre, la phrase a changé 6 à 8 fois par pièce, et 23 fois en Chambre P.
- « Humidité 78 % : normal pour cette pièce » reste affiché tant que l'humidité reste proche de sa normale, au lieu d'alterner avec « rien de mieux à faire ».
- Le conseil du créneau ne disparaît plus à cause de la pluie : pendant la pluie, la carte dit « Gardez fermé : il pleut », puis le même conseil revient quand elle s'arrête, sans nouvelle notification. Exemple : au labo, le 18 novembre, « Aérez 45 min » en Chambre A a laissé place à « Rien à faire » pour tout l'après-midi.
- Une urgence mise de côté ne revient pas avant une heure, même si la mesure monte. Exemple : le 17 novembre, l'alerte COV est revenue 11 minutes après, pour un pic de cuisine.

## 3.19.1 — 17 novembre 2026

Dans Confort 3.1.0b15.

### Corrections

- Les heures annoncées tombent sur la demi-heure. Exemple : « vers 12 h » au lieu de « vers 12 h 20 ».

## 3.19.0 — 17 novembre 2026

Dans Confort 3.1.0b14.

### Nouveautés

- La journée de la pièce sous le conseil : ce qui a été fait, avec ce que ça a donné (« Aérée 15 min : 68 % → 61 % »), ce qui n'a pas été fait, puis ce qui vient, heure par heure (« 15 h · Aérer 30 min, probable », le chauffage).
- Quand il n'y a rien à faire, la carte annonce le prochain bon moment : « Prochain bon moment : cet après-midi vers 15 h, aérer 30 min ».

### Corrections

- Le geste du créneau reste affiché jusqu'à la fin du créneau, avec une promesse toujours à jour. Exemple : le 17 novembre, « Aérez 10 min » de 7 h 04 avait disparu à 7 h 49.
- Une pièce humide par nature n'a plus de conseil chaque jour pour son humidité habituelle. Exemple : la Chambre P à 79 %.
- Des phrases simples : « COV encore élevé (387) : aérer 5 min aiderait, quand vous pourrez » au lieu de « « Aérez 10 min » en pause jusqu'à 10 h 45 ».

## 3.18.0 — 16 novembre 2026

Dans Confort 3.1.0b13.

### Nouveautés

- Le conseil vient par créneaux : un geste au plus par pièce le matin, l'après-midi et le soir, au meilleur moment du créneau, fixé à son début. Exemple : « Aérez 45 min vers 14 h 30 » reste affiché tel quel jusqu'à 15 h 15, puis disparaît s'il n'a pas été suivi.
- Les urgences restent à toute heure, sur une mesure : CO₂, particules fines, COV, humidité bien au-dessus de la normale de la pièce. Chacune est dite une fois, puis mise en pause 2 h si elle n'est pas suivie.
- Chaque pièce a sa carte d'identité, refaite chaque nuit : sa normale, son isolation, son inertie, son chauffage, ce que fait une aération, les habitudes du foyer. La Chambre P vit à 77 % d'humidité : c'est sa normale, les conseils en tiennent compte.
- Ce qui est permanent devient un conseil du logement. Exemple : « Humide en permanence : aérer ne suffira pas ».
- Un événement Home Assistant à chaque nouveau conseil, pour l'envoyer sur le téléphone.
- Une urgence dit sa mesure. Exemple : « CO₂ 1 450 ppm : l'air redevient sain en 15 min ».

### Corrections

- Plus de conseil qui part et revient : en 10 jours, 43 allers-retours sans fenêtre touchée.
- Sous « Rien à faire », la phrase garde son sujet.
- Une fenêtre ouverte moins d'une minute ne change plus le conseil.

## 3.17.1 — 15 novembre 2026

Dans Confort 3.1.0b12.

### Corrections

- Plus de « Refermez : il pleut » pour une fenêtre ouverte après la pluie. La pluie reste dite 30 minutes après la dernière goutte seulement pour une pièce fermée (« Gardez fermé »). Exemple : le 14 novembre à 16 h 21, trois chambres affichaient « Refermez » alors que la pluie s'était arrêtée à 16 h 03.
- Plus de « Coupez le poêle » dans une pièce encore sous sa plage. Exemple : le 14 novembre à 19 h 55, le Salon à 19,5 °C (plage à partir de 20 °C) était en train de chauffer pour le boost de 20 h 29.
- « Gardez fermé : le gel est annoncé » ne clignote plus la nuit en saison de chauffe.
- Le soir, en saison de chauffe, un geste doit faire deux fois plus de différence pour être proposé. Exemple : « Aérez 25 min » pour 4 points d'humidité, redemandé trois fois dans les chambres, n'est plus proposé.

## 3.17.0 — 13 novembre 2026

Dans Confort 3.1.0b11.

### Corrections

- En saison de chauffe, plus de « Ouvrez » ni de « Laissez ouvert » sans fin : une aération d'une durée précise, dont la carte annonce ce qui reste une heure après avoir refermé. Exemple : le 13 novembre, « Ouvrez » promettait 53 % à 11 h dans la Chambre A pour une fenêtre ouverte toute la matinée ; ouverte 25 minutes, la chambre est remontée à 65 %. Le rejeu annonce maintenant 65 %.
- Une fenêtre ouverte sans conseil est supposée refermée à la fin de l'aération habituelle du foyer (30 min par défaut), et non laissée ouverte jusqu'à midi.
- L'eau gardée par les murs, la literie et les meubles est suivie à chaque pas. Après une aération ou une douche, l'humidité qui remonte est prévue. Exemple : la Chambre M annonçait « sous 60 % vers 12 h », elle est restée à 64 % ; le rejeu prévoit maintenant 65 %.
- Le poêle au ralenti s'éteint dans les prévisions après 45 minutes à 0 %, comme le fait l'automatisation du foyer (réglage « poele_ralenti_min »).
- « Laissez ouvert » ne s'affiche plus quelques secondes à chaque passage par une porte-fenêtre.
- Une aération annoncée pour plus tard garde son heure tant qu'un autre moment n'est pas nettement meilleur (jusqu'à une heure d'écart).
- La phrase garde son sujet tant que le geste fait à peu près autant pour lui.
- Les rejeux de l'Atelier gardent la flamme minimale du poêle.
- Le jumeau d'humidité reste dans ce qu'une pièce peut faire : une pièce ne fait pas disparaître d'eau, ses murs échangent l'humidité en heures et non en minutes. Exemple : la Chambre AL avait appris qu'elle « absorbait » 150 g d'eau par heure ; au labo, la Buanderie promettait « 59 % au lieu de 71 % » pour 5 minutes d'aération, elle annonce maintenant une remontée à 68 %.

## 3.16.0 — 12 novembre 2026

Dans Confort 3.1.0b10.

### Corrections

- Le poêle au ralenti chauffe toujours. Quand son thermostat demande 0 % mais qu'il brûle encore, il compte pour environ un tiers de sa puissance, dans les prévisions comme dans l'apprentissage de nuit. Exemple : le 12 novembre, poêle à 0 % dès 13 h 07, et la Chambre M a pris 1,8 °C entre 12 h et 13 h 30.
- Sous une pluie fine, « Gardez fermé : il pleut » reste 30 minutes après la dernière goutte. Avant, il s'allumait et s'éteignait 6 fois en 3 heures dans toutes les pièces.
- Le soir, une pièce chauffée n'affiche plus « Ouvrez » sans durée : seulement une aération courte, si elle aide vraiment. Exemple : 3 soirs de suite, « Ouvrez » dans les chambres n'a jamais été suivi.
- « Aérez 25 min » ne devient plus « Aérez 10 min vers 21 h 30 » cinq minutes plus tard.
- La phrase garde vraiment son sujet 30 minutes sous le même conseil.

## 3.15.1 — 12 novembre 2026

Dans Confort 3.1.0b9.

### Nouveautés

- Quand le poêle chauffe, « À savoir » signale une pièce nettement plus froide que le reste de la maison. Exemple : « 1,8 °C sous la moyenne de la maison (21,2 °C) : le poêle chauffe peu cette pièce ». Si le poêle devrait bien la chauffer, la carte demande plutôt : « porte fermée, radiateur dégagé, sonde bien placée ? ». L'écart minimal est un réglage du foyer, 1,5 °C par défaut.

## 3.15.0 — 11 novembre 2026

Dans Confort 3.1.0b8.

### Corrections

- L'humidité de l'air dehors est prise sur votre station, plus seulement sur la prévision. Exemple : le 11 novembre à 15 h 47, la prévision disait 91 %, la station 78 %, et le Salon affichait « Refermez » pour rien.
- La chaleur du poêle dans les autres pièces suit sa vraie courbe : fort à l'allumage, puis au ralenti. Exemple : à midi, la Chambre M annonçait 24,8 °C à 15 h ; il a fait 21,8 °C.
- Un conseil non suivi et mis en pause est dit comme tel : « « Ouvrez » en pause jusqu'à 22 h 35 : 75 % d'humidité au lieu de 80 % ». Avant, la carte disait « aucun geste ne ferait vraiment mieux », ce qui était faux.
- « À savoir » ne contredit plus le conseil. Exemple : « Aérez 30 min vers 19 h » s'affichait avec « Dehors, l'air est aussi humide qu'ici : aérer n'assèche pas ». Il dit maintenant « Vers 19 h, l'air dehors sera plus sec qu'ici : le bon moment pour aérer », ou rien.
- Une aération n'est comptée comme faite que si la fenêtre est restée ouverte au moins la moitié du temps demandé (5 min au moins). Exemple : 2 minutes pour « Aérez 20 min » ne comptent plus.

### Améliorations

- L'apprentissage de nuit juge aussi chaque pièce sur 8 heures, pas seulement sur 1 et 3 heures. Exemple : la Chambre P annonçait 89 % d'humidité à 7 h, il y en a eu 82 %.
- « À essayer » garde le même texte tant que c'est le même geste. Avant, « le COV devrait retomber en 15, 30, 45, 75 min » changeait toutes les 5 minutes.
- « Aérez … vers … » garde son heure et sa durée tant qu'elles restent bonnes. Avant : « 15 min vers 19 h 45 », puis « 20 min vers 19 h 50 », puis « 20 min vers 20 h 10 » en dix minutes.
- La phrase garde son sujet au moins 30 minutes sous le même conseil. Avant, la température et l'humidité se relayaient plusieurs fois par heure.

## 3.14.1 — 10 novembre 2026

Dans Confort 3.1.0b7.

### Corrections

- Un poêle qui attend qu'on confirme son allumage n'est plus compté comme allumé. Exemple : le 10 novembre à 17 h, le poêle n'a jamais démarré, mais le Salon à 19 °C annonçait « 21,7 °C à 20 h » et la Chambre M « 23,1 °C ». Les prévisions de la maison se font maintenant sans lui, jusqu'à ce qu'il chauffe vraiment.
- L'apprentissage de nuit ne compte plus ces demandes du poêle restées sans allumage.
- La chaleur du poêle partagée entre les pièces ne dépasse plus 100 %. Elle dépassait 128 % : la salle de bain, par exemple, en recevait plus d'un quart.
- La nuit, la VMC rapide lancée par une douche s'arrête au bout de 20 minutes au lieu d'une heure. Exemple : le 9 novembre, douche à 23 h 22, VMC arrêtée à la main à 23 h 52.
- Une VMC arrêtée à la main n'est plus relancée pendant 2 heures, sauf nouvelle douche. Le 10 novembre à 0 h 10, elle était repartie 3 minutes après avoir été arrêtée.
- L'extracteur qui ne sèche pas la pièce se repose plus longtemps à chaque essai : 2 heures, puis 4, puis 8. Il repart plus tôt si l'air dehors devient nettement plus sec. Exemple : la Chambre P à 80 % a tourné trois heures pour rien le 10 novembre.

### Améliorations

- Le journal du « Je participe » note aussi le changement de phrase, sans tenir compte des chiffres. Exemple : « Humidité 73 % à 7 h » et « Humidité 72 % à 8 h » ne font qu'une ligne.

## 3.14.0 — 9 novembre 2026

Dans Confort 3.1.0b6.

### Améliorations

- La pastille se lit sur les mesures du moment. « Tout va bien » : toutes les mesures sont dans votre plage. « Au mieux » : au moins une en sort, mais aucun geste n'aiderait. La pluie, l'absence et la phrase du conseil ne la changent plus, et elle change au plus une fois par demi-heure. Exemple : le 9 novembre, la Chambre P à 80 % d'humidité affichait « Tout va bien » chaque fois que la pluie était annoncée.
- La pluie annoncée est dite au conditionnel : « la pluie pourrait arriver ».
- Avec un pluviomètre, c'est lui qui décide. Une pluie seulement annoncée ne fait plus refermer : elle s'affiche dans « À savoir » (« La pluie pourrait arriver vers 21 h 50 »). Elle empêche seulement de proposer une nouvelle aération quand la pluie est probable : pluie modérée ou forte au radar, ou probabilité Météo-France d'au moins 60 %.
- Sans pluviomètre, la pluie annoncée fait toujours refermer, sauf si Météo-France donne moins de 50 % de probabilité.
- Une annonce « pluie dans 2 min » sans une goutte au pluviomètre n'est plus crue après 10 minutes, au lieu de 45.

## 3.13.0 — 9 novembre 2026

Pas encore dans une version de Confort.

### Nouveautés

- Quand le CO₂ mesuré dépasse 1 400 ppm, Hestia conseille d'aérer, même si l'effet de la fenêtre n'est pas encore prouvé dans la pièce. Exemple : « Aérez 10 min — CO₂ mesuré à 1 470 ppm : l'air est à renouveler ». Le conseil reste affiché tant que le CO₂ ne repasse pas sous 1 200 ppm. Rien la nuit, ni pendant la pluie ou l'absence.

### Améliorations

- Un conseil laissé sans suite n'est pas reproposé avant 2 heures, sauf si la pièce se dégrade nettement (5 points d'humidité de plus, par exemple). Exemple : la Chambre P recevait « Ouvrez » à 18 h, 19 h et 20 h.
- « À essayer » garde la même durée au moins une demi-heure. Exemple : le Salon proposait tour à tour d'aérer 5, 10, 15 puis 20 min.
- Le temps annoncé pour retrouver un air sain est arrondi au quart d'heure. Quand l'air redevient sain avant la fin de l'aération, la carte dit « avant la fin » au lieu de « Aérez 15 min : l'air pourrait redevenir sain en 5 min ».
- Le journal du « Je participe » note la pastille, la règle appliquée et ce qui interdit d'ouvrir. Une ligne est aussi écrite quand seule la pastille change.

### Corrections

- Le journal n'écrit plus deux fois la même ligne quand une pièce est rechargée.

## 3.12.1 — 8 novembre 2026

Dans Confort 3.1.0b3.

### Améliorations

- Quand le CO₂ ou les COV dépassent leur seuil mais vont redescendre seuls, Hestia le dit. Exemple : « Le CO₂ repasse seul sous 1000 ppm vers 11 h 05 » au lieu de « La pièce restera dans votre plage » à 1 118 ppm.
- La pastille ne repasse de « Au mieux » à « Tout va bien » qu'après une heure de calme. Exemple : le 8 novembre au matin, elle changeait six fois dans toutes les pièces en même temps.

## 3.12.0 — 7 novembre 2026

Dans Confort 3.1.0b1.

### Améliorations

- Un conseil affiché reste en place au moins une demi-heure tant qu'il aide encore. Exemple : « Aérez 20 min vers 20 h 05 » ne se change plus en « À essayer — Aérez 25 min » cinq minutes avant l'heure.
- « À essayer » ne clignote plus : il reste tant qu'il aide encore un peu, au lieu d'apparaître et disparaître toutes les 5 minutes.
- Une nouvelle aération se termine au moins 15 minutes avant le coucher. Exemple : coucher à 21 h, « Aérez 30 min » n'est plus proposé à 20 h 28. Une heure avant le coucher, Hestia ne dit plus « Ouvrez » sans durée.
- Une fenêtre ou une porte qu'on vient d'ouvrir n'affiche pas « Refermez » pendant 3 minutes : le temps de passer. La pluie et le vent fort font toujours refermer tout de suite.
- La nuit, la pastille ne passe plus de « Tout va bien » à « Au mieux » toutes les demi-heures quand une mesure frôle la limite de votre plage.

### Corrections

- Hestia ne dit plus qu'une aération « ne fait pas l'effet prévu » avant que le capteur ait envoyé une nouvelle mesure. Exemple : le capteur de la Chambre A n'envoie qu'une mesure toutes les 30 minutes ; l'aération était jugée sur l'humidité d'avant l'ouverture.
- L'alarme en mode absence ne fait plus dire « Refermez » : c'est le rôle de l'alarme, pas de Confort. Hestia ne propose simplement pas d'ouvrir quand personne n'est là.

## 3.11.2 — 7 novembre 2026

Dans Confort 3.1.0b1.

### Améliorations

- Une aération conseillée se termine au plus tard à l'heure du coucher de la pièce. Exemple : coucher à 21 h, conseil à 20 h 40 : « Aérez 30 min » n'est plus proposé.
- Si l'aération utile ne tient plus avant le coucher, Hestia ne propose pas une aération raccourcie, même en « À essayer », sauf si la pièce a déjà prouvé que ses fenêtres font l'effet voulu et que la version courte change vraiment quelque chose.
- Une fenêtre ouverte le soir est à refermer avant le coucher : « Laissez ouvert encore 10 min » plutôt que 60.
- Le chauffage prévu est annoncé à la bonne minute (20 h 30, plus 20 h 29).

## 3.11.1 — 7 novembre 2026

Dans Confort 3.1.0b1.

### Améliorations

- Chaque geste conseillé garde ce qu'il coûte ou économise en chauffage, en kWh. Hestia Énergie pourra le lire pour le dire en euros.

## 3.11.0 — 6 novembre 2026

Dans Confort 3.1.0b1.

### Corrections

- Le réglage « Allergie aux pollens » compte de nouveau. Les jours de pollens élevés :
  - pour l'humidité ou le CO₂, l'aération reste conseillée à toute heure, aussi longue qu'il le faut ;
  - pour rafraîchir ou chasser une odeur, elle attend le matin après le réveil, ou l'heure qui suit la pluie, et dure 10 minutes au plus ;
  - une fenêtre ouverte depuis 10 minutes : « Refermez », sauf si elle aide pour l'humidité ou le CO₂ ;
  - pas de fenêtre ouverte conseillée pour la nuit.
- « Bon à savoir » dit quand les pollens sont élevés, et quand la pluie vient de laver l'air.

## 3.10.0 — 6 novembre 2026

Dans Confort 3.0.0.

### Nouveautés

- Une aération conseillée qui ne fait pas l'effet prévu est dite clairement après 10 minutes : « L'aération ne fait pas l'effet prévu : 74 % → 75 % en 10 min. Refermez pour ne pas empirer. » Hestia le note pour la prochaine fois.
- Les conseils disent à quel point Hestia en est sûre : affirmatif quand la pièce l'a déjà montré, « devrait » quand c'est probable, « pourrait…, à vérifier » quand ce n'a jamais été vérifié dans la pièce.

### Améliorations

- Une fenêtre ouverte est jugée à part sur la chaleur et sur l'humidité : une pièce qui se refroidit peu mais sèche bien n'est plus vue comme une pièce qui ne sèche pas.
- Ce qu'une fenêtre peut faire est borné par la physique : un apprentissage trompé par quelques jours étranges ne peut plus prévoir une chambre à 12 °C après une aération.

## 3.9.6 — 6 novembre 2026

Dans Confort 3.0.0.

### Corrections

- « Laissez ouvert encore 45 min » descend bien : 40, 35… Il restait bloqué quand Hestia recalculait souvent.
- « La pluie arrive » ne s'allume et ne s'éteint plus toutes les quelques minutes quand la prévision hésite.

## 3.9.5 — 5 novembre 2026

Dans Confort 3.0.0.

### Nouveautés

- Chaque chauffage a son type : convecteur, panneau rayonnant, radiateur à inertie ou à eau, plancher chauffant, poêle à bois, poêle à granulés, climatisation réversible.
- Un radiateur à inertie ou un plancher continue de chauffer après l'arrêt et remonte lentement : une aération pendant la chauffe compte ce qu'elle coûte vraiment.
- Une fenêtre ouverte n'éteint pas un poêle à bois ; une climatisation réversible coûte environ trois fois moins de courant.

## 3.9.4 — 5 novembre 2026

Dans Confort 3.0.0.

### Corrections

- Après une aération, Hestia ne redemande plus d'aérer pour l'humidité avant d'avoir vu son effet, une heure après la fermeture.
- « Laissez ouvert encore 10 min » ne repart plus à 15 min, et « Refermez » ne redevient plus « Laissez ouvert encore… ».
- « Refermez » s'affiche toujours au bandeau, même quand son effet n'est pas encore prouvé : la fenêtre ne reste plus ouverte toute la nuit sous « Rien à faire ».

## 3.9.3 — 5 novembre 2026

Dans Confort 3.0.0.

### Améliorations

- Fenêtre ouverte, et la refermer maintenant ferait nettement moins bien : la carte dit « Laissez ouvert » et ce que l'on y gagne, en bleu, au lieu de « Rien à faire ».

## 3.9.2 — 5 novembre 2026

Dans Confort 3.0.0.

### Corrections

- Après « Ouvrez », une fois la fenêtre ouverte, la carte dit « Laissez ouvert » et ce que l'on y gagne, au lieu de « Rien à faire ».

## 3.9.1 — 5 novembre 2026

Dans Confort 3.0.0.

### Corrections

- « Rien à faire » et « Volet à fermer » ne s'affichent plus ensemble : le volet suit le conseil de la carte.
- « Baissez le volet ce soir » n'est plus dit pour un gain minuscule (0,1 kWh).

## 3.9.0 — 5 novembre 2026

Dans Confort 3.0.0.

### Améliorations

- « Volets fermés quand vous partez » : une sortie de moins de 2 heures ne compte plus. Les volets restent ouverts pour Hestia, et le soleil qui entre est compté.

## 3.8.0 — 5 novembre 2026

Dans Confort 3.0.0.

### Améliorations

- Station contre un mur ou sur le toit, au soleil : Hestia prend la température que retient Hestia Weather, pas celle du mur chaud.
- Station abritée du vent d'un côté : la rafale prévue compte, une fenêtre n'est pas conseillée grande ouverte par vent fort.
- Pluviomètre sous un arbre ou un avant-toit : une pluie annoncée reste crue, même sans goutte mesurée.

## 3.7.0 — 5 novembre 2026

Dans Confort 3.0.0.

### Nouveautés

- « Vos habitudes » : quelques questions sur ce que les capteurs ne voient pas.
- Les volets à la main fermés quand vous partez, la nuit ou l'été au soleil : Hestia ne compte plus le soleil derrière eux.
- La maison vide en semaine, quand il n'y a pas d'alarme : pas de conseil pendant ces heures.
- Le lever du week-end : ni conseil ni lumière avant.

### Améliorations

- Le vitrage simple, double ou triple compte : la buée, le soleil qui entre, la chaleur perdue.
- « Votre maison » : vitrage, volets, hauteur, murs et plage repris par chaque fenêtre et chaque pièce.

## 3.6.0 — 5 novembre 2026

Dans Confort 3.0.0.

### Améliorations

- Une fenêtre sous une avancée ou un balcon reçoit le soleil selon la saison : en hiver, le soleil bas passe dessous et entre dans la pièce ; en été, le soleil haut reste au-dessus. Avant, Hestia comptait toujours un tiers du soleil.
- La profondeur de l'avancée et son écart avec le haut de la fenêtre, réglés dans « Avancée au-dessus », sont pris en compte.

## 3.5.0 — 5 novembre 2026

Dans Confort 3.0.0.

### Améliorations

- L'apprentissage de la nuit est environ quatre fois plus rapide : Hestia arrête de chercher dès qu'il n'apprend plus rien. Il reste aussi juste.
- Ce qu'Hestia apprend la nuit est gardé quand il prévoit la veille aussi bien qu'avant, et plus seulement quand il fait mieux : il suit mieux les derniers jours au lieu de rester sur les premiers.

## 3.4.0 — 5 novembre 2026

Dans Confort 3.0.0.

### Améliorations

- Une pluie annoncée « dans quelques minutes » qui ne tombe toujours pas au bout de 45 minutes n'empêche plus d'aérer, si votre station mesure la pluie. Elle compte de nouveau dès la première goutte.

### Corrections

- Quand vous ouvrez la fenêtre après « Aérez 5 min », la carte dit « Laissez ouvert encore 5 min » au lieu de « Rien à faire — Ouverte ou fermée ». Pareil pour une aération « À essayer ».
- Un capteur d'air (CO₂, particules, COV) dont Hestia n'a encore rien appris ne fait plus apparaître de geste dans le bandeau : il est proposé « À essayer ».

## 3.3.0 — 4 novembre 2026

Dans Confort 3.0.0.

### Améliorations

- L'ombre de la station (une maison, un arbre qui cache le soleil à son capteur) est maintenant apprise par Hestia Weather, sur les trois derniers mois de la station : elle est connue dès la première nuit, au lieu d'attendre des semaines de beau temps.
- Les positions du soleil pas encore vues prennent la valeur de leurs voisines, ou l'ombre que vous avez indiquée dans Hestia Weather.
- « Le dehors » montre où en est l'apprentissage : « 31 positions sur 161 ».

## 3.2.0 — 4 novembre 2026

Dans Confort 3.0.0.

### Nouveautés

- Avec ha-chauffage ou Scheduler (en bêta), Hestia connaît l'heure du prochain changement de chauffage : « Chauffage prévu à 17 h : 20 °C visés ».
- Les prévisions de la pièce suivent le planning : passé 17 h, le chauffage remonte à 20 °C dans les calculs, comme dans la maison.
- Le prochain changement est donné même quand la pièce n'a pas froid : la carte le place dans « À venir ».
- Un chauffage éteint pour l'été n'annonce plus les changements de son planning, sauf celui qui le rallume ; une pause du thermostat (fenêtre ouverte) ne l'efface pas.
- Les plannings Scheduler sont reconnus à leur contenu, même recopiés d'un autre Home Assistant.
- L'humidité du dehors dite en une phrase simple : « Dehors, l'air est plus sec qu'ici : aérer assèche ».

### Corrections

- Une porte-fenêtre « abritée par une avancée ou un balcon » peut rester ouverte sous la pluie : plus de « Refermez, il pleut ». Seules des rafales qui poussent la pluie de son côté la font refermer.

## 3.1.1 — 4 novembre 2026

Dans Confort 3.0.0.

### Améliorations

- « À essayer » ne change plus à chaque calcul : le geste proposé reste tant qu'il est presque aussi bon, et revient tel quel après une rafale.
- L'heure annoncée pour l'humidité ne bouge plus toutes les cinq minutes : elle est donnée au quart d'heure, ou à l'heure de fin pour une fenêtre laissée ouverte.

### Corrections

- Le conseil d'une pièce ne s'arrête plus quand la pluie ou les rafales font refermer une fenêtre qui vient d'être ouverte.

## 3.1.0 — 4 novembre 2026

Dans Confort 3.0.0.

### Nouveautés

- Chaque geste reçoit une note, une heure après sa fin : une aération, la VMC en vitesse rapide, le purificateur.
- La note compare ce qui s'est passé à ce qui se serait passé sans le geste : « + » il a fait ce qui était annoncé, « 0 » il a fait peu, « − » il a fait l'inverse.
- Chaque nuit, Hestia corrige ce qu'elle sait d'une fenêtre, de la VMC ou du purificateur à partir de leurs dernières notes, sur l'humidité, la chaleur et l'air.
- « Ce que Hestia sait de votre maison » montre les dernières notes de chaque effet et la correction de la nuit.

### Améliorations

- Rien n'est noté si autre chose s'est passé pendant le geste ou l'heure qui suit : une fenêtre rouverte, la VMC ou le purificateur, une douche, la cuisine.
- Deux gestes ratés d'affilée, et le conseil passe en « À essayer » au lieu du bandeau.
- La VMC et le purificateur apprennent leur vrai débit, même quand vous ne le connaissez pas.

## 3.0.6 — 3 novembre 2026

Dans Confort 3.0.0.

### Améliorations

- L'humidité gagnée par une aération se dit une heure après avoir refermé : les murs et la literie la rendent vite à l'air.
- Si rien ne reste, la carte dit « l'humidité baisse pendant l'aération, puis revient ».
- Deux aérations qui n'ont presque rien changé, et « Aérez » passe en « À essayer ».

## 3.0.5 — 3 novembre 2026

Dans Confort 3.0.0.

### Améliorations

- Une fenêtre à peine entrouverte est reconnue au bout de dix minutes : le conseil suit ce qu'elle fait vraiment.
- « Bon à savoir » le dit : « Ouverte depuis 19 h 19 : 18,2 → 18,1 °C, 67 → 69 % : elle renouvelle peu l'air ».

## 3.0.4 — 3 novembre 2026

Dans Confort 3.0.0.

### Corrections

- « Cette nuit, pensez à ouvrir » ne s'affiche plus si votre foyer n'ouvre pas la nuit.

### Améliorations

- Quand l'humidité est en jeu, « Bon à savoir » dit l'eau de l'air de dehors, pas seulement son % : « Dehors 78 % à 9,9 °C, mais moins d'eau qu'ici ».

## 3.0.3 — 3 novembre 2026

Dans Confort 3.0.0.

### Améliorations

- L'humidité se dit en valeur, à l'heure où le geste fait le plus : « Vers 19 h 35 : 56 % d'humidité au lieu de 67 % ».
- « Optimisé par l'apprentissage » ne s'affiche que pour un effet que la pièce a vraiment montré.

## 3.0.2 — 3 novembre 2026

Dans Confort 3.0.0.

### Corrections

- « Aérez plus tard » ne recule plus sans fin : il ne vient que si le dehors sera vraiment meilleur.
- « Laissez ouvert encore 10 min » dit le bon gain : celui de rester ouvert, pas celui d'une fenêtre oubliée trois heures.
- Une chambre ne croit plus recevoir toute la chaleur du poêle avant sa première nuit.

### Améliorations

- Une surface déclarée après coup garde ce qui a été appris sur la chaleur.
- L'apprentissage de nuit est bien plus rapide.

## 3.0.1 — 3 novembre 2026

Dans Confort 3.0.0.

### Corrections

- Une heure annoncée (« Aérez 5 min vers 17 h 15 ») ne recule plus à chaque calcul.
- Deux pièces au même air comptent leurs deux surfaces.
- Une surface déclarée après coup est prise en compte : le CO₂ ne monte plus trop vite dans une grande pièce.

## 3.0.0 — 3 novembre 2026

Dans Confort 3.0.0.

### Nouveautés

- Un nouveau moteur de conseil : pour chaque pièce, il compare plusieurs gestes possibles et garde celui qui aide le plus.
- Il suit la chaleur, l'humidité, le CO₂, les particules et les COV de chaque pièce.
- Il ne propose jamais d'ouvrir sous la pluie, par grand vent, pendant une vigilance, une absence ou le gel.
- Il suit la consigne du thermostat et le poêle, et dit « Coupez le poêle » quand il chauffe trop longtemps.
- Un geste prévu plus tard dit son heure : « Aérez 15 min vers 13 h 50 ».
- Il apprend chaque nuit comment chaque pièce réagit.
