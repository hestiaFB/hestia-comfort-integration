# Dépannage

Commencez par l’**Accueil Hestia-FB** : il dit ce qui va, et ce qui reste à régler en orange.

Puis ouvrez l’onglet **Confort** : **À régler** liste chaque problème, avec un lien vers le bon réglage.

- [Un capteur ne répond pas](#un-capteur-ne-répond-pas)
- [Mesures en chargement ou absentes](#mesures-en-chargement-ou-absentes)
- [Calcul arrêté dans une pièce](#calcul-arrêté-dans-une-pièce)
- [La carte est invisible](#la-carte-est-invisible)
- [L’extérieur et Hestia Weather](#lextérieur-et-hestia-weather)
- [La qualité de l’air](#la-qualité-de-lair)
- [Un conseil semble faux](#un-conseil-semble-faux)
- [Pas de notification](#pas-de-notification)
- [Le bilan n’a pas encore de note](#le-bilan-na-pas-encore-de-note)
- [Les journaux](#les-journaux)
- [Signaler un problème](#signaler-un-problème)

## Un capteur ne répond pas

Exemple : « Cuisine : le CO₂ ne répond pas · Depuis 2 h ».

Home Assistant dit que ce capteur est indisponible ou inconnu.

1. Ouvrez le capteur dans Home Assistant : sa pile, sa connexion, son intégration.
2. S’il revient, Hestia-FB le reprend tout seul.
3. S’il est remplacé, choisissez le nouveau dans les réglages de la pièce.

« **N’existe plus** » : l’entité a été supprimée ou renommée. Choisissez-la à nouveau.

Ce qui manque reste inconnu : Hestia-FB conseille avec le reste. Seule la température de la pièce est indispensable.

Beaucoup de capteurs n’envoient une valeur que quand elle change. Une valeur stable reste valable tant que l’appareil donne signe de vie, et au plus 3 heures.

## Mesures en chargement ou absentes

**Mesures en attente**, en gris : aucun capteur de la pièce ne répond. Juste après un démarrage, attendez quelques minutes. Sinon, voir [un capteur ne répond pas](#un-capteur-ne-répond-pas).

Un capteur secondaire muet (le CO₂, par exemple) enlève seulement les conseils qui en dépendent. La carte dit « air non mesuré ».

## Calcul arrêté dans une pièce

Home Assistant n’a pas pu démarrer cette pièce.

1. Vérifiez ses capteurs dans ses réglages.
2. **Paramètres → Appareils et services → Hestia Comfort** : rechargez la pièce.
3. Si rien ne change, regardez [les journaux](#les-journaux).

## La carte est invisible

La carte est fournie par l’intégration : rien à installer à part.

- **Juste après une mise à jour** : redémarrez Home Assistant, puis rechargez la page.
- **Dans l’application Home Assistant** : **Paramètres → Application compagnon → Dépannage → Réinitialiser le cache du frontend**.
- **Vous aviez installé l’ancienne carte Confort à part, dans HACS** : supprimez-la de HACS, puis rechargez la page. Vos cartes restent en place.
- **« Ouvrez Hestia Confort dans la barre latérale »** : aucune pièce n’est encore créée.
- **« Connexion indisponible »** : la carte réessaie seule. Vérifiez que Home Assistant répond.

## L’extérieur et Hestia Weather

**« Extérieur à configurer »** : sans lui, Confort ne voit ni la pluie, ni le vent, ni une fenêtre oubliée au froid. Appuyez sur la ligne pour le régler.

**Hestia Weather est installé, mais n’est pas proposé** :

- vérifiez que Hestia Weather a au moins un lieu (onglet **Météo** du panneau Hestia-FB) ;
- Confort 4 a besoin de Hestia Weather 3.2.0 ou plus récent ;
- après l’installation de Weather, redémarrez Home Assistant.

**La liaison s’est coupée toute seule** : elle se règle des deux côtés. Un interrupteur éteint dans Hestia Weather (**Réglages → Extensions → Hestia Confort**), ou **Vos propres capteurs** choisi dans Confort, la coupe des deux côtés. Rallumez-la depuis l’un ou l’autre.

**Une mesure du dehors à changer** : avec Hestia Weather, elles sont reprises de sa station et ne se choisissent pas dans Confort. Changez la station dans Hestia Weather, ou choisissez **Vos propres capteurs**.

## La qualité de l’air

**« Pollution · ne répond pas »** : la source de l’indice ne donne plus de valeur.

Le conseil reste valable : cet indice ne sert qu’à ne pas ouvrir contre la fumée quand le dehors est pollué.

**Atmo France est en panne** : avec Hestia Weather 2.5.7 ou plus, choisissez une station WAQI dans **Weather → Qualité de l’air**. Confort suit ce choix, sans autre réglage.

**Votre propre capteur de pollution** est gardé tel quel : il ne suit pas Hestia Weather.

## Un conseil semble faux

Regardez **Pourquoi** sur la carte **Pièce complète** : chaque mesure y est sur son échelle.

Vérifiez aussi les réglages de la pièce :

- **l’exposition** et **abrité** d’une fenêtre : ils décident si la pluie l’atteint ;
- **Pièce chauffée** (onglet Chauffage), à éteindre pour un garage ;
- **Usage** (onglet La pièce) : une chambre a d’autres limites la nuit ;
- **Sommeil** (Réglages) : l’heure du coucher et du lever.

« **Rien à faire** » alors que la pièce est inconfortable ? Aucun geste simple n’est sûr d’aider, ou Confort se retient : la maison est vide, la chambre dort, ou vous avez dit « C’est voulu ». La carte le dit avec la mesure.

Le conseil « Aérez » demande 1 500 ppm de CO₂ depuis dix minutes. Entre 1 000 et 1 500, la pièce est « acceptable », sans rien demander.

## Pas de notification

1. **Réglages → Qui est prévenu** : un téléphone est-il choisi ?
2. Aucun téléphone dans la liste ? Installez l’application Home Assistant dessus, ouvrez-la une fois, puis rechargez la page.
3. Confort écrit rarement : la carte dit souvent quelque chose sans notifier ([quand Confort parle](SEUILS.md#quand-confort-parle)).

**Deux fois le même message** : une automatisation envoie déjà l’événement `hestia_comfort_conseil`. Gardez l’un ou l’autre.

## Le bilan n’a pas encore de note

**« Pas encore de note »** ou **« pas encore assez de mesures »** : il faut deux semaines de mesures pour noter un thème. Le bilan se remplit seul.

Le bilan lit les statistiques à long terme de Home Assistant. Un capteur sans statistiques (sans `state_class: measurement`) ne compte pas : ses mois passés restent vides.

**« Le bilan n’a pas pu être chargé »** : vérifiez que l’enregistreur de Home Assistant est actif, puis rechargez la page.

## Les journaux

**Paramètres → Système → Journaux**, puis cherchez « comfort ».

Pour plus de détails, ajoutez dans `configuration.yaml`, puis redémarrez :

```yaml
logger:
  default: warning
  logs:
    custom_components.hestia_comfort: debug
```

Retirez-le une fois le problème trouvé : les journaux grossissent vite.

## Signaler un problème

Ouvrez un ticket sur [GitHub](https://github.com/hestiaFB/hestia-comfort-integration/issues), avec :

- les versions de Home Assistant, Hestia Confort et Hestia Weather ;
- la pièce concernée et ce que dit la carte ;
- une capture de la carte **Pièce complète** ;
- le **fichier de diagnostic** de la pièce (ci-dessous) ;
- les lignes des journaux qui contiennent « comfort ».

Retirez vos informations personnelles avant d’envoyer.

### Le fichier de diagnostic

**Paramètres → Appareils et services → Hestia Comfort**, puis, sur la ligne de la pièce, **⋮ → Télécharger les diagnostics**. Glissez le fichier dans le ticket.

Il contient ce que Hestia-FB calcule pour la pièce : le conseil tel que la carte le reçoit, les mesures lues, l’état brut de chaque capteur choisi (et du thermostat). Les coordonnées de la maison sont retirées. Les noms des capteurs restent : relisez-le si certains vous semblent trop personnels.
