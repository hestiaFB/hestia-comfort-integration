# Hestia Confort — intégration

[![release](https://img.shields.io/github/v/release/hestiaFB/hestia-comfort-integration?cacheSeconds=3600)](https://github.com/hestiaFB/hestia-comfort-integration/releases)
[![Validate](https://github.com/hestiaFB/hestia-comfort-integration/actions/workflows/validate.yml/badge.svg)](https://github.com/hestiaFB/hestia-comfort-integration/actions/workflows/validate.yml)
[![HACS](https://img.shields.io/badge/HACS-Custom-orange)](https://hacs.xyz)
[![License](https://img.shields.io/badge/license-MIT-blue)](LICENSE)

[![Sponsor](https://img.shields.io/badge/Sponsor-GitHub-ea4aaa?logo=githubsponsors&logoColor=white)](https://github.com/sponsors/hestiaFB)
[![Buy me a coffee](https://img.shields.io/badge/Buy%20me%20a%20coffee-frankblemont-FFDD00?logo=buymeacoffee&logoColor=black)](https://www.buymeacoffee.com/frankblemont)
[![PayPal](https://img.shields.io/badge/PayPal-Donate-00457C?logo=paypal&logoColor=white)](https://paypal.me/frankblemont)

<img src="docs/images/icon.png" alt="" width="96" align="right">

**Le confort de chaque pièce, d’un coup d’œil.** Hestia Confort dit si une pièce est confortable, d’après ses mesures. Quand un geste compte vraiment, il le dit, avec la raison. Sinon, il se tait.

![Hestia Confort — le confort de chaque pièce, d’un coup d’œil : la carte du logement avec l’horloge de la journée et « Aérez » au salon, entre une chambre où il n’y a rien à faire et la note de la nuit d’une autre](docs/images/hestia-comfort-banner.png)

> La version 4 est en **bêta** : Confort est reparti de zéro. Ce README décrit la version 4.

## Pourquoi

Un thermomètre donne un chiffre. Il ne dit pas si c’est bien, ni s’il faut faire quelque chose.

- **Le niveau** : chaque pièce est confortable, acceptable, inconfortable ou très inconfortable. C’est le pire de la température et de l’air.
- **Un seul conseil** : aérer quand l’air est vraiment chargé, refermer sous la pluie, une fenêtre oubliée au froid, de la fumée. Le reste du temps : « Rien à faire », avec la mesure.
- **Vous pouvez refermer** : pendant que vous aérez, Confort suit le CO₂ et dit quand c’est assez.
- **La nuit** : chaque chambre a sa note, de A à E, et ce qui l’a gênée.
- **Peu de messages** : une notification seulement quand elle compte, aux personnes que vous choisissez.

Les limites sont les mêmes pour toutes les maisons : rien à apprendre, rien à régler pièce par pièce. [Les repères et leurs sources](docs/SEUILS.md).

Hestia Confort conseille, c’est vous qui décidez. Il ne remplace ni un détecteur de fumée ou de monoxyde de carbone, ni l’avis d’un professionnel.

## Ce qu’il faut

- Home Assistant **2026.7** ou plus récent.
- Un thermomètre dans chaque pièce à suivre. C’est le seul capteur obligatoire.
- En plus, si vous en avez : CO₂ (le plus utile), contacts de fenêtres, humidité, particules, COV, thermostat, VMC, purificateur, présence.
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
2. **L’extérieur** : choisissez Hestia Weather ou vos propres capteurs. Il sert à toutes les pièces.
3. **Qui est prévenu** : dans **Réglages**, choisissez les téléphones. Personne n’est prévenu avant.
4. **La carte** : sur un tableau de bord, **Ajouter une carte → Hestia Confort**.

Rien n’est enregistré avant **Enregistrer**. [Le guide pas à pas](docs/guide.md).

## Les cartes

![Trois cartes : le logement avec un salon à aérer, le salon et ses mesures, une chambre et la note de sa nuit](docs/images/hestia-comfort-cartes.png)

Une seule carte, **Hestia Confort**, dans plusieurs formats :

- **Grandes cartes** : Mon logement (le conseil du moment, les pièces, la nuit, la semaine) et Pièce complète (le conseil, pourquoi, la journée, la note de la semaine), et leurs tuiles.
- **À la carte** : mesures, température, humidité, air, aujourd’hui, nuit, semaine, à savoir, vos pièces.
- **Petites cartes** : une ligne, ou une alerte visible seulement s’il y a un geste à faire.

Chaque partie d’une carte se règle dans l’éditeur : ce qu’elle montre, dans quel ordre et sous quelle forme. Les parties des grandes cartes se replient d’un appui sur leur titre, et une tuile se déplie d’un appui.

La couleur dit s’il y a quelque chose à faire :

- **bleu** : rien à faire ;
- **vert** : vous pouvez refermer ;
- **orange** : un geste à faire ;
- **rouge** : à faire maintenant (il pleut, l’air est très chargé).

**C’est voulu** : un appui, et Confort n’en parle plus de la journée.

Deux pièces sans mur entre elles (un salon ouvert sur sa cuisine) partagent leur air, et donc leur conseil.

[Lire les cartes](docs/guide.md#lire-les-cartes).

## Le bilan du logement

Une note de confort de **A à E**, pour le logement et pour chaque pièce, sur les douze derniers mois. Elle suit la norme européenne EN 16798-1.

- La chaleur, l’humidité et l’air, en graphiques.
- La fiche de chaque pièce : mois par mois, une journée type l’hiver et l’été.
- Des conseils seulement s’il y a un problème qui dure : chauffer une pièce restée trop froide, faire tourner la VMC, ouvrir la nuit après un été chaud.

![Le bilan du logement : la note B, la chaleur, l’humidité et l’air sur douze mois, puis les conseils et la note de chaque pièce](docs/images/hestia-comfort-bilan.png)

Il est dans le panneau **Hestia-FB**, onglet **Confort**, page **Bilan**. La carte **Hestia Confort · bilan** le montre à toute la famille. Il faut deux semaines de mesures pour noter un thème. [Le bilan en détail](docs/guide.md#le-bilan-du-logement).

## Le panneau Hestia-FB

Tout se règle dans le panneau **Hestia-FB** de la barre latérale, onglet **Confort**. Pas de YAML, pas de nom d’entité à connaître.

![Le panneau Hestia-FB, onglet Confort : les capteurs qui répondent, les pièces suivies, qui est prévenu, et ce qui reste à régler](docs/images/hestia-comfort-panneau.png)

- **Vue d’ensemble** : ce qui reste à régler, vos pièces, le guide d’installation.
- **Pièces** : une pièce se règle en cinq onglets, Mesures, Ouvertures, Chauffage, Équipements, La pièce.
- **Réglages** : qui est prévenu, le sommeil, l’absence, la lumière du conseil. Le reste vient de **Ma maison**.
- **Extensions** et **Bilan**.

## Les extensions

Hestia Confort fonctionne seul. Chaque extension est reconnue toute seule.

| Extension | Ce qu’elle apporte aujourd’hui |
| --- | --- |
| [Hestia Weather](https://github.com/hestiaFB/hestia-weather-integration) | Le dehors pour toutes les pièces : température, pluie, vent, pollution |
| [Versatile Thermostat](https://github.com/jmcollin78/versatile_thermostat) | Confort sait si le chauffage tourne, et le dit pour une fenêtre oubliée |
| [Alarmo](https://github.com/nielsfaber/alarmo) | Maison vide ou nuit : pas de notification inutile |
| [Aegis for Ajax](https://github.com/bvis/aegis-hass) | Maison vide ou nuit : pas de notification inutile |
| [WLED](https://github.com/wled/WLED) | Un bandeau LED à la couleur du conseil |
| [Adaptive Cover Pro](https://github.com/jrhubott/adaptive-cover-pro) | Rien pour l’instant : elle servira aux conseils de chaleur d’une prochaine version |

La liaison avec Hestia Weather se règle des deux côtés, et les deux disent toujours la même chose.

Hestia-FB ne commande aucune de ces extensions, sauf la lumière que vous lui confiez : il les lit.

## Pour vos automatisations

Les entités disent ce que dit la carte :

| Entité | Ce qu’elle dit |
| --- | --- |
| **Conseil** | Le titre de la carte : Rien à faire, Aérez, Vous pouvez refermer… |
| **Niveau de confort** | `comfortable`, `acceptable`, `uncomfortable` ou `very_uncomfortable` |
| **Note de la nuit** | De A à E, pour une chambre |
| **État** et **Couleur** | La couleur de la carte, prête pour une lumière |
| **Geste à faire**, **Aération conseillée**, **Fenêtres à refermer**, **VMC conseillée**, **Turbo conseillé**, **Trop humide** | Oui ou non |

Chaque notification part aussi comme événement `hestia_comfort_conseil`. [Le détail des entités](docs/guide.md#pour-vos-automatisations).

## Noms techniques

Le nom technique de l’intégration est `hestia_comfort` : les cartes `custom:hestia-comfort-card` (et l’ancienne `custom:hestia-comfort-home-card`) et `custom:hestia-comfort-review-card`, et le panneau `/hestia/confort`.

Installée sous son nom technique d’origine, l’intégration passe seule au nouveau au premier démarrage de la mise à jour :

- vos pièces, réglages, historiques et statistiques sont gardés ;
- vos entités gardent leur nom, et donc vos automatisations et vos tableaux de bord aussi ;
- les automatisations, scripts, scènes et tableaux de bord faits dans l’interface sont mis à jour ;
- ce qui est écrit à la main en YAML n’est jamais modifié : une réparation dans **Paramètres** liste les fichiers et les lignes à changer.

Mettez à jour Hestia Weather en même temps, si vous l’avez : la liaison entre les deux suit d’elle-même.

Hestia Confort 4 va avec Hestia Weather 3.2.0 ou plus récente.

**La mise à jour est refusée** (« changed its domain from niak_… to hestia_… ») ? Suivez [le guide du passage au nom Hestia](docs/PASSAGE-HESTIA.md) : un dossier à supprimer, deux redémarrages, rien n’est perdu.

## Langues

Hestia Confort parle **français** et **anglais**. Les cartes, le bilan, le panneau et les noms des entités suivent la langue de Home Assistant ; toute autre langue s’affiche en anglais pour l’instant.

Les valeurs des entités (Conseil, État…) restent en français, pour que vos automatisations ne changent pas avec la langue.

**D’autres langues arriveront, avec votre aide.** Hestia-FB est un projet d’entraide : vous parlez allemand, néerlandais, italien, espagnol… ? [Proposez votre traduction](https://github.com/hestiaFB/hestia-comfort-integration/issues/new?title=Traduction%20%3A%20) : une liste de phrases à traduire, sans rien connaître au code. Votre nom sera cité. [Comment traduire](docs/dev/README.md#traduire).

> **In English.** Hestia Comfort speaks French and English. More languages will come through mutual help: if you speak another language, [offer a translation](https://github.com/hestiaFB/hestia-comfort-integration/issues/new?title=Translation%3A%20). No coding needed.

## Documentation

| Page | Ce qu’elle explique |
| --- | --- |
| [Guide d’utilisation](docs/guide.md) | Premiers pas, pièces, qui est prévenu, lire les cartes, bilan du logement, entités |
| [Dépannage](docs/depannage.md) | « Ne répond pas », carte invisible, sources, Hestia Weather, volets, journaux |
| [Les repères](docs/SEUILS.md) | Température, CO₂, particules, COV : les limites et leurs sources |
| [Notes techniques](docs/dev/README.md) | Pour les développeurs : tests, interfaces, notes de conception |

## Limites

Hestia Confort conseille. Il ne commande que la lumière que vous lui confiez.

Une mesure absente reste inconnue : rien n’est inventé. Sans capteur de CO₂, une pièce n’a pas de conseil d’aération.

Un indice de qualité de l’air du jour ne mesure pas l’air devant vos fenêtres.

## Licence

[MIT](LICENSE) — hestiaFB.
