# Hestia Confort — intégration

[![release](https://img.shields.io/github/v/release/hestiaFB/hestia-comfort-integration?cacheSeconds=3600)](https://github.com/hestiaFB/hestia-comfort-integration/releases)
[![Validate](https://github.com/hestiaFB/hestia-comfort-integration/actions/workflows/validate.yml/badge.svg)](https://github.com/hestiaFB/hestia-comfort-integration/actions/workflows/validate.yml)
[![HACS](https://img.shields.io/badge/HACS-Custom-orange)](https://hacs.xyz)
[![License](https://img.shields.io/badge/license-MIT-blue)](LICENSE)

[![Sponsor](https://img.shields.io/badge/Sponsor-GitHub-ea4aaa?logo=githubsponsors&logoColor=white)](https://github.com/sponsors/hestiaFB)
[![Buy me a coffee](https://img.shields.io/badge/Buy%20me%20a%20coffee-frankblemont-FFDD00?logo=buymeacoffee&logoColor=black)](https://www.buymeacoffee.com/frankblemont)
[![PayPal](https://img.shields.io/badge/PayPal-Donate-00457C?logo=paypal&logoColor=white)](https://paypal.me/frankblemont)

<img src="docs/images/icon.png" alt="" width="96" align="right">

**Le confort de chaque pièce, expliqué.** Hestia Confort regarde vos pièces et le temps dehors. Il dit en une phrase quoi faire : ouvrir, fermer, attendre ou rien. Et il dit pourquoi.

![Hestia Confort — le confort de chaque pièce, expliqué : la carte d’une pièce qui conseille d’aérer 40 à 50 min, entre l’aération apprise et le bilan du logement](docs/images/hestia-confort-banner.png)

## Pourquoi

Un thermomètre donne un chiffre. Il ne dit pas s’il faut ouvrir la fenêtre.

Hestia Confort compare dedans et dehors, et répond aux questions de tous les jours :

- **Il fait chaud** : faut-il ouvrir maintenant, ce soir, ou garder fermé ? Et combien gagnerez-vous demain ?
- **Il fait frais** : faut-il vraiment rallumer le chauffage, ou est-ce juste un degré de moins ?
- **C’est humide** : aérer va-t-il vraiment assécher la pièce ? Combien de temps ?
- **L’air est lourd** : le CO₂ monte, c’est le moment d’aérer.
- **Il pleut, le vent souffle** : quelle fenêtre refermer ?

Chaque pièce apprend chaque nuit comment elle réagit : les conseils s’ajustent à votre maison, et disent à quel point ils sont sûrs (« devrait », « pourrait »).

Toute la famille lit la même carte. Elle ne parle que quand un geste aide vraiment : un geste au plus par pièce le matin, l’après-midi et le soir, au meilleur moment. À toute heure, seulement pour une urgence (CO₂, particules fines, COV, humidité).

## Un conseil, pas une certitude

Hestia Confort conseille : c’est vous qui décidez. Ses conseils ne sont pas infaillibles. Il peut se tromper, surtout les premiers jours, quand il connaît encore mal la pièce.

Le moteur apprend tous les jours. Chaque nuit, il relit ce qui s’est passé dans chaque pièce et ajuste ses conseils à votre maison. Plus il vous suit, plus il est juste.

Un conseil vous semble faux ? Dites-le avec **Ce conseil ne va pas** sur la carte : c’est ce qui l’améliore le plus.

Hestia Confort ne remplace ni un détecteur de fumée ou de monoxyde de carbone, ni l’avis d’un professionnel.

## Ce qu’il faut

- Home Assistant **2026.7** ou plus récent.
- Un thermomètre dans chaque pièce à suivre. C’est le seul capteur obligatoire.
- En plus, si vous en avez : humidité, CO₂, contacts de fenêtres, thermostat, VMC, purificateur, volets, présence. Les [extensions](#les-extensions) sont reconnues toutes seules.
- Pour l’extérieur : [Hestia Weather](https://github.com/hestiaFB/hestia-weather-integration) (conseillé) ou vos propres capteurs.

## Installation

1. Dans HACS, ⋮ → **Dépôts personnalisés** : ajoutez `https://github.com/hestiaFB/hestia-comfort-integration`, catégorie **Intégration**.
2. Installez **Hestia Comfort** (son nom dans HACS), puis redémarrez Home Assistant.
3. **Paramètres → Appareils et services → Ajouter une intégration → Hestia Comfort.**
4. Ouvrez **Hestia-FB** dans la barre latérale, onglet **Confort**.

[![Ouvrir dans HACS](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=hestiaFB&repository=hestia-comfort-integration&category=integration)

La carte est fournie par l’intégration : rien d’autre à installer.

## Premiers pas

1. **Vos pièces** : Hestia-FB reprend vos pièces Home Assistant et les capteurs qui y sont rangés. Décochez celles à ne pas suivre, puis créez-les d’un coup.
2. **L’extérieur** : dans **Réglages généraux**, choisissez Hestia Weather (ses mesures sont reprises telles quelles) ou vos capteurs. Il sert à toutes les pièces.
3. **Chaque pièce** : dans **Réglages généraux**, **Modifier** ouvre ses réglages. Hestia-FB propose les capteurs de la pièce : vous gardez, changez ou retirez.
4. **La carte** : sur un tableau de bord, **Ajouter une carte → Hestia Confort**.

Rien n’est enregistré avant **Enregistrer**. [Le guide pas à pas](docs/guide.md).

## Les cartes

Deux cartes à choisir dans **Ajouter une carte** :

- **Hestia Confort** : tout le logement ou une pièce, selon le format.
  - Logement : **Complète** (les conseils qui comptent, puis le bilan, les températures de chaque pièce et les détails), tuile du logement, liste des pièces, mini, alerte.
  - Pièce : **Pièce complète** (son conseil, en ce moment, ses appareils, bon à savoir, détails), tuile d’une pièce, mini, alerte, et une carte par mesure.
- **Hestia Confort · bilan** : la note du logement sur douze mois. Formats : résumé (un appui ouvre le bilan complet) ou complet.

Comme sur Hestia Weather, chaque section d’une carte complète se replie d’un appui sur son titre. Un appui long sur une tuile (un appui sur mini et alerte) ouvre la carte complète en fenêtre, une page de votre choix, ou rien. Sur la complète du logement ou la liste des pièces, l’appui long peut ouvrir une page, par exemple votre page Maison.

L’ancienne carte **Hestia Confort · logement** (`custom:hestia-comfort-home-card`) marche toujours sur les tableaux de bord qui l’ont. Elle n’est plus proposée dans **Ajouter une carte**.

En haut, le bandeau ne porte qu’un geste, ou « Rien à faire », avec sa raison : « Aérez 45 min vers 14 h 30 ». Une fois la fenêtre ouverte, il dit « Aération en cours » et quand refermer.

Dessous, **Aujourd’hui** raconte la journée de la pièce : ce qui est fait, ce qui ne l’est pas, puis la suite heure par heure. L’encart **À savoir** dit le reste en mots simples : risque de moisissure, air humide dehors, grand soleil d’hiver qui apporte un bonus de chaleur…

Deux pièces sans mur entre elles (un salon ouvert sur sa cuisine) partagent leur air : une seule carte « Salon · Cuisine », jamais deux gestes contraires.

La couleur dit s’il y a quelque chose à faire :

- **bleu** : rien à faire (« Tout va bien », « Au mieux » quand aucun geste ne peut faire mieux, ou une aération « En cours ») ;
- **vert** : « Bon moment », le geste du créneau (« Aérez 45 min vers 14 h 30 ») ;
- **orange** : « À faire », une urgence ou une fenêtre à refermer maintenant ;
- **rouge** : « Attention », la sécurité d’abord (la pluie entre, rafales, alarme armée).

![Quatre pièces : au mieux, aérer vers 9 h, aérer maintenant, fermer car il pleut](docs/images/hestia-comfort-situations.png)

Sous l’échelle, le graphique **« Prochaines heures »** montre la pièce sans le geste conseillé et avec : vous voyez ce qu’il change.

Hestia-FB ne conseille d’aérer que si c’est mieux qu’attendre, et jamais en pleine nuit : une petite lune le montre, et la carte dit à partir de quelle heure.

Un appui sur une mesure ouvre son historique dans Home Assistant. [Lire les conseils](docs/guide.md#lire-les-conseils).

## Le bilan du logement

Une note de confort de **A à E**, pour le logement et pour chaque pièce, sur les douze derniers mois. Elle suit la norme européenne EN 16798-1.

- La chaleur, l’humidité et l’air, en graphiques.
- La fiche de chaque pièce : mois par mois, une journée type l’hiver et l’été.
- Des conseils seulement s’il y a un problème qui dure : chauffer une pièce restée trop froide, faire tourner la VMC, ouvrir la nuit après un été chaud.

![Le bilan du logement : la note B, la chaleur, l’humidité et l’air sur douze mois, puis les conseils et la note de chaque pièce](docs/images/hestia-comfort-bilan.png)

Il est dans le panneau **Hestia-FB**, onglet **Confort**, sous **Accueil**. La carte **Hestia Confort · bilan** le montre à toute la famille. Il faut deux semaines de mesures pour noter un thème. [Le bilan en détail](docs/guide.md#le-bilan-du-logement).

## Le panneau Hestia-FB

Tout se règle dans le panneau **Hestia-FB** de la barre latérale, onglet **Confort**. Pas de YAML, pas de nom d’entité à connaître.

![Le panneau Hestia-FB, onglet Confort : l’accueil, avec chaque pièce, ce qu’elle a observé et ce qui lui reste à apprendre](docs/images/hestia-comfort-panneau.png)

- **Accueil** : à lire seulement. L’état du logement, ce qui reste à régler, l’apprentissage de chaque pièce, l’état des extensions, puis **Versions et liens**. Une pièce s’ouvre sur son bilan.
- **Bilan du logement** : la note et la fiche de chaque pièce.
- **Réglages généraux** : tout ce qui se modifie. Les pièces (**Modifier**, **Ajouter une pièce**), le dehors, puis les [extensions](#les-extensions).
- Une pièce se règle en six onglets : Température, Ouvertures, Air intérieur, Présence, Chauffage, La pièce.

Chaque réglage a son aide. Les seuils sont expliqués avec leurs sources ([les repères](docs/SEUILS.md)).

## Les extensions

Hestia Confort fonctionne seul. Chaque extension installée le rend plus juste, là où elle sert. Elles se règlent toutes au même endroit : **Réglages généraux → Extensions**.

![Les extensions dans les Réglages généraux : Hestia Weather, puis Versatile Thermostat, Adaptive Cover Pro et Alarmo avec leur interrupteur, et Scheduler détecté, à proposer](docs/images/hestia-comfort-extensions.png)

| Extension | Ce qu’elle apporte |
| --- | --- |
| [Hestia Weather](https://github.com/hestiaFB/hestia-weather-integration) | Le dehors pour toutes les pièces, avec les prévisions, les vigilances et l’air |
| [Versatile Thermostat](https://github.com/jmcollin78/versatile_thermostat) | La consigne et la raison d’un arrêt : plus de « Rallumez » quand le thermostat s’en charge |
| [Adaptive Cover Pro](https://github.com/jrhubott/adaptive-cover-pro) | Les volets pilotés avec le soleil : Confort sait quand ils se ferment |
| [Alarmo](https://github.com/nielsfaber/alarmo) | Maison vide, nuit, vacances : une fenêtre ouverte alarme armée est signalée |

Chacune est reconnue toute seule : rien à renseigner. Hestia Weather se choisit pour le dehors, à la place de vos propres capteurs. Les extensions tierces ont un interrupteur ; coupée, une extension n’est lue dans aucune pièce.

**Confort repère aussi les extensions qu’il pourrait lire.** Il en trouve une dans votre Home Assistant, Scheduler par exemple ? Elle apparaît sous **Détectées, pas encore lues par Confort**, avec ce qu’elle pourrait apporter. **Demander** ouvre une demande toute prête sur GitHub ; rien n’est envoyé sans vous.

### Hestia Weather

L’extension officielle, de la même famille. Avec elle, Confort :

- règle le dehors en un clic : la station de votre lieu Weather ;
- anticipe : « Refermez avant la pluie », « Ouvrez vers 22 h », rafraîchir la nuit avant une journée chaude ;
- prévoit la nuit quand une pièce a chaud : « Cette nuit : ouvrez de 22 h à 7 h · 1,8 °C de mieux demain au plus chaud ». Il tient compte des murs, qui gardent la fraîcheur, et du soleil qui entre quand on relève les volets. Une idée inspirée de [NADIR](https://github.com/solal3105/NADIR2), de Solal Gendrin ;
- tient compte des vigilances et des orages ;
- suit la source d’air choisie dans Weather (Atmo France ou une station WAQI).

Sans elle, choisissez **Vos propres capteurs** : une mesure à la fois, toutes facultatives. La liaison se règle des deux côtés et les deux disent toujours la même chose : dans Hestia Weather 2.9.0 ou plus récent, **Réglages → Extensions → Hestia Confort**. Coupée d’un côté, elle l’est des deux. Les deux briques partagent le panneau **Hestia-FB** et la même charte.

### Versatile Thermostat

Dès que vous le choisissez dans l’onglet **Chauffage** d’une pièce :

- sa consigne sert de minimum à la pièce : en éco à 17 °C, une pièce à 18 °C n’est pas « trop fraîche » ;
- seul un arrêt à la main donne « Rallumez le chauffage ». Arrêté par une fenêtre ouverte ou par lui-même, il repartira seul : la carte l’explique ;
- en éco, hors-gel ou absence, une pièce plus fraîche est voulue : Hestia-FB ne demande rien ;
- la fenêtre ouverte qu’il détecte est signalée, même sans contact sur la fenêtre.

Un autre thermostat ne dit pas s’il chauffe ? Choisissez son **indicateur de chauffe** (vanne, relais, état de marche) dans l’onglet **Chauffage** : l’apprentissage du chauffage peut alors aller jusqu’au bout.

### Adaptive Cover Pro

Dès que vous choisissez le volet d’une fenêtre :

- Hestia-FB lit ses interrupteurs (pilotage automatique, suivi du soleil, mode climat, reprise à la main) et l’orientation exacte de la fenêtre ;
- quand Adaptive Cover Pro pilote le volet, Hestia-FB ne vous demande pas de le faire ;
- s’il est coupé, Hestia-FB prévient avant que le soleil n’arrive : « à fermer avant 13 h 50 » ;
- la carte a une tuile **Volet** : position, et qui le pilote.

[Plus de détails](docs/guide.md#avec-adaptive-cover-pro).

### Alarmo et vos personnes

- Armée en absence, la maison est vide et une fenêtre ouverte devient urgente ; en mode nuit, elle est signalée.
- Dans l’onglet **Présence** de chaque pièce, cochez les personnes à qui elle sert : la chambre de quelqu’un qui est parti compte comme vide.

Hestia-FB ne commande aucune de ces extensions : il les lit.

## Pour vos automatisations

Les entités disent ce que dit la carte :

| Entité | Ce qu’elle dit |
| --- | --- |
| **Conseil** | Le titre de la carte : Rien à faire, Aérez 10 min, Lancez la VMC… |
| **État** | La pastille, en valeur stable : `calm`, `best`, `benefit`, `action`, `urgent` ou `neutral` |
| **Couleur** | La couleur de la carte, prête pour une lumière |
| **Geste à faire**, **Aération conseillée**, **Fenêtres à refermer**, **VMC conseillée**, **Turbo conseillé**, **Trop humide** | Oui ou non |

Des pièces au même air (« Salon · Cuisine ») ont un seul appareil pour leur conseil. « Mon logement » donne le geste le plus important et sa couleur.

À chaque nouveau conseil d’un créneau, d’une urgence ou de sécurité, Home Assistant reçoit l’événement `hestia_comfort_conseil` : de quoi l’envoyer sur votre téléphone.

Par exemple : des LED aux couleurs de la carte, ou la VMC qui suit le conseil. [Le détail des entités](docs/guide.md#pour-vos-automatisations).

## Noms techniques

Le nom technique de l’intégration est `hestia_comfort` : les cartes `custom:hestia-comfort-card` (et l’ancienne `custom:hestia-comfort-home-card`) et `custom:hestia-comfort-review-card`, et le panneau `/hestia/confort`.

Installée sous son nom technique d’origine, l’intégration passe seule au nouveau au premier démarrage de la mise à jour :

- vos pièces, réglages, apprentissages, historiques et statistiques sont gardés ;
- vos entités gardent leur nom, et donc vos automatisations et vos tableaux de bord aussi ;
- les automatisations, scripts, scènes et tableaux de bord faits dans l’interface sont mis à jour ;
- ce qui est écrit à la main en YAML n’est jamais modifié : une réparation dans **Paramètres** liste les fichiers et les lignes à changer.

Mettez à jour Hestia Weather en même temps, si vous l’avez : la liaison entre les deux suit d’elle-même.

Hestia Confort 3.1 va avec Hestia Weather 3.2.0 ou plus récente ; la 4.2.0 est conseillée : avec elle, Confort lit le ciel de maintenant et ne dit plus « Grand soleil » quand il fait gris.

**La mise à jour est refusée** (« changed its domain from niak_… to hestia_… ») ? Suivez [le guide du passage au nom Hestia](docs/PASSAGE-HESTIA.md) : un dossier à supprimer, deux redémarrages, rien n’est perdu.

## Langues

Hestia Confort parle **français** et **anglais**. Les cartes, le bilan, le panneau et les noms des entités suivent la langue de Home Assistant ; toute autre langue s’affiche en anglais pour l’instant.

Les valeurs des entités (Conseil, État…) restent en français, pour que vos automatisations ne changent pas avec la langue.

**D’autres langues arriveront, avec votre aide.** Hestia-FB est un projet d’entraide : vous parlez allemand, néerlandais, italien, espagnol… ? [Proposez votre traduction](https://github.com/hestiaFB/hestia-comfort-integration/issues/new?title=Traduction%20%3A%20) : une liste de phrases à traduire, sans rien connaître au code. Votre nom sera cité. [Comment traduire](docs/dev/README.md#traduire).

> **In English.** Hestia Comfort speaks French and English. More languages will come through mutual help: if you speak another language, [offer a translation](https://github.com/hestiaFB/hestia-comfort-integration/issues/new?title=Translation%3A%20). No coding needed.

## Documentation

| Page | Ce qu’elle explique |
| --- | --- |
| [Guide d’utilisation](docs/guide.md) | Premiers pas, extérieur, pièces, lire les conseils, bilan du logement, équipements, apprentissage, entités |
| [Dépannage](docs/depannage.md) | « Ne répond pas », carte invisible, sources, Hestia Weather, volets, journaux |
| [Les repères](docs/SEUILS.md) | CO₂, particules, humidité, COV : les seuils proposés et leurs sources |
| [Notes techniques](docs/dev/README.md) | Pour les développeurs : tests, interfaces, notes de conception |

## Limites

Hestia Confort conseille. Il n’ouvre, ne ferme et ne règle rien.

Une mesure absente reste inconnue : rien n’est inventé.

Les durées d’aération, l’ombre et la buée sont des estimations. Elles ne remplacent pas une mesure.

Un indice de qualité de l’air du jour ne mesure pas l’air devant vos fenêtres.

## Licence

[MIT](LICENSE) — hestiaFB.
