# Les repères

Les limites de Hestia Confort 4. Elles sont les mêmes pour toutes les maisons : rien n’est appris, rien ne se règle pièce par pièce.

## Le niveau de confort

Une pièce prend le **pire** de ses niveaux, jamais leur moyenne.

| Mesure | Confortable | Acceptable | Inconfortable | Très inconfortable |
|---|---|---|---|---|
| Température, éveillé | 20 à 26 °C | 18 à 28 °C | 16 à 30 °C | au-delà |
| Température, chambre qui dort | 17 à 24 °C | 15 à 26 °C | 13 à 28 °C | au-delà |
| CO₂ | sous 1 000 ppm | dès 1 000 | dès 1 500 | dès 2 000 |
| Particules PM2.5, pendant 20 minutes | sous 15 µg/m³ | dès 15 | dès 35 | dès 75 |
| Humidité, pendant 2 heures | 30 à 70 % | au-delà | jamais | jamais |
| Odeurs (COV), pendant 20 minutes | comme d’habitude | 1,5 fois l’habitude de la pièce | jamais | jamais |

- Le niveau dit toujours le **confort lui-même**. Ni le thermostat ni la présence ne le changent : 17 °C en journée est inconfortable, voulu ou non.
- « **Personne** » s’affiche à côté d’un niveau qui n’est pas confortable si la maison est vide, ou si les capteurs de présence de la pièce n’ont vu personne depuis 30 minutes. Le mode du chauffage (éco, hors gel) reste dans Hestia Chauffage.
- Une pièce **non chauffée** (un garage) n’a pas de niveau.
- L’indice COV dépend du capteur : il se compare seulement à l’habitude de la pièce, la médiane de ses 14 derniers jours. La carte montre la mesure du capteur, l’habitude de la pièce et la limite.
- Une grosse fumée n’attend pas 20 minutes : à 100 µg/m³ ou plus pendant 4 des 10 dernières minutes, le niveau passe tout de suite à « très inconfortable ».
- Pour ne pas clignoter sur une limite, un niveau ne redescend qu’une fois la mesure nettement repassée : 0,3 °C, 50 ppm, 3 µg/m³. Un redémarrage ou un capteur muet moins d’une heure n’y change rien.

## Quand Confort parle

| Raison | Quand | Notification |
|---|---|---|
| Pluie | une fenêtre ouverte que la pluie peut atteindre | oui |
| Rafales | une fenêtre ouverte, dès 45 km/h | dès 60 km/h |
| Fenêtre oubliée | moins de 10 °C dehors, pièce chauffée, ouverte 20 minutes ou plus et 2 °C perdus, ou 20 minutes après « Vous pouvez refermer » | oui |
| Air chargé | 1 500 ppm depuis dix minutes, tout est fermé | oui, puis deux rappels au plus au-dessus de 2 000 ppm |
| Fumée | 35 µg/m³ depuis 20 minutes, ou 100 µg/m³ pendant 4 des 10 dernières minutes | dès 75 µg/m³ |
| Attendre | air chargé ou fumée, mais des rafales dès 60 km/h, ou une pluie qui atteint toutes les fenêtres (sauf au-dessus de 2 000 ppm) | non, elle part quand le temps le permet |
| Refermer | l’air est sous 900 ppm, ou ne s’améliore plus | non |

Aérer par mauvais temps :

- Rafales de 45 à 60 km/h : « Aérez », quelques minutes. « Fermez » attend que l’air soit renouvelé, ou dix minutes et un air repassé sous 1 400 ppm.
- Pluie : Confort nomme une fenêtre qu’elle n’atteint pas. Au-dessus de 2 000 ppm sans fenêtre abritée, « Aérez » quand même : « Fermez, il pleut » attend aussi dix minutes et un air repassé sous 1 400 ppm.
- Les rafales, comme la pluie, comptent encore 30 minutes après la dernière : le conseil ne change pas à chaque accalmie. Une fenêtre ouverte pendant l’accalmie n’est pas signalée.

Jamais de notification quand la maison est vide. Jamais pour l’air d’une chambre qui dort. Jamais plus d’une pour l’air de toute la maison en trois heures, sauf les rappels.

## Les notes de A à E

Chaque moment vaut 100, 70, 40 ou 10 points selon son niveau. La note est leur moyenne : A dès 85, B dès 70, C dès 55, D dès 40, sinon E.

Le **Bilan** du logement sur douze mois a son propre calcul, celui de la norme EN 16798-1 ([le bilan](guide.md#le-bilan-du-logement)).

## D’où viennent ces limites

- **CO₂** : le HCSP demande d’agir à 1 500 ppm dans les lieux recevant du public. Hestia-FB reprend cette valeur pour le logement et choisit 1 000 et 2 000 autour.
- **Particules** : 15 µg/m³ est la moyenne sur 24 heures conseillée par l’OMS et 75 son premier objectif intermédiaire ; 35 est un choix de Hestia-FB entre les deux. Elles sont comparées à la mesure du moment : ce n’est pas une mesure de l’exposition sur une journée.
- **Température** : des choix de Hestia-FB, autour des plages de la norme EN 16798-1, plus fraîches la nuit.
- **Humidité** : l’ADEME conseille 40 à 60 %. « Trop humide » part de 60 %, réglable pour chaque pièce.
- **COV** : un indice relatif, propre à chaque capteur. Il ne mesure pas un danger.

Sources :

- [HCSP, avis du 21 janvier 2022](https://www.hcsp.fr/hcspi/Explore.cgi/avisrapportsdomaine?clefr=1154).
- [OMS, lignes directrices 2021](https://www.who.int/fr/news-room/questions-and-answers/item/who-global-air-quality-guidelines).
- [ADEME, Respirer un air sain chez soi](https://agirpourlatransition.ademe.fr/particuliers/proteger-sante/eviter-polluants/respirer-air-sain-chez-soi).
- [Sensirion, What is Sensirion’s VOC Index?](https://sensirion.com/en/media/documents/02232963/6294E043/Info_Note_VOC_Index.pdf).
- [UBA / AIR, limites d’interprétation des COV totaux](https://www.umweltbundesamt.de/en/topics/health/commissions-working-groups/german-committee-on-indoor-air-guide-values).
