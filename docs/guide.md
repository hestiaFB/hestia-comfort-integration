# Guide d’utilisation

Hestia Confort dit si chaque pièce est confortable, et le geste qui compte quand il y en a un. Ce guide décrit la version 4, en bêta.

- [Premiers pas](#premiers-pas)
- [L’extérieur](#lextérieur)
- [Les pièces](#les-pièces)
- [Qui est prévenu](#qui-est-prévenu)
- [Lire les cartes](#lire-les-cartes)
- [Le bilan du logement](#le-bilan-du-logement)
- [La VMC](#la-vmc)
- [Pour vos automatisations](#pour-vos-automatisations)
- [La lumière du conseil](#la-lumière-du-conseil)

Un souci ? Voir le [dépannage](depannage.md).

## Premiers pas

1. Installez **Hestia Comfort** depuis HACS, puis redémarrez Home Assistant ([installation](../README.md#installation)).
2. **Paramètres → Appareils et services → Ajouter une intégration → Hestia Comfort.**
3. Ouvrez **Hestia-FB** dans la barre latérale, onglet **Confort**.
4. Hestia-FB propose toutes les pièces où il trouve une température. Décochez celles à ne pas suivre, puis créez-les d’un coup.
5. Réglez l’extérieur une fois, puis choisissez **qui est prévenu** dans **Réglages**.
6. Ajoutez la carte à un tableau de bord : **Ajouter une carte → Hestia Confort**.

Seule la température de la pièce est obligatoire. Le capteur le plus utile ensuite est le CO₂, puis les contacts de fenêtres.

Rien n’est enregistré avant **Enregistrer**. Vous pouvez revenir à chaque onglet avant.

### Le guide d’installation

Plutôt une question à la fois ? Le **guide d’installation** passe par les mêmes réglages, avec la raison de chacun.

- **Le guide de la maison** : le dehors, la maison, le sommeil, qui prévenir, la lumière du conseil.
- **Le guide d’une pièce** : la température et l’humidité, l’air, la présence, les fenêtres et portes (un écran par ouvrant), le chauffage, la VMC et les équipements, puis la pièce elle-même.

On l’ouvre depuis la **Vue d’ensemble**, une pièce (« Ouvrir le guide ») ou **Réglages** (« Le guide de la maison »). Rien n’est enregistré avant sa dernière étape.

## L’extérieur

L’extérieur se règle une seule fois et sert à toutes les pièces.

### Avec Hestia Weather

Si [Hestia Weather](https://github.com/hestiaFB/hestia-weather-integration) est installé, choisissez **Hestia Weather** puis votre lieu.

Confort reprend alors, sans rien à choisir :

- la station de votre lieu : température, humidité, pluie, vent ;
- la qualité de l’air du jour.

Les mesures sont seulement affichées, avec leur valeur du moment. Pour en changer : changez la station dans Hestia Weather, ou choisissez **Vos propres capteurs**.

**La liaison se règle des deux côtés.** Dans Hestia Weather 2.9.0 ou plus récent, **Réglages → Extensions → Hestia Confort** : un interrupteur relie le lieu à Confort. Choisir **Vos propres capteurs** dans Confort la coupe aussi côté Weather. Les deux disent toujours la même chose. Coupée, Confort garde les capteurs du dehors comme les siens, sans l’air de Hestia Weather.

L’air du dehors suit la source choisie dans Hestia Weather : Atmo France ou une station WAQI. Changez-la dans Weather : Confort suit. Il faut Hestia Weather 2.5.7 ou plus récent. Pour ne pas tenir compte de l’air, désactivez la qualité de l’air dans Hestia Weather.

### Avec vos propres capteurs

Choisissez **Vos propres capteurs**, puis le capteur de chaque mesure ; sa valeur du moment s’affiche à côté. Toutes sont facultatives :

| Mesure | À quoi elle sert |
| --- | --- |
| Température | Repérer une fenêtre oubliée au froid, dire quand refermer |
| Humidité | Savoir si l’air du dehors assèche, pour la VMC |
| Pluie (en mm/h, la pluie en cours) | Faire refermer les fenêtres exposées |
| Rafales | Ne rien laisser ouvert par vent fort |
| Direction du vent | Savoir quelles fenêtres la pluie atteint |
| Qualité de l’air | Ne pas conseiller d’ouvrir contre la fumée quand l’air du dehors est mauvais |

Pour la qualité de l’air, trois choix : **Atmo France**, l’indice de **Hestia Weather**, ou aucune.

L’indice du jour est une précaution. Il ne mesure pas l’air devant vos fenêtres.

Une mesure absente reste inconnue : elle enlève un conseil, elle n’en invente jamais un.

## Les pièces

Le menu de l’onglet **Confort** :

- **Vue d’ensemble** : ce qui reste à régler, vos pièces, le guide d’installation.
- **Pièces** : ouvrir une pièce, en ajouter une.
- **Réglages** : ce qui vaut pour toute la maison. Qui est prévenu, le sommeil, l’absence, la lumière. L’encart **Lu dans « Ma maison »** montre ce que Confort prend dans cette page commune à toutes les briques, et à quoi il s’en sert.
- **Extensions** : Hestia Weather, Versatile Thermostat, Alarmo, Aegis for Ajax, WLED… Chacune dit à quoi elle sert et a un interrupteur. Celles des volets attendent les conseils de l’été.
- **Bilan** : la note de confort sur douze mois ([plus bas](#le-bilan-du-logement)).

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

### Mesures

- **Température** : la seule obligatoire.
- **CO₂** : le plus utile. Sans lui, la pièce n’a pas de conseil d’aération.
- **Particules fines** et **COV** : ils comptent dans le niveau s’ils durent 20 minutes. Une grosse fumée compte au bout de 4 minutes, même si elle va et vient.
- **Humidité** : elle a son échelle sur la carte et sert à la VMC. Elle compte peu dans le niveau : « acceptable » au pire, si elle reste deux heures au-dessus de 70 % ou sous 30 %.
- **Présence** : elle dit que quelqu’un est là, même quand son téléphone n’y est pas.

Les limites du niveau sont écrites en dessous. Elles sont les mêmes partout ([les repères](SEUILS.md)). Seule « Humidité au-dessus de » se règle.

### Ouvertures

Pour chaque fenêtre ou porte qui donne dehors :

- son **contact** : c’est lui qui permet de prévenir sous la pluie et de dire quand refermer ;
- si elle est **abritée** par une avancée ou un balcon : la pluie n’y entre que si le vent la pousse ;
- son **exposition**, demandée seulement pour une fenêtre abritée : elle dit si ce vent arrive de face.

Pas de contact dans une pièce ? Avec un capteur de CO₂, Confort voit l’aération à la baisse du CO₂.

### Chauffage

**Pièce chauffée** : éteint, la pièce n’est jamais jugée sur sa température, et une fenêtre ouverte n’y est jamais « oubliée ». C’est le réglage d’un garage.

Le **thermostat** ou la vanne dit si le chauffage tourne. Un thermostat qui ne le dit pas ? Choisissez son **indicateur de chauffe** : une vanne, un relais, un état de marche.

### Équipements

- **VMC** : son fonctionnement, en continu ou à la demande ([la VMC](#la-vmc)).
- **Purificateur** : la carte propose de l’allumer s’il y a de la fumée.
- **Coin cuisine** (plaque, four ou hotte) : la carte dit « Mettez la hotte » avant d’ouvrir.
- **Douche** : elle lance le turbo de la VMC.

### La pièce

- Son nom, sa pièce Home Assistant et son étage.
- **Usage** : une chambre a des limites plus fraîches la nuit et une note chaque matin.
- **Même air** : les pièces ouvertes sur celle-ci, sans mur ni porte entre elles. Elles ont le même conseil, et chacune son niveau.

## Qui est prévenu

Dans **Réglages**, choisissez les téléphones. **Personne n’est prévenu tant que vous n’avez rien choisi.** Le téléphone apparaît quand l’application Home Assistant y est installée.

Confort écrit rarement :

- une fenêtre ouverte sous la pluie, dans la tempête ou oubliée au froid ;
- un air vraiment chargé : 1 500 ppm de CO₂ depuis dix minutes, tout est fermé ;
- beaucoup de fumée qui dure.

Et il se retient :

- rien quand la maison est vide (l’alarme armée en totale, sinon tous les téléphones partis, sinon les heures de la semaine si « Ma maison » dit « Vide en journée ») ;
- rien pour l’air d’une chambre qui dort ;
- une fenêtre ouverte est dite deux fois au plus ;
- un problème qui revient trois jours sur quatorze à la même heure reste sur la carte, et n’est notifié que s’il est pire que d’habitude.

La notification s’efface seule quand elle ne sert plus. Son bouton **C’est voulu** fait taire ce sujet jusqu’à minuit, six heures au moins.

## Lire les cartes

### Le niveau

Quatre barres et un mot : **confortable** (vert), **acceptable** (jaune), **inconfortable** (orange), **très inconfortable** (rouge). C’est le pire de la température et de l’air, avec sa cause : « acceptable, un peu frais ».

### Le conseil

Un seul à la fois, le premier qui compte :

| Conseil | Couleur |
| --- | --- |
| Fermez, il pleut · Fermez, le vent souffle fort | Rouge (orange pour des rafales sans tempête) |
| Fermez la fenêtre | Orange |
| Aérez | Orange, rouge au-dessus de 2 000 ppm |
| Mettez la hotte · Allumez le purificateur | Orange, rouge si la fumée est forte |
| Attendez que le vent tombe · Attendez que la pluie soit passée | Bleu |
| Vous pouvez refermer | Vert |
| Laissez ouvert | Bleu |
| Rien à faire | Bleu |
| Mesures en attente | Gris |

« Rien à faire » ne cache rien : la mesure est toujours dite, « Il fait un peu frais : 19,4 °C ».

**C’est voulu** : la fenêtre est ouverte exprès ? Un appui, et Confort n’en parle plus de la journée.

### Pendant une aération

Après 2 minutes d’ouverture, ou tout de suite si Confort a demandé d’aérer, la carte dit « Laissez ouvert » tant que le CO₂ baisse, puis « Vous pouvez refermer » quand l’air est renouvelé ou ne s’améliore plus. Sans capteur de CO₂ : dix minutes, cinq quand il gèle.

### Choisir un format

L’éditeur range les cartes en trois familles. On choisit la famille, puis la carte.

| Famille | Cartes |
| --- | --- |
| Grandes cartes | Mon logement, Pièce complète, Tuile du logement, Tuile d’une pièce |
| À la carte | Mesures, Température, Humidité, Air, Aujourd’hui, La nuit dernière, Semaine d’une pièce, À savoir, Vos pièces, Nuits, Semaine du logement |
| Petites cartes | Ligne et Alerte, pour une pièce ou pour le logement. Une alerte se montre seulement s’il y a un geste à faire |

Sous les cartes, des groupes repliables règlent chaque partie :

- **Contenu** : les parties à montrer, et leur ordre.
- **Haut de la carte** : le niveau, la température, « Rien à faire ». Un geste à faire reste toujours visible.
- **Un groupe par partie** : par exemple les mesures de « Pourquoi », sur leur échelle ou en chiffres, ou les pièces de la liste, leur ordre et ce qui s’affiche à droite.
- **Fonctionnalités** : un appui et un appui long ouvrent la carte complète, une page de votre choix, ou rien.
- **Visuel et performance** : les animations.

**Parties repliables** : sur les grandes cartes, un appui sur le titre d’une partie la replie ou la déplie. Repliée, elle garde l’essentiel à côté de son titre. Au départ, « Pourquoi » ou « Vos pièces » est ouvert et le reste est replié ; **Repliées au départ** change ce choix. Une tuile se déplie d’un appui, et un appui long ouvre la carte complète.

**Voir l’historique** : un appui sur une mesure ouvre sa fiche dans Home Assistant, avec son historique : température, humidité, CO₂, particules, COV, température dehors, fenêtre. Le niveau, la journée, la semaine et la note de la nuit ouvrent ceux de Confort. Sur une tuile repliée, l’appui déplie d’abord la tuile.

**L’air en anneaux** : CO₂, particules et COV ont chacun leur anneau, coupé en quatre parts, une par niveau. Le même endroit veut dire la même chose sur les trois. Au centre, le moins bon niveau ; une flèche dit si la mesure monte ou baisse depuis une demi-heure. « Voir les seuils » montre les échelles et leurs limites. **Présentation** permet de garder les échelles, ou seulement les chiffres. « Si ça dure » : particules et COV comptent après vingt minutes.

**Le conseil et son anneau** : le haut de la carte prend la couleur du conseil. Bleu, il n’y a rien à faire ; vert, une bonne nouvelle ; orange, un geste utile ; rouge, ça presse ; gris, les capteurs ne répondent pas. L’anneau montre la mesure en cause, sur quatre parts, une par niveau. Plein avec une coche, tout va bien ; plein avec un dessin, aucune mesure n’est en cause, par exemple quand il pleut. Un appui sur l’anneau ouvre l’historique de la mesure. Quand c’est la température qui gêne, elle passe dans l’anneau au lieu d’être à côté du nom.

**Température affichée** : sur les cartes du logement, choisissez dehors, la moyenne de toute la maison, celle des pièces chauffées, ou aucune.

Sans réglage, une carte montre tout ce qui est utile.

La carte **Hestia Confort · bilan** montre le bilan du logement, résumé ou complet.

## Le bilan du logement

Le bilan dit si le logement a été confortable sur les **douze derniers mois**. Il est dans le menu de l’onglet **Confort**, page **Bilan**, et sur la carte **Hestia Confort · bilan**.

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

## La VMC

Hestia-FB ne commande pas votre VMC. Ses entités « VMC conseillée » et « Turbo conseillé » servent à vos automatisations.

- Dans **Équipements**, choisissez son **Fonctionnement** :
  - **En continu** : une VMC classique. Sa petite vitesse ne s’arrête jamais ; « VMC conseillée » reste allumée.
  - **À la demande** : un extracteur, lancé quand il aide (air trop humide alors que dehors est plus sec, ou trop de CO₂). Jamais pendant la nuit de la pièce. Une heure de marche sans effet le met au repos deux heures, puis plus.
- **Turbo conseillé** : avec une grande vitesse, il s’allume pendant une douche (dans une pièce qui en a une) ou dès 1 500 ppm de CO₂. La nuit, une douche ne lance le turbo que 20 minutes.
- Une VMC arrêtée à la main pendant qu’elle était conseillée : vous avez raison, rien n’est redemandé pendant deux heures, sauf une nouvelle douche.

## Pour vos automatisations

Les entités disent **exactement ce que dit la carte** : même conseil, même pastille, même couleur.

### Une pièce seule

| Entité | Ce qu’elle dit |
| --- | --- |
| **Conseil** | Le titre de la carte : Rien à faire · Aérez · Vous pouvez refermer… En attributs : `geste` (stable, pour les automatisations), `precision` (la phrase de la carte), `raison`, `pastille` |
| **Niveau de confort** | `comfortable`, `acceptable`, `uncomfortable`, `very_uncomfortable` |
| **Note de la nuit** | De A à E, pour une chambre |
| **État** | La couleur de la carte, en valeur stable : `calm`, `benefit`, `action`, `urgent`, `neutral` |
| **Couleur** | La couleur de la carte, en `#rrggbb`. En attributs : `rgb_color`, et `hs_color` saturée pour une lumière |
| **Humidité** | Dans votre plage · Légèrement humide · Air humide · Très humide · (et sec) |
| **Chauffage observé** | Chauffe en cours · Au repos · Arrêté · Rafraîchit · Inconnu · Non configuré (attribut `source` : indicateur, hvac_action ou mode) |
| **Geste à faire** | Oui quand la carte demande un geste maintenant |
| **Aération conseillée** | Oui quand la carte dit « Aérez » |
| **Fenêtres à refermer** | Oui quand la carte dit de refermer |
| **VMC conseillée** | Oui quand la petite vitesse de la VMC doit tourner ([la VMC](#la-vmc)) |
| **Turbo conseillé** | Oui pendant une douche ou dès 1 500 ppm de CO₂ ; seulement dans la pièce qui a la grande vitesse |
| **Trop humide** | Oui au-dessus de votre limite d’humidité |

Valeurs de `geste` : `none`, `open`, `keep_open`, `close`, `hood`, `purify`, `check_sensors`.

En diagnostic (masquée) : **Raison**, avec `nothing`, `rain`, `gust`, `forgotten`, `air`, `smoke` ou `airing`. Et **Couverture des données**.

### Des pièces qui partagent le même air

« Salon · Cuisine » a son propre appareil, avec **Conseil**, **État**, **Couleur** et les quatre oui/non de geste.
Il porte aussi les mesures de la pièce où « Même air » est coché (« Humidité · Salon »…). L’autre pièce garde son appareil avec ses mesures : Niveau de confort, Humidité, Trop humide, Chauffage observé.

### Mon logement

| Entité | Ce qu’elle dit |
| --- | --- |
| **Pièces demandant un geste** | Leur nombre ; leurs noms en attribut |
| **Conseil** | Le geste le plus important : « Salon : Aérez », ou Rien à faire |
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

Pour un message sur le téléphone, choisissez-le dans [Qui est prévenu](#qui-est-prévenu). Pour autre chose, une enceinte par exemple, l’événement part à chaque notification :

```yaml
triggers:
  - trigger: event
    event_type: hestia_comfort_conseil
actions:
  - action: tts.speak
    target:
      entity_id: tts.maison
    data:
      media_player_entity_id: media_player.salon
      message: "{{ trigger.event.data.titre }}. {{ trigger.event.data.phrase }}"
```

L’événement `hestia_comfort_conseil` part même si personne n’est choisi dans « Qui est prévenu ». Ses données : `piece`, `famille` (`urgence` ou `securite`), `sujet` (`rain`, `gust`, `forgotten`, `air`, `smoke`), `titre`, `phrase`, `nuit`.

Hestia-FB ne commande que la lumière du conseil : ces automatisations restent les vôtres.

## La lumière du conseil

Un bandeau WLED ou une ampoule couleur peut montrer le conseil, pour tout le logement ou pièce par pièce. Réglez-la dans **Réglages → Lumières**.

- Bleu : tout va bien. Vert : vous pouvez refermer. Orange : un geste à faire. Rouge : à faire maintenant.
- Vous choisissez quand elle peut s’allumer : la nuit ou non, seulement quand quelqu’un est là.
- C’est la seule chose que Hestia Confort commande.
