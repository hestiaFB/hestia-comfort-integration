# Versions du moteur de conseil

Le moteur de conseil (`custom_components/hestia_comfort/engine/`) a son propre numéro, à part de celui de l'intégration : `VERSION` dans `engine/__init__.py`.

Le panneau l'affiche dans « Versions et liens ». On sait ainsi, conseil par conseil, quelle version l'a donné, et on peut comparer avant et après une amélioration.

## La règle

Règle revue par Frank le 5 novembre 2026, à partir de 3.9.0 : le numéro du milieu ne monte plus à chaque ajout.

- **Majeur** (3.9.0 → 4.0.0) : une nouvelle génération du moteur ; les jumeaux appris ne sont pas repris, ils sont réappris.
- **Mineur** (3.9.0 → 3.10.0) : un changement intermédiaire : un nouveau geste, une nouvelle source ou une nouvelle série de questions, une autre façon de décider pour toutes les pièces.
- **Correctif** (3.9.0 → 3.9.1) : un petit ajout, un réglage, un calcul affiné ou une correction.

En cas de doute entre les deux derniers, c'est un correctif.

Chaque changement du moteur monte son numéro et ajoute une ligne ci-dessous, la plus récente en haut.

Chaque version a aussi sa ligne en mots simples dans [CHANGELOG-MOTEUR.md](../../CHANGELOG-MOTEUR.md), le changelog du moteur publié avec Confort (règle dans [RELEASES.md](../../RELEASES.md)). Ici, le détail technique ; là-bas, ce que la famille voit changer.

## Historique

### 4.0.2 — 30 décembre 2026

- `home_empty` : sans alarme ni personnes, l'occupation vient de « Ma maison » (`occupation`, `home_sheet.empty_hours`). `vide_journee` : les heures de `journee_vide`, sinon 08:30 à 17:30 ; `teletravail` et `toujours` : jamais vide. Fiche sans réponse : `journee_vide` seul, comme avant.
- `async_follow` donne une fois `vide_journee` à la fiche quand `journee_vide` est réglé, sans remplacer une réponse.
- Les volets d'une fenêtre (`cover_entity`…) ne sont plus vérifiés, proposés ni surveillés : aucun conseil ne les lit. Ils restent enregistrés.
- Tests : test_presence, test_home_sheet, test_evolution_adapter.

### 4.0.1 — 30 décembre 2026

Issue 118. Qui dit que la maison est vide (`room/presence.py`, `home_empty`) :
- `journee_vide` (« Souvent vide ») ne compte plus que si ni l'alarme ni les personnes ne disent rien. En 4.0.0, ces heures passaient avant une alarme désarmée ; en 3.x l'alarme passait avant.
- Les personnes sont lues sur `person.*` (`someone_home`), plus sur `zone.home` : l'attribut `persons` ne liste que les présents, il est vide quand tout le monde est parti, et l'absence n'était jamais vue. Une personne d'état inconnu et personne à la maison : on ne sait pas.
- `people.ALARMS` : les alarmes lues d'office, chacune une extension avec son interrupteur : Alarmo, puis Aegis for Ajax (`aegis_ajax`). Aegis crée aussi une alarme par groupe (`_group_` dans l'identifiant unique) : écartées, un groupe armé ne dit pas que la maison est vide.
- Tests : test_presence.

### 4.0.0 — 27 décembre 2026

Moteur refait de zéro (Frank, 26/12 : « repart vraiment sur une feuille blanche »). L'ancien (`advisor/`, et le moteur 2.x encore calculé en double) est supprimé ; ses fichiers restent dans l'historique git, étiquette `v3.5.0b4`.
- `engine/level.py` : le niveau (0 à 3), pire de la température et de l'air ; hystérésis par mesure (`MARGINS`), 20 min pour PM2.5 et COV (`LASTING`), COV contre 1,5 × la médiane de 14 jours, « acceptable » au plus. Pièce non chauffée : pas de niveau.
- Grosse fumée (28/12, 16 jours de vrais pics de cuisine) : `HEAVY_SMOKE` 100 µg/m³ pendant `HEAVY_LASTS` 5 min, pour le niveau (`_heavy`) comme pour le conseil (`House._smoke`). Contre la règle de 20 min seule : les mêmes soirs plus un, 10 à 15 min plus tôt. 150 µg/m³ pendant 3 min écarté : parle quand l'air redescend déjà.
- `Memory.levels` garde le niveau et son heure (`HELD`, 1 h), écrits avec le journal de la pièce : la marge tient à travers un redémarrage ou un capteur muet.
- `RULES` (`engine/journal.py`) monte à chaque changement des limites du niveau : au démarrage suivant, les jours que l'historique de Home Assistant garde encore sont rejugés (`Journal.replay`). Même chose quand la pièce devient chauffée ou chambre.
- Humidité : `HUMIDITY` (30, 70 %), 1 au plus ; `Journal.lasting` dit depuis deux heures de quel côté elle est (douze cases de suite, marge de 3 points pour en sortir), pour le niveau du moment comme pour l'historique.
- `level["nobody"]` : maison vide, ou capteurs de présence de la pièce muets depuis 30 min (`room/presence.py`, `room_vacant`). N'entre ni dans le niveau, ni dans le journal, ni dans les notes. Le mode du thermostat n'est lu nulle part : il reste à Chauffage (choix de Frank, 27/12 : « il ne faut pas tout mélanger »).
- `engine/house.py` : un conseil par air (« unité »), le premier vrai par `rank` ; `Memory` par unité, gardée au redémarrage (`home.py`, magasin `hestia_comfort.house`) ; notifications (`Notice`) avec leurs repos : `HOME_AIR_REST`, `SAME_REST`, `REMINDERS`, `SAID_PER_OPENING`, habitude `HABIT_*`.
- Vent et pluie avant d'ouvrir : `House._sky` (attendre, ou ajouter une note), `Memory.asked` et `_borne` (pas de « Fermez » tant que l'aération demandée sert encore), `Memory.gusts` (rafales de la dernière demi-heure, `WIND_KEPT`).
- `engine/journal.py` : la suite des niveaux de chaque pièce, d'où viennent la journée, la nuit, la semaine et les notes A à E (100, 70, 40, 10 points ; 85, 70, 55, 40).
- `engine/words.py` : chaque phrase sort en français et en anglais (`{fr, en}`) ; `engine/i18n_en.py`.
- Vue version 2 (`VIEW_VERSION`), commandes `hestia_comfort/respond` et `hestia_comfort/set_notify`.
- Gardés de la 3.x : VMC et turbo (`ventilation.py`), douche (`shower.py`), lumière du conseil (`light_plan.py`), bilan sur douze mois (`review.py`).
- Tests : test_level, test_house, test_journal, test_card_examples.

### 3.25.0 — 19 décembre 2026

Bilan de la maison du 6 au 19/12 (14 jours, moteur 3.24.1) : 4,5 urgences par jour au Salon · Cuisine, pour un objectif de 1 à 2 ; effets mesurés à l'opposé des effets prévus (COV −36/+20, CO₂ −115/+74) ; 29 « À essayer », aucun fait. Choix de Frank (19/12) : une seule règle, « un geste n'arrive dans la bannière que si son effet est prouvé dans cette pièce, urgences comprises ; sinon, c'est un fait dans « À savoir » ».
- `decide` : seul `PROVEN` va dans la bannière. La branche `REINFORCED` + `significant(stricter=REINFORCED_STRICTER)` est retirée, ainsi que la constante. Un effet non prouvé reste `unproven` avec `passive`, ce qui garde la preuve vue en direct (`_seen`).
- `board.urgent_now(…, proven=)` : un sujet absent de `proven_subjects(proof)` (fenêtres, `boost:` ou `purify:` prouvés) n'entre jamais en urgence. Il ne passe pas non plus en attente, donc pas de « Toujours utile ». Au-dessus du seuil d'entrée, il va dans `Board.unproven`. `room/advice` l'écrit dans « À savoir » (`words.unproven_urgent`, clés `unproven_<sujet>` fr/en/de). `urgent_decision` ne retient que des gestes prouvés (`_proven`).
- « À essayer » : `words["try"]` à None et `passive` retiré de la décision montrée. Le créneau ne garde plus de geste « essai ».
- Relevés pour le rejeu (`advisor_store.record`, `prune_records`) : `releves/<pièce>-<jour>.jsonl`, une ligne par pas (mesures, `planche` lue par la carte, ce qui est affiché). L'instantané sans les jumeaux tous les quarts d'heure, les jumeaux au début de chaque jour et quand ils changent. La nuit, les jours passés sont gzippés et ceux de plus de 14 jours retirés. Seulement avec les outils d'analyse. Environ 1,3 Mo par pièce pour le jour en cours, 180 Ko par jour passé.
- Tests : test_effet_prouve, test_releves_rejeu ; test_api_gestures prend l'effet COV de sa photo du labo pour prouvé.

### 3.24.1 — 4 décembre 2026

Issue 93 (4/12) : une maison en face cache presque tout le soleil d'une fenêtre au sud ; l'apprentissage, qui apprend un seul coefficient de soleil pour la pièce, ne peut pas tenir à la fois le soleil bas caché de l'hiver et le soleil haut de l'été.
- Fenêtre : `obstacle` = `low`, `medium` ou `high` (choix de Frank, 4/12 : un choix simple plutôt que des mesures), soit le haut de l'obstacle à 15°, 25° ou 45° au-dessus de l'horizon vu de l'appui (`room/advice.OBSTACLES`). À 48° N, le soleil de midi est à 18° en décembre, 41° aux équinoxes, 65° en juin. `_overhang` le porte dans `Overhang` (`obstacle_distance` 10 m, `obstacle_rise` = 10 × tan(angle) ; profondeur 0 = sans avancée).
- `physics/sunlight.lit_share` : l'ombre de l'obstacle monte du bas de la fenêtre jusqu'à `obstacle_rise − obstacle_distance × tan(angle de profil)`, l'avancée descend du haut ; la part éclairée est le reste. `sky_share` : diffus × (1 − 0,5 × sin(angle du haut de l'obstacle)), et `SKY_UNDER` sous une avancée. `hidden` : toute la fenêtre à l'ombre ; `facing` et `sun_hours` en tiennent compte (heures de soleil de « Bon à savoir », volets à la main fermés au soleil).
- L'obstacle est pris aussi large que la façade. Rien ne change pour une fenêtre sans obstacle.
- Tests : test_obstacle_en_face.

### 3.24.0 — 3 décembre 2026

Frank, 3/12 : « Ma maison » est le hub commun ; « si un réglage est dans le socle, utiliser celui-ci ».
- `home_sheet.from_sheet` : vitrage, murs (`lourds`/`legers` → `heavy`/`wood`), isolation (DPE A-C bien, D-E moyenne, F-G peu ; sinon année, un cran mieux avec travaux combles ou murs), ventilation, habitants. `with_sheet` : la fiche avant le `foyer` de Confort (repli quand la fiche se tait). Lu à chaque `SIGNAL_HOME`.
- `room/advice.spec` : `ventilation`, `people`. `first_twins` : VMC (`VMC_CHANGES` = 0,3 vol/h) ajoutée aux fuites du jumeau de chaleur (part perdue `VMC_HEAT` : 1 simple flux, 0,2 double flux) ; `airfit.first(kind, people, vented)` : fuites ×2 avec VMC, sources de CO₂ et d'eau × habitants / 2 (entre 0,5 et 2). Les valeurs de départ gardées dans `learned["start"]` pour `untrained`.
- Seulement les jumeaux neufs (ou refaits par `_resized`) : un jumeau appris n'est pas touché.
- Tests : test_home_sheet, test_point_3_decembre (TheHouseFromMaMaison).

### 3.23.3 — 3 décembre 2026

Maison, 24/11-03/12 : prévision faite poêle allumé trop chaude dans les pièces qui en reçoivent une part. Chambre M (part 0,169) 25,7 °C annoncés à 13 h le 1/12 (7 h 02, poêle 76 %), 20,8 °C mesurés ; rejoué sans la part du poêle : −7,0 °C à 13 h (soleil +0,1, radiateur 0). Salle de bain (part 0,24) +4,1 °C le 2/12 au soir. Cause : `AdvisorHome.house_heat_steps` tenait la dernière valeur du chemin du Salon (3 h) jusqu'au bout de l'horizon, et sans chemin la puissance du moment ; le jumeau du Salon ne connaît pas le programme du poêle.
- `house_heat_steps` : le chemin (ou la puissance du moment) suivi `STOVE_HELD` = 12 pas, puis effacé linéairement en `STOVE_FADE` = 12 pas.
- Reste : le geste du créneau (et son chiffre) est calculé une fois au début du créneau.
- Tests : test_point_3_decembre (StoveFadesForTheOtherRooms).

### 3.23.2 — 3 décembre 2026

Maison en 3.23.1 (Confort 3.3.0b1), 28/11-03/12. Repos et phrase tenus ; restaient : une urgence non suivie devenue « Rien à faire » avec « aérer 10 min aiderait » sur la ligne, la même urgence en 4 gestes en une heure, « Coupez le poêle » presque chaque soir à 23-24 °C pour 21,5.
- `RoomAdvisor` (en pause) : une urgence mise de côté (`aside_since`) dont la mesure reste ≥ `thresholds()[1]` prend la famille `rappel` ; titre `words.act_title`, ligne `aside_urgent`. `banner_level` / `level3` (advisor3.ts) : `rappel` → `action`, « Toujours utile » (`engine/verdict.STATES`).
- `board.urgent_decision` : le geste d'avant (`before`) est gardé tant qu'il baisse le sujet d'au moins `KEEP_SHARE` = 0,5 de ce que fait le meilleur ; sinon un geste du même type qui fait 0,8. `RoomAdvisor.urgent_side` : le côté des fenêtres (`first_windows`) gardé pour la même urgence tant qu'elle est dans `board.asked`.
- `decide.STOVE_LIMIT` = 26 °C : la règle `overheat` (« Coupez le poêle ») demande aussi `now.air >= STOVE_LIMIT`. En dessous, poêle allumé et pièce au-delà de consigne + `overheat` : `stove_idle` = `{"house": air}`, astuce `stove_house` de `knowing.stove_at_its_lowest`.
- Tests : test_point_3_decembre ; test_advisor_thermostat et test_bilan_15_novembre passés à 26,3 et 26,4 °C.

### 3.23.1 — 27 novembre 2026

Maison en 3.23.0, 25-27/11. Salon · Cuisine le 27/11 : 5 demandes (chauffage 7 h 02, COV 10 h 27, poêle 12 h 02, particules 13 h 32 → 13 h 37, COV 13 h 42 → 13 h 57). Phrase sous « Rien à faire » : 15, 20, 16 et 11 changements de sujet du 24 au 27/11 (point.sh, critère 5).
- `board.Board.ended` : l'heure où la dernière urgence montrée s'est finie (mesure sous `leave`). `urgent_now` : pendant `REST` = 60 min ensuite, une urgence n'entre que si sa mesure dépasse `enter + WORSE[subject]`. Gardé dans `state()` / `load()`. Une urgence mise de côté (patience passée) garde ses propres règles (`ASIDE`, `ASIDE_LEAST`).
- `RoomAdvisor._calm_line` : sous « Rien à faire » (famille `calme`, sans `calm_reason` ni `en_pause`), la ligne garde son sujet (`phrase_subject`, la ligne sans ses chiffres) `LINE_HOLD` = 30 min ; même sujet avec d'autres chiffres : dit tout de suite. Un autre titre repart à zéro. `line_held` était déclaré sans servir.
- Hors moteur, dans Confort 3.2.2 : la lumière ignore une pièce sans look (neutre), son état d'avant est gardé après un redémarrage, « Capteur muet ».
- Tests : test_point_27_novembre.

### 3.23.0 — 25 novembre 2026

Forum HACF, 25/11 : apprentissage à 0 % depuis des semaines, lieu Hestia Weather sans station (`outdoor_temperature` absent des sources de la maison). `_learn_twin` demandait les quatre sources, `AdvisorHome.learn` s'arrêtait sans `outdoor`.
- `forecast_past.py` (nouveau, hors `advisor/`) : `past_days=61` d'Open-Meteo (`temperature_2m`, `relative_humidity_2m`), position arrondie au dixième, un téléchargement par heure pour toute la maison (`hass.data`). Points tous les quarts d'heure, interpolés entre deux heures ; une heure sans valeur coupe la série.
- Deux séries sans entité : `hestia_comfort.prevision_temperature_dehors` et `hestia_comfort.prevision_humidite_dehors`. Elles servent de source manquante du dehors, et seulement d'elle : un capteur choisi passe avant.
- `LearningMixin._learning_sources` : les séries sont mises dans `_history_pass` du passage, pour `_learn_pass` (aérations) et `_learn_twin`.
- `AdvisorHome.learn` : les séries sont ajoutées à `history` après `night_history`. `first` (jours du soleil passé, ombre de la station) ne compte que les entités de la maison.
- `learning_check` : avec les prévisions, `no_station` et `missing` du dehors deviennent `forecast` (`scope` « part ») : un conseil, plus un blocage ni une réparation. Si Open-Meteo ne répond pas et que rien n'a été téléchargé avant, on revient à `no_station`.
- Banc (tests/test_forecast_past.py) : la pièce de test_advisor_nightly apprise avec les heures du dehors + 0,5 °C au lieu du capteur. h_env passe de 60 à 47,4 W/K (55,9 avec le capteur, vrai 25), avec le jumeau gardé et `apres` < 0,01. Un biais de 1 °C donne 39,8 : l'écart du modèle se reporte sur l'isolation apprise. C'est la limite à suivre.

### 3.22.6 — 23 novembre 2026

Maison en 3.22.5, 22-23/11. Salon · Cuisine : créneau `heat_to 20` à 7 h 03 et 8 h 18, gardé jusqu'à 16 h 19, alarme `armed_away` de 9 h 40 à 15 h 07 ; urgence COV de 7 h 33 à 8 h 18, cinq lignes (`voc` / `voc_at` alternés) ; « Aérez 20 min » + « le COV retombe en 5 min » à 18 h 35.
- `decide` : avec `absent` dans `forbidden`, les gestes `heat_*` et les appareils (`DEVICES`, et leur `_off`) sont retirés comme `open`/`open_more`.
- `board.held_back` : `absent` retient aussi `heat_*` et les appareils, pour que le plan du créneau tombe (`held_plan`) au lieu de rester affiché.
- `words.phrase` (co2, particles, voc) : geste minuté et retour sous le seuil avant sa fin → `{subject}_during` pour les trois sujets (avant : co2 seul). particles et voc après un geste minuté → `{subject}_long`, sans minutes ni heure (avant : `_after` ou `_at`). co2 garde `_after` / `_at`.
- Hors moteur, dans Confort 3.1.4 : `schedule_link._entity_id` cherche Prochain changement d'abord sur l'appareil du thermostat (plateforme `chauffage`, `translation_key == "next_change"` ou classe `timestamp`), puis par unique id (issue #42). Le `hvac_mode` « off » et Prochain changement sans Préréglage prévu viennent de la PR #81.
- Tests : test_advisor_air (`_during`, `_long`, ligne stable), test_advisor_thermostat `test_nobody_home_no_heating_to_set_back`, test_bilan_18_novembre `test_nobody_home_holds_back_the_heating_and_the_devices_too`, test_schedule `FoundOnTheThermostatsDevice`.

### 3.22.5 — 21 novembre 2026

Maison en 3.22.4, 21/11, Salon · Cuisine (PM2.5 salon 9, cuisine 24, COV 254) : fenêtres ouvertes à 10 h 56 min 25 s, « Aérez » jusqu'à 10 h 58 min 57 s, « Aération en cours · refermez vers 11 h 06 », puis « Refermez » à 11 h ; pas de « Ouvrez aussi ». Chambre A : ligne du créneau « vers 8 h 15 » à 10 h 57, plan gardé par 3.1.0b18 (sans `title_now`).
- `RoomAdvisor._opening(since=…)` : l'ouverture part du `last_changed` le plus ancien des contacts ouverts (borné à `now`), et non du pas à WINDOW_SETTLE ; le pas à WINDOW_AGED voit `young` faux.
- `spec()["others"]` : pour co2, pm25 et voc, les capteurs des autres pièces de l'air partagé (COV sans unité seulement). `parts[].measures` : source → entité.
- `RoomAdvisor._measures` : la valeur valide la plus haute (vérifiée par `Checker`) remplace celle de la pièce ; `self.worst[kind]` dit son entité. L'apprentissage reste sur le capteur de la pièce (`room[kind]`). `first_windows(room, subject, worst)` : la pièce qui porte `worst` d'abord.
- `decide._open` (open_more) : après ses minutes, comme `nothing` (`closing_in`), au lieu de `now.opened` jusqu'à la fin de l'horizon.
- `decide` : geste tenu (`hold`) contre un open_more supposé meilleur, `passive=open_more` (« À essayer » à côté de « Aération en cours »).
- `board._stale` au chargement : plan non fait, geste ≠ nothing, sans `title_now` (ou sans `try_now` s'il est à essayer) → oublié, replanifié pour le reste du créneau. `planned["try_now"]` pour un créneau à essayer, utilisé quand `left.after is None`.
- Tests : tests/test_maison_21_novembre.py ; tests/test_creneaux.py `test_a_plan_kept_by_an_older_version_is_planned_again`.

### 3.22.4 — 21 novembre 2026

Labo en 3.22.3, 21/11 10 h 18, Chambre A : « Prochain bon moment : cet après-midi vers 12 h, aérer 60 min ». Le créneau `apres_midi` commence à `habits.noon` (12 h), le mot du créneau ne va pas avec l'heure.
- `words.next_moment` : à 12 h, sans le mot du créneau (`next_moment_noon`), et « midi » à 12 h 00 ; fr, en, de.
- Tests : tests/test_creneaux.py `test_the_words_of_the_day`.

### 3.22.3 — 21 novembre 2026

Labo en 3.22.2, Salon · Cuisine, 21/11 : 8 h 56 urgence particules « Aérez 5 min côté Salon », 9 h 01 22 « Rien à faire » (règle nothing, « repassent seules sous 15 µg/m³ vers 9 h 20 », PM2.5 43), 9 h 06 22 de nouveau urgence (PM2.5 40) ; fenêtres fermées ; 26 et 34 µg/m³ mesurés à 9 h 20. `urgent_decision` renvoyait None quand aucun scénario ne baissait strictement le coût du sujet (prévision de baisse seule).
- `urgent_decision` : sans scénario qui aide et avec `before` (le geste demandé par cette urgence), ce geste est gardé si son coût du sujet ≤ celui de `nothing` (jamais quand aérer ferait pire, dehors plus chargé).
- `Board.urgent_now` : l'urgence finie (mesure sous le seuil de sortie) oublie son geste (`asked.pop`) ; mise de côté, elle le garde pour « … quand vous pourrez ».
- Tests : tests/test_bilan_19_novembre.py `UrgencyDoesNotGoAndComeBack`.

### 3.22.2 — 20 novembre 2026

Labo en 3.22.1, 13 h 19 : toujours « Grand soleil ». Prévisions horaires (Météo-France, met.no) « sunny » de 14 h à 16 h sans couverture ; état actuel « cloudy » partout ; station 100 à 150 W/m², à l'ombre l'après-midi (`sun_missed` None).
- `AdvisorHome._sky_now()` : `api.sky_now()` de Hestia Weather (ajout compatible de l'API v1, Weather 4.2, branche ciel-actuel), min(`sky_factor` de la couverture, `CONDITIONS` de la condition) ; None sans la méthode.
- `sun_today` : pour l'heure en cours et les `SKY_NOW_HOURS` = 2 suivantes, sky = min(prévu, maintenant).
- Choix de Frank (carte de décision, 13 h 22) : « Weather partage le ciel actuel ».

### 3.22.1 — 20 novembre 2026

Labo, 13 h 12 (Frank) : « Grand soleil » sous un ciel gris. Open-Meteo `shortwave_radiation` 395/341/321 W/m² à 12, 13, 14 h ; station 154/130/100 ; Météo-France « nuageux », met.no 51 %. `sun_missed` restait None : la station est à l'ombre l'après-midi.
- `AdvisorHome.sky` : heure UTC → min(`sky_factor` de la couverture, `CONDITIONS` de la condition) lus dans Hestia Weather. `AdvisorHome.sun_today(now)` : {heure: (soleil corrigé par `sun_missed` comme `coming`, sky)}.
- `RoomView.sky` ; `knowing.CLEAR_SKY = 0.75` : une heure sous ce ciel vaut 0 W/m² pour `strong` et `bright` (le bonus et « Grand soleil »). Éclaircies (0,6) et nuageux (0,25) en dessous.
- Tests : tests/test_soleil_gain.py (nuageux, nuageux à 50 % de couverture, couvert à 90 %, quelques nuages).

### 3.22.0 — 20 novembre 2026

Frank, 11 h 39 : « trop de paramètres […] un conseil passif […] un bonus de chaleur, sans précisions, de telle heure à telle heure, suivant l'orientation ». Labo, 11 h 25 : Chambre A `glass` appris 0,013 contre 0,44 en Chambre M, mêmes fenêtres déclarées (S, volets manuels), même soleil ; le 19/11 de 11 h à 14 h sans poêle, A +0,8 °C, M +1,0 °C.
- `sun_saved` et `_dark` retirés (decide.py), `SUN_ENERGY`, `SUN_KEPT`, `SUN_STEPS` aussi. `RoomView.sun_bonus` = {closed} en saison de chauffe (pas la nuit, pas l'été, air ≤ max), None sinon.
- `sun_on_windows` : avec `sun_bonus`, la ligne sort si une heure de prévision ≥ `STRONG_SUN` (200 W/m²) reste sur la plage de la fenêtre, heure en cours comprise ; niveau renforcé ; textes `sun_bonus`, `sun_bonus_if`, `sun_open`, sans chiffre. Sans `sun_bonus` : l'ancienne règle (`sun_gain >= SUN_COUNTS`).
- `sun_gain` n'est plus calculé en saison de chauffe. `snap["soleil"]` = {rechauffe (None en saison de chauffe), bonus}.
- Tests : tests/test_soleil_gain.py réécrit (bonus, journée grise, fin du grand soleil, volets, anglais et allemand).

### 3.21.2 — 20 novembre 2026

Labo en 3.21.1, 11 h 16 : Chambres A et M à +1,5 °C/h au soleil, aucune ligne. Deux causes.
- Moteur : avec `sun_saved`, l'ancienne règle (`sun_gain >= SUN_COUNTS`) n'était plus regardée. Maintenant : `sun_saved` sous ses seuils → l'ancienne règle et son texte (« +N °C dans la pièce »).
- Carte (hors moteur) : `dayEvents` (card/src/views/full.ts) ne gardait que chauffage, pluie, température ; une ligne de « Bon à savoir » avec une heure part dans « Aujourd'hui », donc le soleil était jeté. Ajouté, `data-k="sun"`.
- Instantané : `snap["soleil"]` = {rechauffe, jusqu_au_coucher, pas}, pour lire dans l'Atelier pourquoi une ligne manque.

### 3.21.1 — 20 novembre 2026

Labo en 3.21.0 depuis 9 h 38 : à 9 h 43, aucune ligne « Soleil sur … ». La règle était « kWh si thermostat, sinon °C » ; la spec dit « ou ». Une pièce au-dessus de sa consigne (Chambre A, 18,6 °C pour 18 °C) n'épargne aucun kWh.
- `knowing.sun_on_windows` : la ligne s'affiche si `energy >= SUN_ENERGY` ou `kept >= SUN_KEPT`.
- `words.tip_text` : « kWh en moins » seulement si le thermostat est simulé et `energy >= SUN_ENERGY`, sinon « +N °C au coucher ».
- Cause possible aussi : ciel couvert ce matin-là. À revoir pendant une heure de soleil.

### 3.21.0 — 20 novembre 2026

Spec « Confort · Ce qui joue sur chaque pièce » (validée par Frank le 19 novembre), partie « Le soleil compté comme un gain ». Ligne d'information seulement : aucune valeur donnée aux calories dans le choix des gestes.
- `decide.sun_saved(twins, now, coming)` : la pièce laissée telle quelle jusqu'au coucher, avec et sans soleil (`_dark`) ; {"energy": kWh de chauffage épargnés (thermostat simulé), "kept": °C gardés à la fin, "heated", "closed"}. Volet relié fermé (`cover <= SHUTTER_SHUT`) : ce que donnerait `shutter_open` au lieu du soleil.
- `room/advice.py` : `sun_coming` jusqu'au coucher (`SUN_STEPS` = 14 h au plus), hors nuit, hors été, pièce sous son maximum ; sinon `None` et l'ancienne règle (`SUN_COUNTS`, 0,5 °C).
- `knowing.sun_on_windows` : avec `sun_saved`, la ligne s'affiche si `energy >= SUN_ENERGY` (0,25 kWh, la moitié de `SIGNIFICANT["energy"]`) avec thermostat, sinon `kept >= SUN_KEPT` (0,3 °C, à régler au labo). `shutters_manual` (volets « manuel » déclarés) : « si les volets sont ouverts ».
- `words` : `sun_spared[_if]`, `sun_kept[_if]`, `sun_open`, `sun_open_kept` en fr, en, de.
- Charge : jusqu'à 3 simulations de 168 pas par pièce et par pas de 5 min. À mesurer au labo avant la stable (`hestia-labo/confort/`).
- Tests : `tests/test_soleil_gain.py`.

### 3.20.0 — 20 novembre 2026

Maison en 3.19.4 (Confort 3.1.0b18), matinée du 20 novembre : conseils suivis puis « Rien à faire » 3 minutes après l'ouverture (Salon · Cuisine, urgence COV « Aérez 5 min » ; Chambres A et M, créneau « Aérez 20 min »). Cause : depuis 3.18.0, la couche du tableau (urgences, créneaux) est au-dessus de `decide`, qui ne reçoit plus `held` et dont le `previous` n'est jamais le geste d'urgence ; la famille « reponse » montrait donc le `nothing` de `decide`, qui suppose la fenêtre refermée d'elle-même après `airing_max` (`closing_in`).
- `Board.start_airing(…, minutes, reason)` garde ce que le foyer a suivi : « urgence » (sujet et minutes de `Board.asked`) ou « creneau » (sujet et minutes du plan). `Board.under_way` : « running » jusqu'à la fin, « resolved » sous le seuil de sortie (urgence : `thresholds`, sinon le repère de CO₂/particules/COV), « done » à la fin ; mesure rapide encore au-dessus à la fin : +`EXTEND` (5) min, jusqu'à `max(airing_max, minutes)`. Raison absente (fenêtre ouverte d'elle-même) : `None`, `decide` répond comme avant.
- `room/advice.py airing_shown` : en famille « reponse », le geste montré devient « close after N » (« en_cours »), `keep` sans durée, ou « close » (« reglee », « finie »). Fini ou réglé, il ne remplace que `nothing` ou un `close` immédiat : si `decide` veut garder ouvert pour autre chose, il parle. `words.airing_words` : « Aération en cours » / « COV 268 · refermez vers 8 h 45 » / « COV 69 : c'est réglé » / « Aérée 20 min : 67 % → 61 % ».
- `Board.paused` et `RESUME` (3 min) : fenêtres refermées puis rouvertes, même aération (même début, même raison), et la ligne du jour n'est pas doublée. `Board.resumable` : la réouverture compte tout de suite (pas d'attente `OPEN_LEAST`). Créneau refermé en moins de `DONE_LEAST` : le plan revient (`plan.done = False`).
- `young` ne vaut plus pendant une aération en cours : après un redémarrage, `opening` repart de zéro, ce qui terminait l'aération.
- `advisor_home._window_moved` : une ouverture relance le conseil à `OPEN_LEAST + 5` s (`WINDOW_AGED`), en plus de `WINDOW_SETTLE`.
- `decide.Twins.first` et `decide.one_side` : « open » ouvre un seul côté (le plus de fenêtres à moins de `CROSS_ANGLE`, la plus grande surface d'abord) ; le courant d'air reste `open_more`. `room/advice.py first_windows` : dans un air partagé, la partie qui porte le capteur du sujet (`spec()["parts"]`, `SOURCE_OF`), sujet pris de l'urgence, de l'aération en cours ou du plan. Le titre dit « côté Cuisine » (ou la direction pour une pièce seule sur deux côtés).
- Créneau : `words.phrase(…, fixed=True)` → `humidity_after` (« … une heure après l'aération ») et `{co2,particles,voc}_after` (« … N min après avoir refermé »), calculé une fois au plan (`line_now`). `fresh_line` supprimée ; le recalcul ne sert plus qu'à retirer un créneau devenu inutile.
- `words` : `back_open_{mesure}` quand une fenêtre est ouverte (« L'humidité repasse sous 60 % vers 8 h 55, fenêtre ouverte »), au lieu de « repasse seule ».
- Tests : `tests/test_matinee_20_novembre.py` (rejeu de la matinée et tous les cas : COV, humidité, CO₂, chaleur ; passages, rafales, refermée tôt, réglée tôt, pire à la fin, pluie, laissée ouverte, redémarrage, nuit, deux pièces à une minute).
- Limite connue : la mesure d'humidité de la Chambre A vue à 8 h 44 datait d'avant l'ouverture (capteur lent) ; rien à corriger côté moteur.

### 3.19.4 — 19 novembre 2026

Bilan du 19 novembre (labo en 3.19.2 depuis le 18 à 18 h 32, maison en 3.19.1).
- `board.urgent_decision(…, before)` : le (geste, minutes) demandé au pas précédent pour cette mesure (`Board.asked`) est gardé s'il est encore parmi ceux qui font au moins 80 % de l'effet du meilleur. Chambre P, 18 novembre : 30, 25, 20, 25 min en 35 min.
- `words.phrase(…, hold_subject=True)` : le sujet passé (`subject_before`) est gardé tant que le geste le baisse, sans le seuil `SUBJECT_KEPT`. `room/advice.py` le passe pour la phrase rafraîchie du créneau (`fresh_line`), avec le sujet du plan. Chambre AL, 18 novembre : humidité et moisissure en alternance, 6 fois en une heure.
- `words.phrase` : CO₂, particules ou COV sous leur seuil après la fin d'une aération minutée → l'heure, au quart d'heure (`{sujet}_at`), au lieu des minutes. Salon · Cuisine, 19 novembre à 9 h 26 : « Aérez 5 min » / « le COV devrait retomber en 30 min ».
- Pas corrigé : « Turbo conseillé » de la Chambre P en double au démarrage du labo (`ID …_boost already exists`, 17 et 18 novembre, quelques secondes après le démarrage, sans pile d'appels). Rien dans le code ne crée cette entité deux fois ; à reproduire au labo avec les journaux en debug.

### 3.19.3 — 19 novembre 2026

Retour du forum (3.1.0b16 depuis la 2.1.0b8) : 5 pièces sur « Conseil en attente » pendant une journée, aucun message dans le journal, « rien à régler » dans le panneau. Le lieu Hestia Weather n'a pas de station, donc aucune source `outdoor_temperature` : `_tick` s'arrêtait à `outdoor is None` à chaque pas.
- `AdvisorHome._read_outdoor` : sans aucune entité de température dehors, la prévision (`self.forecast`, Hestia Weather ou Open-Meteo), interpolée entre ses deux heures (`_forecast_now`), tient lieu de dehors ; `retained` = {now: forecast, why: no_sensor}. Un capteur choisi mais muet n'est pas remplacé (c'est l'affaire des contrôles).
- `advisor_home.result` : une pièce pas encore conseillée passé `EVERY` + 1 min après le démarrage dit ce qui manque (`waiting`) : `NO_OUTDOOR` ou `NO_AIR`, règle `waiting` gardée pour la carte, champ `manque`.
- L'apprentissage de nuit reste sans dehors mesuré : il demande toujours un capteur dehors (son historique). Sans lui, la pièce garde ses jumeaux de départ.

### 3.19.2 — 18 novembre 2026

Point de suivi du 18 nov. (maison et labo en 3.19.1).
- La sécurité (`reason` de `safety.forbidden`) ne fait la phrase du calme (« Gardez fermé : … ») que si elle retire un geste voulu (`board.held_back`) : le geste du créneau dont l'heure est venue (`held_plan`) ou l'aération d'une urgence mesurée sans autre geste possible (`urgent_held`). Sinon `calm_reason` est None : phrase du calme habituelle, prochain bon moment ou urgence en pause, et la sécurité va dans « À savoir » (`known_rain`, `known_rain_soon`, `known_gusts`, `known_vigilance`, `known_away`). Constat : 6 à 8 changements de phrase par pièce et par jour, 23 en Chambre P (pluie, absence, rien de mieux, normale).
- « Normal pour cette pièce » (`normal_humidity`) gardé jusqu'à `EDGE["humidity"]` (2 points) au-dessus de son seuil une fois dit (`Board.calm_normal`, gardé au redémarrage).
- Geste du créneau retenu par la sécurité (`held_plan`) : famille « calme » avec « Gardez fermé : … », plan gardé tel quel (pas de `refresh`, pas d'effacement à gain < GAIN/3, pas de nouvel événement `notified`). Constat au labo : Chambre A, AL, Buanderie, « Aérez 45 min » puis « Rien à faire » à l'arrivée de la pluie.
- Urgence mise de côté : pas de retour avant `ASIDE_LEAST` 60 min, même au-delà de `WORSE` (`Urgent.aside_since`, gardé au redémarrage). Constat : COV revenu à 12 h 11 le 17 nov.
- Au calme, l'astuce « ouvrir réchauffe / rafraîchit » mise en phrase est prise du conseil lui-même (`tip_text(good[0])`), plus de la première ligne de « À savoir », qui pouvait être la pluie ou la nuit.

### 3.19.1 — 17 novembre 2026

- Les moments des créneaux et des gestes probables tombent sur les demi-heures de l'horloge (`slots.moments`, `offset` = minutes depuis la dernière demi-heure) : « vers 12 h 20 » lu comme une heure au hasard à la maison le 17 nov. ; `LIKELY_FORM` 3 pour les recalculer.

### 3.19.0 — 17 novembre 2026

Premier matin de la 3.18.0 à la maison et choix de Frank pour le bandeau (« C · Maintenant, puis », maquette hestia-ecosysteme/maquettes/maquette-bandeau-journee.html).
- La journée de la pièce (`Board.today`, `likely`, `airing`) : aération faite avec sa mesure avant / après (`start_airing` / `end_airing`, `DONE_LEAST` 3 min), geste de créneau manqué (`close_missed`, « pas fait »), gestes probables des créneaux suivants (`slots.following`, `slots.probable`, calculés une fois par créneau ou dès qu'ils manquent, `likely_for`). Résultat `journee` : [{heure, genre fait | rate | probable, titre, detail}].
- Le geste du créneau reste jusqu'à la fin du créneau (`PLAN_GRACE` retiré) ; son heure venue, sa promesse est recalculée sur la pièce telle qu'elle est (`refresh`), et il s'efface s'il n'aide plus (gain < GAIN/3). Constat : « Aérez 10 min » de 7 h 04 effacé à 7 h 49.
- Pièce humide par nature (carte d'identité, chronique humidité) : pas de geste de créneau ni de geste probable pour l'humidité ou la moisissure tant qu'elle reste à moins de `HUMID_LEAVE` de sa normale (`near_normal`). Constat : Chambre P « Aérez 45 min : moisissure » à 79 %.
- Phrases sans mots du moteur : « rien de mieux à faire pour l'instant » ; urgence non suivie « COV encore élevé (387) : aérer 5 min aiderait, quand vous pourrez » (`aside_urgent`, le vrai geste gardé dans `Board.asked`) ; au calme, « Prochain bon moment : cet après-midi vers 15 h, aérer 30 min » (`next_moment`) ou « Humidité 77 % : normal pour cette pièce » (`normal_humidity`).
- Carte : « Aujourd'hui » sous le conseil (`advisor3.ts` `day3`), avec le chauffage et la pluie de « À venir » (`full.ts` `dayEvents`) ; la section « À venir » n'est plus répétée sous le bandeau avec le moteur 3.

### 3.18.0 — 16 novembre 2026

Refonte de l'affichage (niak-comfort/docs/ETAT-DES-LIEUX-MOTEUR.md), demande de Frank du 16 nov. (« Tous les jours on a le même type d'erreur yoyo ») : 10 jours de maison, 43 yoyos (titre qui part et revient en 5 à 60 min sans fenêtre), 39 aérations sur 47 retirées sans geste, le plus souvent à 30 min pile (`HOLD_MINUTES`).
- `advisor/slots.py` : quatre créneaux (matin du lever à `noon` 12 h, après-midi jusqu'à `evening` 18 h, soir jusqu'au coucher, nuit). Un geste par pièce et par créneau, décidé une fois au début du créneau par `decide(given=plan_pool(...))` : aérations `PLAN_AIRINGS` 10 à 60 min (`plan_max`, réglage `aeration_creneau_max_min`), moments toutes les `PLAN_EVERY` 30 min jusqu'à la fin du créneau, prévision jusqu'à `PLAN_AFTER` 120 min après. Signification jugée au bout fixe de cette prévision.
- `advisor/board.py` : la mémoire de la carte. Familles : sécurité (`SAFE_RULES`), réponse à un geste (fenêtre ouverte depuis `OPEN_LEAST` 60 s ; urgente si fermer et la pièce sous son minimum), urgence mesurée (`URGENT` CO₂ 1400/1100, particules 25/15, COV 250/150 ; humidité normale de la pièce + `HUMID_ENTER` 8 / + `HUMID_LEAVE` 3, jamais sous `HUMID_FLOOR` 70, dehors plus sec de `DRIER` 2 g/m³), créneau, calme. Entrée d'une urgence après `ENTER_STEPS` 2 pas, `PATIENCE` 45 min puis de côté `ASIDE` 120 min sauf `WORSE`. Pas d'urgence la nuit. Geste d'urgence : `urgent_decision` (le moins cher qui baisse le sujet, le plus court à 80 %).
- `advisor/identity.py` : carte d'identité refaite chaque nuit dans `learn_room` (`entry["identite"]`) : normale par créneau (14 j, p10/médiane/p90 air, humidité, CO₂), retard sur le dehors (corrélation 0-24 h), chaleur du jumeau en chiffres (perte en 1 h à −10 °C, inertie, chauffage, aération 20 min), eau aux bornes, aérations mesurées contre promises par créneau, habitudes d'ouverture (28 j, ≥ 3 min), chronique (humidité médiane ≥ 70 %, CO₂ p90 ≥ 1400) → `words.dwelling_lines` (« conseil du logement »).
- `words.phrase(calm_subject=)` : sous « Rien à faire », le sujet dit reste tant qu'il est vrai (bande `EDGE`) ; règle `urgent` dite sur sa mesure.
- `room/advice.py` : `decide` sans `held`, `tried`, `tried_held` (seul le compte à rebours en cours) ; retirés de l'affichage : `LINE_HOLD`, `EVENING_TOLERANCE`, `GRACE_MINUTES` (→ `OPEN_LEAST`), mise de côté `IGNORED` ; « À essayer » seulement pour le geste d'un créneau. Événement `hestia_comfort_conseil` à chaque nouveau conseil de créneau, urgence ou sécurité. Résultat : `famille`, `creneau`, `identite`, `conseil_logement`.
- Couleurs (carte, `banner_level`) par famille : sécurité rouge « Attention », urgence orange « À faire », créneau vert « Bon moment », réponse bleu « En cours » (orange « À faire » pour refermer maintenant), calme bleu. Urgence dite avec sa mesure (`words` `urgent_*`). Mode sombre : `--nw-chip-tint` / `--nw-ink` (charte) et `--nc-wash` / `--nc-glow` (carte) relevés, palette inchangée.

### 3.17.1 — 15 novembre 2026

Bilan du dimanche 15 nov. (3.17.0 depuis le 13 nov. 15 h 08), accord de Frank (« Oui, corrige »).
- Pluie : `safety.rain_for(held, measured, last, opened_since)` — la pluie tenue (`RAIN_KEPT`) ne vaut que pour une pièce fermée ou dont la fenêtre était déjà ouverte pendant la pluie ; `AdvisorHome.rain_now` garde la mesure avant tenue. Constat : 15 h 04 (pluie finie 14 h 52) et 16 h 21 en A, M, SdB (pluie finie 16 h 03), grande aération de la famille.
- Poêle : la règle `overheat` exige `now.air > comfort.minimum` et se tait à `STOVE_BOOST_SOON` 90 min d'un créneau plus chaud du planning. Rejeux : Salon 14 nov. 19 h 55 « Coupez le poêle : 19,5 °C pour 14 °C visés » → « Rien à faire » ; 13 h 50 « 24,1 °C pour 21,5 » gardé. Le boost de 20 h 29 venait de l'automatisation du foyer, pas du planning du thermostat.
- Gel : en saison de chauffe (`cold_season`), la raison `frost` est retirée (les ouvertures longues le sont déjà) : plus de bascule « Gardez fermé : le gel est annoncé » toutes les 30 min (nuit du 13 au 14 nov., prévision à 1 °C, 3,7 °C mesurés).
- Soir : en saison de chauffe, à `tonight_before` h du coucher, `habits.tolerance` × `EVENING_TOLERANCE` 2 (seuils de signification doublés). Constat : « Aérez 25-30 min » A et M pour 4 points, 3 fois, jamais suivi.
- Reste : effet de la VMC rapide de la Chambre P trop optimiste (« sous 60 % vers 23 h 15 », 68 % mesuré) — à étudier après la stable.
- Tests : tests/test_bilan_15_novembre.py (4). 971 OK.

### 3.17.0 — 13 novembre 2026

Bilan du 13 nov. (jour 1 du gel en 3.16.0) et remarque de Frank sur la Chambre A (« prévu 57 %, c'est quand même assez flou et optimiste » : 72 → 57 % fenêtre ouverte, puis 65 %), accord « corrige tous les points ». Le gel repart de zéro.
- Saison de chauffe (`room/advice.py` `cold_season` : pièce chauffée — thermostat, thermostat éteint, poêle ou chaleur de maison — et dehors sous le minimum de la plage) : `open_long` et `keep` interdits, jusque dans la décision de « en pause » (`safe_taken`) ; remplace la règle du soir de 3.16.0. Fenêtre ouverte : `Now.closing_in` = `habits.airing_max` − minutes d'ouverture ; `decide._open` ferme la fenêtre du scénario « rien » à ce moment. Rejeux Chambre A : 7 h 04 « Ouvrez » → « Aérez 30 min » ; 9 h 10 « Laissez ouvert 51 % à 12 h » → « Rien à faire — Humidité 65 % à 12 h » (mesuré 65-66 %).
- Eau des murs : `RoomAdvisor.reserve` suivi à chaque pas (`_reserve_step`, `water_step` sur l'humidité mesurée), passé dans `Now.reserve` (toujours None avant : la réserve partait de l'air). Rejeu Chambre M 11 h 09 : 59 % → 65 % prévus à 13 h (mesuré 64-65 %). Attendu aussi sur la nuit de la Chambre P (pic de douche 92 % à 22 h 34, 91 % prévus à 7 h, 81 % mesurés).
- Poêle : `Twins.house_idle_for` (`RoomAdvisor._idle_for` : `Habits.stove_idle_hold` 45 min, réglage `poele_ralenti_min`, moins le temps déjà passé à 0 %) ; `simulate` compte les minutes à 0 % et coupe la flamme minimale au-delà. Constat : 0 % à 11 h 14, éteint à 11 h 56 ; 66 min le 11 nov.
- Passage : la grâce de `GRACE_MINUTES` vaut aussi pour `keep` (sauf après un « Aérez »/« Ouvrez »).
- Tenue : `LATER_SLACK` 60 min ; `words.phrase(subject_before=)` garde le sujet précédent si le geste le baisse d'au moins `SUBJECT_KEPT` 0,8 fois le sujet principal.
- Outil : `snapshot.restore` reprend `house_idle` et `house_idle_for`.
- Bornes physiques du jumeau d'eau (accord de Frank « Oui, ajoute-les ») : `physics/water.bounded` / `within` — `EXCHANGE` 0,05-5 h⁻¹, `RESERVE` 2-50 volumes, sources 0-`SOURCES_MAX` 150 g/h, amplitude du rythme ≤ sources (jamais négatives). Appliquées dans la recherche (`airfit._stepper`), à l'enregistrement (`airfit.values`) et à l'usage (`room/advice.py`, jumeaux déjà appris corrigés sans attendre la nuit). Constat maison : AL −150 g/h, échange 54,6, réserve 0,02 ; Buanderie −7,6 ; P 147 ± 185 ; SdB réserve 44 (gardée). Rejeu Buanderie du labo : « Aérez 5 min : 59 % au lieu de 71 % » → 64 % puis 68 %.
- Tests : tests/test_bilan_13_novembre.py (9). 967 OK.

### 3.16.0 — 12 novembre 2026

Bilan du 12 nov. (19 h de prod en 3.15.0), accord de Frank (« ok pour les corrections » + le poêle au ralenti « chauffe quand même ou maintient »). Mineur : la chaleur du poêle change pour toutes les pièces, jour et nuit.
- Poêle au ralenti : `heaters.Heater.idle` (granulés 0,3) ; `room/advice.py` `house_given_now` (au moins `idle` en `heating`) pour `AdvisorHome.house_heat` et `house_heat_steps` ; `Twins.house_idle` ; `simulate` : brûlant (`now.house_running`), le poêle donne au moins `idle` tant que la consigne de son planning (`scheduled`) ne baisse pas, `heat_stop` l'éteint ; le delta part de `house_start`. Nuit : `lit_power(..., idle)`, `learn_room(..., house_idle)` (dernier argument, `advisor_home` le passe). `house_now` reste ce qui est demandé (`STOVE_LOW`, « Le poêle tourne au minimum »). Constat : 13 h 07 à 0 % « heating », Chambre M 20,0 → 21,7 °C de 12 h à 13 h 30, simulée sans poêle.
- Pluie : `safety.rain_held`, `RAIN_KEPT` 30 min après la dernière pluie mesurée (`AdvisorHome.rain_last`). Constat : bruine 11 h 11 → 14 h 03, 6 bascules dans 7 pièces.
- Soir : `open_long` interdit dans une pièce au thermostat en chauffe quand `bed_in` ≤ `habits.tonight_before` h. Rejeu Chambre AL 11 nov. 20 h 35 : « Ouvrez » → « Rien à faire » (une aération courte ne change rien de net).
- Tenue : `LATER_SLACK` aussi de maintenant à plus tard (`after` None = 0). Rejeu Salon 11 nov. 21 h 00 : « Aérez 10 min vers 21 h 30 » → « Aérez 25 min » gardé. `line_held` clé sur le titre seul (best → kept cassait la tenue).
- Tests : tests/test_bilan_12_novembre.py (8). 959 OK.

### 3.15.1 — 12 novembre 2026

Demande de Frank (12 nov.) : le template chauffage (`chauffage/maison/3-bilan-template.yaml`, `plus_froide`, `S.ecart_zone`) disait « Antoine est 1,8 °C sous la moyenne de la maison », la carte de la Chambre A rien (19,3 °C « Agréable » dans sa plage).
- `advisor/knowing.py` `below_house` (fournisseur, information, jamais un geste : aucune porte intérieure connue du moteur) : `RoomView.house` = (moyenne de l'air des autres pièces au dernier pas, part du poêle apprise `twins.heat.share`), seulement quand un chauffage de maison est en `heating` ; dit si moyenne − air ≥ `Habits.house_gap` (réglage `ecart_maison`, 1,5 °C par défaut), pas la nuit. `below_house_far` si la part < `SMALL_SHARE` 0,15 (« le poêle chauffe peu cette pièce »), sinon les questions du template.
- `room/advice.py` `_house(home, name, twins)` : une pièce par nom (air partagé compté une fois), au moins deux autres pièces.
- Tests : tests/test_maison_moyenne.py (4). 951 OK.

### 3.15.0 — 11 novembre 2026

Bilan du 11 nov. (24 h de prod en 3.14.1), accord de Frank (« Les points 1 à 4 » puis « et le reste »). Mineur : le score de l'apprentissage change pour toutes les pièces.
- Humidité dehors : `advisor_home.py` `coming()` ne prend plus `rh = fc[1]` brut avec la température recalée ; l'eau (g/m³) de la prévision, calculée sur sa propre température, est recalée sur la station (`water_offset`, même fondu que la température, `OFFSET_STEPS`), bornée à la saturation. Constat : 15 h 47, station 19,6 °C / 78 % (13,2 g/m³), moteur 15,4 g/m³ → « Refermez » Salon (77 % contre 72 %) ; rejeu de l'instantané avec la station : « Rien à faire ».
- Poêle dans les autres pièces : `Path.stove` (part donnée par pas, pièce du poêle) → `AdvisorHome.stove_paths` ; `house_heat_steps(now, steps)` les suit (≤ `STOVE_PATH_KEPT` 15 min, décalé du temps écoulé), sinon la puissance du moment. Avant, `Inputs.house_heat` restait à `power_percent` du moment tout l'horizon : allumage à 12 h 38 (100 %), Chambre M (part 0,12) 24,8 °C prévus à 15 h, 21,8 mesurés.
- Geste mis de côté (`left_aside`, « Pas maintenant ») : `put_aside`/`aside_until`/`safe_taken` ; sous « Rien à faire », une décision sans eux ; si elle choisit un geste mis de côté, `words.aside_line` (« « Ouvrez » en pause jusqu'à 22 h 35 : … »), `snap["en_pause"]`.
- « À savoir » : `RoomView.airing_at` (eau dehors au départ de l'aération du bandeau, son heure) ; `outside_water` dit `outside_drier_later` si l'air sera plus sec à ce moment, sinon rien au lieu de `outside_same`/`outside_wetter`.
- Apprentissage : `airfit._run` ajoute `night` (prévision à 8 h, `NIGHT` 96 pas, toutes les `NIGHT_EVERY` 6 h, sans correction) ; `score` + `NIGHT_WEIGHT` 0,5 × sa moyenne. Rejeu de la nuit Chambre P (sources 186 g/h à minuit, fuites ×3,72) : 86 % prévus à 7 h, 82 % mesurés.
- Tenue : `decide.LATER_SLACK` 30 min (« Aérez … vers … » gardé si même geste, moment proche, gain ≥ GAIN/2) ; « À essayer » garde son texte pour le même (geste, durée) ; `LINE_HOLD` 30 min sur le sujet de la phrase sous le même (titre, règle), sauf pause et règles de fait.
- Suivi : `feedback.Asked.minutes/opened_at` ; une aération est suivie après `AIRED_SHARE` 0,5 de sa durée (`AIRED_LEAST` 5 min), sinon notée non suivie avec `trop_court`.
- Tests : tests/test_bilan_11_novembre.py (11) ; test_advisor_feedback et test_api_gestures adaptés. 947 OK (HA 2026.11.0).

### 3.14.1 — 10 novembre 2026

Bilan du 10 nov. (19 h de prod en 3.14.0), accord de Frank (« ok pour les 4 » + la VMC arrêtée à la main).
- Poêle en attente : `room/advice.py` `stove_waiting(hass, e)` (`power_percent` > 0 et `hvac_action` ≠ `heating`, thermostat en `heat`) et `house_power_now`. En attente, `house_thermostat` vaut None (le poêle n'est pas simulé) et `house_now` 0 ; `advisor_home.py` `house_heat()` passe par `house_power_now`. Au repos (hors-gel, 0 %), le poêle reste simulé avec son planning. Constat : le 10 nov. à 6 h-6 h 15 et 17 h-17 h 15, `boost` 21,5 et 100 % demandés, `idle` (confirmation non donnée, prise à 0 W) ; prévisions à 20 h : Salon 21,7 °C (mesuré 19,1), Chambre M 23,1 (19,9), Salle de bain 23,0 (18,7). Le 3 nov., une fois allumé, `heating` arrive en une minute.
- Nuit : `advisor/bench/history.py` `lit_power` remplace `attribute(..., "power_percent")` pour les chauffages de la maison dans `nightly.samples` (0 en attente ; sans `hvac_action` dans l'historique, la puissance reste comptée).
- Parts du poêle : `advisor_home.py` `share_caps` (au-dessus de 100 %, chaque pièce garde sa part du total ; en dessous, chacune peut monter de ce qui reste), passées à `learn_room(..., share_max=)`. La part est ramenée sous le plafond avant le jugement (rapport `part_maison`), puis `fit(share_max=)` → `params_of`. Avant : Salon 0,55, SdB 0,27, AL 0,15, M 0,15, A 0,09, P 0,07 (total 1,28).
- Journal : `phrase_subject` (chiffres → #) ; une ligne `motif: "phrase"` quand seul le sujet de la phrase change, sans instantané ; `journaled` passe à 4 éléments.
- VMC (`engine/ventilation.py`, hors moteur mais livrée avec) : `NIGHT_SHOWER` 20 min de turbo la nuit ; arrêt à la main (`advise(..., running)`, état réel lu par `coordinator._vmc_running`) → `MANUAL_REST` 2 h sans rien conseiller, levé par une nouvelle douche, la petite vitesse d'une VMC « en continu » gardée ; repos de l'extracteur doublé à chaque heure inutile (`rests`, plafond `REST_MAX` 8 h), levé si l'air dehors est plus sec d'au moins `CLEARER` 1 g/m³. Constat : le 9 nov., douche détectée à 23 h 22 (79 → 87 %), L1+L2 jusqu'à l'arrêt à la main à 23 h 52, puis L1 relancée de 0 h 10 à 0 h 13 par l'automatisation à la fin du turbo.
- Tests : `tests/test_bilan_10_novembre.py`, `NightShowerTests`, `StoppedByHandTests`, `LongerRestTests`.

### 3.14.0 — 9 novembre 2026

Points 1 et 2 du bilan du 9 nov., accord de Frank (« Oui, les deux »).
- Pastille : `advisor/words.py` `measured_out(now, marks, before)`. Hors plage si une mesure (air, humidité, CO₂, particules, COV) dépasse sa limite de plus de `EDGE`. Dans la plage si toutes sont à `EDGE` à l'intérieur. Entre les deux, on garde `before`. `room/advice.py` `_pill` donne `PILL_MINUTES` (30) au moins entre deux changements et met l'attribut `hors_plage` dans le résultat. `banner_level` et la carte (`level3`) le lisent ; la regex `BEYOND` ne sert plus qu'aux anciens moteurs. Étude du 9 nov. : les 91 « Tout va bien » d'une journée étaient tous faux (humidité entre 62 et 82 %). Les 83 passages venaient de « Gardez fermé : … » qui remplaçait la phrase « au-delà » : 71 fois la pluie annoncée, 12 fois l'absence. Simulation sur 9 jours de mesures réelles : 40 bascules au total, contre 159 en une seule journée.
- Pluie : `advisor/safety.py` `forbidden(gauge=, intensity=, chance=)`. Avec pluviomètre (`gauge`, par défaut `rain_rate` connu ; pas pour un pluviomètre abrité), la pluie annoncée ne retire jamais `open`. Si elle est probable (`intensity ≥ LIKELY_INTENSITY` = 2, ou `chance ≥ LIKELY_CHANCE` = 60), elle retire `rain_likely` (raison `rain_maybe`), et `decide` écarte alors les ouvertures sans rien faire fermer. Sans pluviomètre : `rain_soon` comme avant, sauf si `chance < SURE_CHANCE` (50). `RAIN_SOON_WAIT` passe de 45 à 10 min. `advisor_home.py` `rain_hint` vient de `outlook["rain"]` (Hestia Weather 3.6.1 : `intensity`, `chance`). `room/advice.py` : ligne « La pluie pourrait arriver vers … » en tête d'« À savoir » quand rien n'est fermé pour elle. Textes `safety_rain_soon` et `safety_rain_maybe` au conditionnel. Carte : `LIMITS.rain_maybe`.
- Tests : `MeasuredPill`, `banner_level` avec `hors_plage`, `RainGaugeFirst` ; attente de 10 min dans `RainThatDoesNotCome`.

### 3.13.0 — 9 novembre 2026

Bilan des 24 h en prod du 8 nov. 18 h au 9 nov. 18 h 40 (moteur 3.12.1). Frank a validé les points 3, 4 et 5. Les points 1 (pastille) et 2 (pluie annoncée) sont à l'étude et ne sont pas dans cette version.
- `advisor/decide.py` : `decide` enveloppe `_decide`. Règle `stale` : CO₂ mesuré ≥ `STALE_CO2` (1 400 ppm), pièce fermée, ni nuit ni coucher (`_past_bedtime`), « Aérez `STALE_AIRING` (10) min » permis (présent dans les scénarios, donc ni pluie, ni absence, ni pollens) et rien d'autre au bandeau. Dans ce cas, le geste va au bandeau quelle que soit la preuve, `measured={"co2"}`. Une fois affiché, il tient jusqu'à `STALE_KEPT` (1 200 ppm). S'il est tenu (`kept`), il redevient `stale`. Cas du Salon · Cuisine le 8 nov. : de 15 h 40 à 17 h 51, entre 1 380 et 1 519 ppm, le CO₂ n'avait qu'« À essayer » (effet `supposed`). Rejeu de 17 h 35 sans la pluie annoncée : `stale`, « Aérez 10 min ».
- `advisor/decide.py` : `tried_held` (minutes depuis le premier affichage du même « À essayer », `room/advice.py` `tried_since`). Un essai du même genre tient `HOLD_MINUTES` tant qu'il gagne GAIN/2, même hors `MARGIN`. Avec `tried_held=10`, le rejeu de 15 h 50 garde « Aérez 15 min » au lieu de « 20 min ».
- `advisor/words.py` : `stale` (fait) ; `co2_during(_likely/_maybe)` quand le CO₂ repasse sous sa marque avant la fin de l'aération ; minutes de retour arrondies au quart d'heure au-delà de 15.
- `advisor/feedback.py` : `ignored`, `left_aside`, `measured`, `IGNORED_MINUTES` (120), `IGNORED_SHOWN` (10), `IGNORABLE` (open, open_more, boost, purify), `WORSE`. `room/advice.py` : `self.banner` (genre, sujet, mesure), `self.left`, ajoutés à `taken` par `declined`. Ils sont sauvegardés dans l'état. Ne compte que pour un geste du bandeau resté au moins 10 min et parti sans remplaçant. Un retrait par une règle de sécurité ne compte pas. Cas de la Chambre P le 8 nov. : « Ouvrez » à 18 h, 19 h et 20 h, tenu 40 min chaque fois.
- `room/advice.py` : journal sur (titre, essai, pastille) au lieu de (titre, essai), avec `pastille`, `regle`, `interdit`. `journaled` est sauvegardé dans l'état, donc pas de doublon au rechargement (Buanderie, 17 h 01). Les instantanés suivent le même critère.
- `advisor/snapshot.py` : `tried_held` capturé et relu.
- Carte : règle `stale` dans « Pourquoi ? », sans ligne « Preuve ».
- Tests : `test_co2_measured_high_asks_an_airing_whatever_the_proof`, `StaleAir`, `Left`. Le maintien de `Steady` est testé à 1 350 ppm.

### 3.12.1 — 8 novembre 2026

Bilan de la nuit et de la matinée du 8 novembre en prod (3.12.0) ; accord de Frank (« corrige les points négatifs »). Aucun geste ne change : seuls la ligne de « Rien à faire » et la pastille.
- `advisor/words.py` : `_back_alone` — une mesure au-dessus de sa marque au premier pas (de plus que `EDGE`) qui repasse dessous avant la fin de l'horizon est dite (`back_<sujet>`, « vers 11 h 05 » ou « d'ici 25 min »), sous la forme `out_nothing` (« … : aucun geste ne ferait vraiment mieux ») : pastille « Au mieux », la carte la lit de la même façon. Salon · Cuisine 10 h 40 : 1 118 ppm, prévu sous 1 000 ppm en 25 min, mesuré 898 ppm à 11 h 08. Le « Rien à faire » lui-même était juste : la pièce à 19,3 °C pour 21,5 °C, aérer 5 min coûtait 0,3 de chauffage pour 0,03 de CO₂.
- `advisor/words.py` `phrase(keep_beyond=)` et `room/advice.py` `CALM_MINUTES` (60) : « Au mieux » → « Tout va bien » seulement après une heure de prévision dans la plage (`calm_since`, remis à zéro par un geste ou un retour au-delà) ; « Au mieux » gardé dit `nothing_out(_shut)`. Prod 8 nov. : bascules simultanées dans toutes les pièces à 6 h 05, 6 h 50, 6 h 55, 7 h, 10 h, 10 h 35 (cause commune non retrouvée : la prod n'écrivait pas d'instantanés). L'instantané garde `keep_beyond`, que `replay` relit.
- Rejeu des 10 instantanés du Salon du 8 nov. (labo) : 6 lignes changent, aucun geste.

### 3.12.0 — 7 novembre 2026

Moins de yoyo, après le bilan d'une journée en prod (7 novembre, moteur 3.10) et au labo (3.11.2) ; accord de Frank sur les quatre points et sur l'alarme (« on parle de confort, pas de sécurité »).
- `room/advice.py` : **« À essayer » n'était jamais retenu** — `self.tried` effacé au même pas que noté (`elif gesture != nothing or not taken`) ; effacé maintenant seulement sans `passive`. C'est ce qui le faisait clignoter (Chambre M, 20 h 20-20 h 45).
- `advisor/opening.py` : `seen_shares(..., read=)` et `failed(..., read=)` lisent chaque mesure à l'heure où le capteur l'a envoyée (`last_reported`) et seulement envoyée `OBSERVE_MINUTES` après l'ouverture ; les minutes dites sont celles de la mesure. `room/advice.py` `_sent()`. Chambre A, 9 h 39 : « ne fait pas l'effet prévu, 68 → 67 % » sur une valeur envoyée à l'ouverture (capteur muet de 9 h 24 à 9 h 56, puis 63 %).
- `advisor/decide.py` : le geste du bandeau tenu (`hold`, HOLD_MINUTES) l'emporte sur un nouveau meilleur seulement « À essayer » (règle `kept`) ; « À essayer » (`tried`) tenu tant qu'il gagne GAIN/2 quand plus rien ne vaut GAIN (même pause `aired` que `worth`).
- `advisor/decide.py` : `_past_bedtime` → `late(g, held=False)` ; un geste pas encore affiché finit `BED_MARGIN` (15 min) avant le coucher, « Ouvrez » sans fin interdit dans les 2 × `airing_max` dernières minutes ; un geste déjà affiché (`previous`, `tried`) garde la règle de 3.11.2.
- `room/advice.py` : `GRACE_MINUTES` (3) — un « Refermez » de confort (`best`/`kept`, sans `after`) sur une ouverture de moins de 3 min, sans « Refermez » déjà affiché, est redécidé pièce fermée (`decided_on`) ; l'instantané garde ces entrées ; `opened_seen` attend la fin de la grâce. Buanderie : 4 « Refermez » de 20 s à 2 min.
- `advisor/words.py` : `EDGE` (0,3 °C, 2 points, 50 ppm, 2 µg, 10) et `_outside` — près d'une limite, la phrase garde ce que disait le dernier « Rien à faire » (`beyond_before`, attribut `au_dela` du résultat, clé `beyond_before` des instantanés, None pour les anciens).
- `advisor/safety.py` : l'alarme en absence retire `absent` (aucune ouverture proposée) au lieu de `open` : plus de « Refermez » de sécurité. Raison `away` gardée pour « Gardez fermé ».
- Tests : `EveningOf7November`, `TriedKeepsItsMargin` (test_advisor_decide), `EdgeOfTheRange` (test_advisor_words), lecture à l'heure d'envoi (test_advisor_opening), alarme (test_advisor_safety), `AiringEndsByBedtime` mis à la marge. Fixtures `chambre-a-7-novembre-19h58.json`, `-20h28.json`. 884 tests OK.
- Rejeu des 1 873 instantanés du labo (3-7 nov.) : 5 conseils changés, aucune erreur — Chambre A le 7 à 19 h 58 (geste tenu), Chambre P le 4 à 19 h 54 (« Aérez 10 min » tenu), Chambre AL le 6 à 12 h 57 et 13 h 42 (« À essayer » gardé), Chambre M le 7 à 21 h 02 (« Ouvrez » à moins d'une heure du coucher). Le gain principal est dans l'enchaînement des pas, que les instantanés isolés ne montrent pas.

### 3.11.2 — 7 novembre 2026

L'aération finit au coucher de la pièce (Frank, 7 novembre, Chambre A couchée à 21 h, « Aérez 30 min » à 20 h 27).
- `advisor/decide.py` : `Now.bed_in`, minutes jusqu'au coucher (`Sleep.bedtime`), None la nuit ; gardé dans les instantanés, None pour les anciens. `_past_bedtime(now, habits)` : un « open »/« open_more » qui finit après le coucher (`after + minutes`), un « close » après lui, « Ouvrez » sans fin dans les `airing_max` dernières minutes ; demi-pas de marge ; rien la nuit ni avec `open_at_night`.
- `decide` : `previous` et `tried` qui débordent ne sont plus tenus ; juste avant le choix du geste (après le tri des aérations « plus tard »), les gestes qui débordent sortent de `worth`. Si le geste qu'on aurait conseillé débordait (`cut`), une ouverture plus courte reste seulement si son effet est PROVEN — ni bandeau, ni « À essayer » sinon. Aucun scénario de plus simulé.
- `room/advice.py` : `bed_in` donné à `Now` ; heure du chauffage prévu arrondie à la minute (`planned`).
- Tests : `tests/test_advisor_household.py` `AiringEndsByBedtime` (instantané réel Chambre AL du 4 novembre).
- Rejeu des 1 830 instantanés du labo (3-7 nov.) : 7 conseils changés — Chambre A le 7 à 20 h 33 (« Ouvrez » sans fin, coucher dans 26 min → rien), Chambre M le 5 de 21 h 33 à 21 h 48 (« Refermez dans 45-60 min » → 10-15 min, coucher à 22 h). Temps de décision identique (43,3 s → 43,2 s).

### 3.11.1 — 7 novembre 2026

Les gestes conseillés gardent leurs kWh, pour Hestia Énergie (`hestia_comfort_api.gestures`, INTERFACE.md d'Énergie § 2, CAHIER-MOTEUR § 17). Rien de recalculé, aucun conseil changé.
- `advisor/decide.py` : `gesture_energy(paths, gesture)` → `(kWh, heated)` = `paths[geste].spent − paths[rien].spent`, l'écart que la trace montre déjà ; None si l'un des deux n'est pas simulé (les « Fermez » de sécurité).
- `advisor/feedback.py` : `Asked.kwh`, `Asked.heated`, pris au premier affichage (`follow(..., energy)`) ; `_record` ajoute `kwh` et `chauffage` (aussi dans `retours.jsonl` quand l'analyse est allumée).
- `room/advice.py` : `RoomAdvisor.gestures`, les gestes finis (suivis ou remplacés) avec `fin`, gardés `GESTURES_KEPT` (62 jours) dans le Store de la pièce (clé `gestures`) ; `gestures_between(start, end)` y ajoute le geste encore affiché (`fin` None). Ne dépend pas de l'interrupteur `analysis`.
- `api.py` : `gestures(entry_id, start, end)`, `version` reste 1. Tests : `tests/test_api_gestures.py` (instantanés réels du labo).
- Rejeu des 1 682 instantanés du labo (3-7 nov.) : 379 gestes affichés sur 381 retrouvent leurs kWh, 374 égaux à la trace gardée ; chaîne complète pièce par pièce : 99 gestes, 97 avec kWh, gestes et « suivi » conformes à `retours.jsonl` (les écarts viennent des instantanés, gardés seulement aux changements de conseil).

### 3.11.0 — 6 novembre 2026

Le réglage « Allergie aux pollens » (`home.pollen_allergy`, Confort 2.1.0b2) n'était plus lu par le moteur 3. Règle revue et validée par Frank le 6 nov. (les quatre choix recommandés, puis la durée nécessaire pour l'humidité et le CO₂ après le rejeu des 3-6 nov.). Nouvelle source : les pollens du jour de Hestia Weather (`api.pollen`, via `configuration.pollen()`, donnés seulement si quelqu'un est allergique).
- `advisor/pollen.py` : `Pollen` (niveau, espèce principale, bons moments en minutes depuis maintenant, `after_rain`, `open_for`) et `today()` : None sauf `high` (niveau ≥ 3). Bons moments : les `MORNING` (2) heures après le réveil (`Sleep.end_on`, aujourd'hui et demain) et les `RINSED` (60) minutes après la pluie mesurée (`RoomAdvisor.rained_at`, posé quand `rain_rate > safety.RAIN`).
- `decide(pollen=)`, après les coûts : (1) `open`/`open_more` dont le sujet principal n'est pas dans `FREE` (humidité, moisissure, CO₂) retiré des scénarios s'il n'est pas à un bon moment (`after`) ou s'il dure plus de `AIRING` (10) min ou sans fin (`_too_long`) : ni conseillé, ni gardé, ni « À essayer ». Les sujets `FREE` gardent la durée qu'il leur faut (choix de Frank après le rejeu : bornées à 10 min, les aérations de la Chambre A pour son humidité ne changeaient plus rien et disparaissaient — environ 150 cas sur 1 645). (2) Fenêtre ouverte : si la laisser encore ouverte (pour de bon, `keep`, ou `close` plus tard) n'aide pas un sujet `FREE` (`_needed`, `significant` contre refermer maintenant), « Refermez » dès `open_for ≥ 10 min` (règle `pollen`, phrase `pollen_close`) ; avant, ni `keep` ni `close` plus tard que ce qui reste des 10 min.
- `tonight(pollen=)` : jamais « Cette nuit, pensez à ouvrir ».
- « Bon à savoir » : `knowing.pollen_today` → « Pollens élevés aujourd'hui (graminées) : aérez seulement si c'est utile, de préférence tôt le matin », ou après la pluie « La pluie a lavé l'air des pollens : bon moment pour aérer » (fr, en, de).
- Instantanés : `pollen` capturé et rejoué. Tests `tests/test_advisor_pollen.py`. Sans allergie ou sans pollens élevés, rien ne change.

### 3.10.0 — 6 novembre 2026

Chambre P, 6 nov. : 74 % sans conseil d'aérer ; ouverte quand même par Frank à 16 h 20, l'humidité baisse (74 → 71 % en 28 min, 19,5 → 18,7 °C), alors que le jumeau prévoyait 16,7 °C et 83 % en 30 min. Coefficient de fenêtre appris 6,73 (Chambre A 0,42 pour une fenêtre comparable). Puis demande de Frank : dire quand un conseil suivi ne marche pas, et plus de nuances.
- `physics/thermal.WINDOW_RANGE` (0,1 – 1,5, comme `opening.LOWEST/HIGHEST`) et `bounded()` : appliqué au chargement des jumeaux (`room/advice.py`), dans `fit.params_of` et `fit_windows`. Chambre P : 6,73 → 1,5 ; la prévision de chaleur fenêtre ouverte devient juste (18,6 °C prévus, 18,7 °C mesurés à 30 min). L'eau reste sous-estimée (74 % prévus, 71 % mesurés) : à corriger par la note de l'aération du jour, la nuit.
- `opening.seen_shares` : la part de la fenêtre lue à part sur la chaleur et sur l'eau ; `scaled(twins, share, water=)` règle les flux d'air (eau, CO₂, particules, COV) sur la part de l'eau quand elle est lue. Avant, la part de la chaleur (0,16) s'appliquait aussi à l'eau (lue 1,5) et le jumeau voyait l'humidité monter. `seen_share` garde son sens (chaleur, sinon eau).
- `opening.failed` + `decide(failed=)` : l'aération montrée (bandeau ou « À essayer ») puis suivie dans l'heure (`RoomAdvisor.aim`, `AIM_MINUTES`), lue après 10 min (`OBSERVE_MINUTES`) à moins de `INEFFECTIVE` (0,3) de sa prévision sur son sujet (humidité ou moisissure : l'eau ; chaleur : la chaleur) → « Refermez », règle `ineffective`, phrase mesurée (`words["ineffective"]`). « Noté : ici, la fenêtre sèche moins que prévu. Hestia en tiendra compte » dans « À savoir » pendant `RESTING_MINUTES`. La mémoire elle-même = la note de l'aération jugée 1 h après la fermeture (`proof.belied`, réglage de nuit de la fenêtre). CO₂, particules, COV : pas encore lus à part, jamais dits inefficaces.
- `words.phrase` : trois façons de dire un gain selon `decision.level` — avéré tel quel ; probable `…_likely` (« devrait ») ; supposé `…_maybe` (« pourrait ») + `words["maybe"]` (« , à vérifier »). Une phrase sans forme propre garde « , sans doute ». Les faits mesurés (`ineffective`, `overheat`, sécurité) jamais au conditionnel. `sure=False` (« À essayer ») = au plus probable.
- Instantanés : `failed` capturé et rejoué. Fixture `chambre-p-6-novembre-16h20.json` ; tests `ReadApart`, `WithinPhysics` ; phrases revues dans `test_advisor_decide/proof/words`.

### 3.9.6 — 6 novembre 2026

Bilan de la nuit du 5 au 6 nov.
- Chambre M, 5 nov. de 21 h 40 à 21 h 49 : « Laissez ouvert encore 45 min » à chaque pas. `RoomAdvisor.previous` gardait le geste déjà vieilli avec l'heure du pas ; vieilli de nouveau au pas suivant (1 à 2 min plus tard) et arrondi aux 5 min (`aged`), il revenait à 45. → `decide.remembered(shown, at, decided, now)` : un compte à rebours que la décision garde compte depuis le moment où il a été dit ; même chose pour `tried`.
- Chambre A et Salon, 6 nov. de 8 h 06 à 8 h 36 : « la pluie arrive » allumé, éteint, rallumé (prévision autour de 20 min). → `safety.rain_believed` : une fois dite (`since` posé), la pluie reste « proche » (`RAIN_SOON`) tant que la prévision reste à `RAIN_SOON_KEPT` (40 min) ou moins, dans l'attente de `RAIN_SOON_WAIT` (45 min) ; au-delà de 60 min ou sous la pluie, comme avant. Sans pluviomètre, rien ne change.

### 3.9.5 — 5 novembre 2026

Frank, 5 nov. : « À essayer — Aérez 5 min » à Chambre P à 21 h 22, radiateur en chauffe ; est-ce pertinent selon le type de chauffage ? Proposition validée le 5 nov.
- Sept types (`advisor/physics/heaters.py`, `HEATERS`), lus dans le réglage « Type » de chaque chauffage (`heaters[].kind`) : `radiator` (convecteur ou soufflant, défaut), `radiant`, `inertia` (inertie fluide, pierre, fonte, radiateur à eau), `floor`, `stove` (bois, insert), `pellet`, `ac` (clim réversible, PAC).
- La chaleur rendue suit la chaleur demandée avec un délai du premier ordre (`given_off`) : 0 pour convecteur, rayonnant et clim ; 20 min granulés ; 30 min inertie ; 1 h poêle à bois ; 3 h plancher. Le compteur compte la demande (`Path.heating`), la pièce reçoit la chaleur rendue. Départ : la demande actuelle du thermostat, fenêtres telles qu'elles sont ; le poêle part de sa part mesurée (`house_now`).
- Un poêle à bois n'est pas coupé par une fenêtre ouverte (`Heater.window_cut`), quel que soit son thermostat.
- Clim réversible : kWh payés = chaleur / 3 (SCOP ordinaire).
- `Thermostat.kind` (facultatif, gardé dans les instantanés) ; `room/advice.py` `heater_kinds` lit le type dans toutes les pièces (celui d'un poêle est réglé dans sa pièce).
- Sans type réglé, rien ne change (testé : mêmes trajectoires, même décision).
- Instantané réel `tests/fixtures/chambre-p-5-novembre-21h22.json` : Aérez 5 min coûte +0,36 kWh avec un convecteur, +0,51 kWh avec l'inertie et reste « À essayer » (moisissure, effet supposé) ; avec un plancher, « Rien à faire ». Tests `tests/test_advisor_heaters.py`.
- Le délai reste une valeur par type ; l'apprendre pièce par pièce (puissance Versatile × température) est une piste.

### 3.9.4 — 5 novembre 2026

Soir du 5 nov., deux chambres :
- Chambre P, 21 h 33 : « À essayer — Aérez 5 min » 45 s après le « Refermez » qui finissait la première (75 → 73 %). → `decide(aired=)` (minutes depuis la fermeture d'une aération, `RoomAdvisor.shut_at`, gardé au redémarrage) : pendant `RESTING_MINUTES` (60, = `opening.SETTLE`, le temps de juger l'aération), plus d'« Aérez » dont le sujet principal n'est pas dans `FAST_SUBJECTS` (CO₂, particules, COV, mesurés en direct). Une aération de moins de 10 min n'est toujours pas jugée (`opening.settling`).
- Chambre M, 20 h 59 → 21 h 33 : « Refermez », puis « Rien à faire — Ouverte : 17,0 °C à 0 h » avec « À essayer — Laissez ouvert encore 15 min » qui allait 15, 10, 15, 10… → (1) `close` (maintenant ou plus tard) n'est jamais retenu faute de preuve, comme `keep` : la preuve ne règle que le conditionnel ; c'est une exception à CAHIER-MOTEUR § 4.1 ; (2) un compte à rebours affiché (`previous` ou `tried` de type `close`, « Refermez » = 0) n'est jamais allongé : les `close` à `after` plus grand sortent de `worth`.
- Instantanés : `tried` et `aired` capturés et rejoués. Fixtures `chambre-p-5-novembre-21h33.json`, `chambre-m-5-novembre-21h02.json` ; tests `AfterAnAiring`, `test_advisor_proof` revus.

### 3.9.3 — 5 novembre 2026

Frank, 5 nov. : « Laissez ouvert » partout, pas seulement après « Ouvrez ».
- `keep` est dans les scénarios dès qu'une fenêtre est ouverte. Après l'hystérésis (`hold` : une aération suivie garde son « Laissez ouvert encore N min »), un « Rien à faire » fenêtre ouverte devient `keep` (règle `best`) quand refermer maintenant coûte au moins `GAIN` de plus et fait une différence qui se sent (`significant(close, keep)`). Il tient ensuite comme en 3.9.2 (refermer ≥ `GAIN / 2` de plus).
- `keep` n'est jamais « À essayer » : la preuve ne règle que le conditionnel de la phrase (« sans doute »).
- Bandeau bleu « Au mieux » (`banner_level`, `level3` de `advisor3.ts`) : le geste est fait, rien de plus à faire — la phrase de la carte 2.1 « Le geste est fait : l'aération en cours fait son effet » (`room.ts`).
- Tests revus : Salon · Cuisine 5 nov. 7 h 26 sans aération demandée → `keep` (le COV reviendrait) ; Chambre P 3 nov. battant entrouvert → `keep` (59 % à 22 h au lieu de 70 % avec la part réelle de la fenêtre).

### 3.9.2 — 5 novembre 2026

Chambre A, 5 nov. : « À essayer — Ouvrez : 65 % d'humidité à 23 h au lieu de 74 % » à 20 h 31, fenêtre ouverte à 20 h 37, puis « Rien à faire — Humidité 65 % à 23 h : aucun geste ne ferait vraiment mieux » à 67 % (instantané `tests/fixtures/chambre-a-5-novembre-20h38.json`). `under_way` ne reconnaissait que les aérations à durée (« Aérez 20 min » → « Laissez ouvert encore 20 min », Chambre M au même moment) : « Ouvrez » n'a pas de durée, et une fois la fenêtre ouverte, son scénario est celui de « ne rien faire ».
- Nouveau geste `keep` (« Laissez ouvert ») : `under_way` change un « Ouvrez » suivi (bandeau ou « À essayer ») en `keep`, ajouté aux scénarios tant que la fenêtre est ouverte ; même trajectoire que `nothing`, sans dérangement.
- Il tient sans limite de 30 min tant que refermer maintenant coûterait au moins `GAIN / 2` de plus ; sinon le choix redevient libre (« Refermez », « Laissez ouvert encore N min » ou « Rien à faire »).
- `reference(keep)` = refermer maintenant : la phrase dit le gain contre la fenêtre fermée (« 65 % d'humidité à 23 h au lieu de 75 %, sans doute »), « Pourquoi ? » montre Ouverte et Fermée.
- « À essayer » gardé au redémarrage (`state["tried"]` de `room/advice.py`), comme le geste du bandeau.
- Verdict `keep_open`, `feedback.done("keep")` vrai (le geste suivi est l'« Ouvrez »), pictogramme `open` sur la carte (`advisor3.ts`).

### 3.9.1 — 5 novembre 2026

Chambre P, 5 nov. vers 18 h : bandeau « Rien à faire », mais « Baissez le volet ce soir : environ 0,1 kWh de chauffage en moins » dans le Ressenti et « Volet ouvert · à fermer » dans les appareils.
- `knowing.SHUTTER_HEAT, SHUTTER_ENERGY` 0,1 °C / 0,05 kWh → 0,3 °C / 0,25 kWh (la moitié de `SIGNIFICANT["energy"]`).
- Nouveau champ `volet` du conseil (`"fermer"` quand le Bon à savoir du volet est dit, sinon `null`) ; la carte (`room.ts` `shutterAdvice`) prend le volet du moteur 3 et plus la règle 2.1 (`engine/evolution.py` : volet à fermer dès le coucher du soleil si la pièce a besoin de chaleur). Sans moteur 3, la carte garde la règle 2.1.

### 3.9.0 — 5 novembre 2026

« Volets fermés quand vous partez » seulement pour une absence de 2 h ou plus (`Habits.shutters_away_after`, clé `volets_absence_apres_h`, 2 h par défaut, pas encore dans le panneau). Salon, 5 nov. : alarme en absence 24 min à midi, volets ouverts en plein soleil (FP2 165 lx), le moteur les croyait fermés.
- En direct (`room/advice.py` `_away_for`) : heures depuis le `last_changed` de l'alarme, ou depuis le début de la journée vide déclarée ; les volets comptent fermés une fois les 2 h passées.
- La nuit (`nightly._absences`, `_absence`) : durée totale de chaque absence lue dans l'historique de l'alarme (encore en cours = jusqu'à la fin de la lecture) ; une absence courte n'est jamais lue volets fermés, une longue l'est d'un bout à l'autre ; sans alarme, la durée de la journée vide déclarée.
- `Habits.shut(…, away_for=None)` : sans durée connue, l'absence compte comme avant.

### 3.8.0 — 5 novembre 2026

Confiance de Hestia Weather dans sa station (`niak-weather-integration/docs/STATION-EMPLACEMENT.md` § 4 et § 5, `api.station_trust(entry_id)`), lue par `weather_link.station_trust` ; un Weather qui ne la donne pas (ou qui échoue) = capteurs bruts, comme `station_shade`. Appliquée seulement si le capteur de Confort est celui de la station de Weather (`weather_link.from_station` : capteurs de `api.station`, ou `pluie_en_cours`).
- Température : `temperature.now` « forecast » ou « corrected » → `advisor_home._read_outdoor` prend `temperature.value` (mur ou toit au soleil : la prévision, ou la mesure moins l'écart appris) ; l'humidité suit à eau égale (`water.relative(retenue, absolute(mesurée, HR))`). `coming()` part de la valeur retenue : l'écart station − prévision dû au mur n'est plus prolongé sur douze heures. `outside()` ajoute `station_mesuree` et `retenue` (valeur, `now`, `why`).
- Vent : `wind.now` « forecast » (côté abrité) → `safety()` passe à `forbidden` la plus forte des rafales, station de Confort ou `wind.value` (km/h).
- Pluie : `rain.level` « handled » (pluviomètre sous un arbre ou un avant-toit) → `rain_believed(…, sheltered=True)` croit la pluie annoncée sans attendre de goutte (plus d'abandon au bout de `RAIN_SOON_WAIT`) ; la pluie mesurée interdit toujours.
- Pas encore : l'apprentissage de nuit lit toujours l'historique brut de la station (heures de mur au soleil comprises).
- Tests : `tests/test_station_trust.py` (10).

### 3.7.0 — 5 novembre 2026

Habitudes du foyer et « Votre maison » (`niak-comfort/docs/HABITUDES-FOYER.md` v1.0, validé par Frank le 5 novembre).
- `household.py` : `Habits.shutters_away` / `shutters_night` / `shutters_summer` (`volets_absence`, `volets_nuit`, `volets_ete` : `fermes` · `ouverts` · `variable`, défaut `variable` = rien ne change), `empty_day` (`journee_vide` {de, a}), `laundry` (`linge_pieces`, gardé, pas encore lu par une règle), `Sleep.weekend_end` (`sommeil.fin_weekend`) ; `Habits.away` (alarme absent ou vacances, sinon heures vides en semaine si aucune alarme), `Habits.shut`.
- `nightly.py` : `RoomSpec.panes`, `manual`, `habits`, `alarm`, `summer` ; `_shut_windows` lit l'alarme dans l'historique. Volet à la main fermé = surface de la fenêtre × `SHUT_SHADE` dans le soleil des façades, plus `shutter_insulation(surface, 1)` ; sans orientation, l'ombre de la pièce baisse de la part fermée. `advisor_home.learn` passe habitudes, alarme et saison (`summer` = saison de Weather).
- `room/advice.py` : même fermeture pour les prévisions (`coming`) et pour la nuit (`night_coming`, plus les volets de nuit si `fermes`) ; heures vides sans alarme = `armed_away` pour `safety.forbidden` (pas les vacances).
- Vitrage par type : `thermal.GLAZINGS` (g, U) simple 0,85 / 5,8, double 0,6 / 2,8, triple 0,5 / 1,0 dans `ordinary` ; facteur solaire par fenêtre en 4ᵉ élément des tuples de `through_windows` (défaut `GLASS` 0,6) ; buée par `surface.GLASS_FACTORS` (1 − U·0,13 : 0,25 / 0,64 / 0,87), la vitre la plus froide de la pièce. Vitrage de l'ouvrant (`openings.*.glazing`), sinon `foyer.vitrage`.
- « Votre maison » (`foyer.py`) : `volet`, `hauteur`, `murs`, `plage` ; `spec()` les prend pour l'ouvrant ou la pièce qui n'a pas les siens ; la plage cède au thermostat comme avant (`from_thermostat`). `repondu` : questions déjà vues.
- Tests : `tests/test_habitudes_foyer.py` (15).

### 3.6.0 — 5 novembre 2026

- Soleil sous une avancée par son ombre (`physics/sunlight.py` `Overhang`, `lit_share`) au lieu de `SHELTER_ATTENUATION` = 3 : part de la hauteur de la fenêtre éclairée = 1 − (A·tan(angle de profil) − B) / hauteur, angle de profil = tan(élévation) / cos(écart d'azimut) ; diffus × `SKY_UNDER` = 0,7. A et B lus dans `overhang_depth` / `overhang_gap` (« Avancée au-dessus », jamais lus jusque-là), sinon 0,6 m / 0,3 m si « Abritée » est cochée ; hauteur = celle de la fenêtre. `room/advice.py` `_overhang` met l'`Overhang` (ou False) à la place du booléen dans `orientations` : nuit et conseil en direct. La pluie garde le booléen (`sheltered`).
- Porte-fenêtre sud du Salon (A = 1 m, B = 0,3 m, 2,1 m) : 86 à 96 % éclairée de 10 h à 16 h le 5 novembre (avant : 33 %), moins de 5 % le 21 juin à 13 h 30.
- Rejeu du Salon · Cuisine sur l'historique du labo (31 oct. → 5 nov.) : le jumeau garde ~5 % du soleil calculé (`glass` 0,05) quel que soit le calcul, soit +0,2 °C prévus. Pas de journée propre : lundi 2 volets manuels fermés (absents ; FP2 5-13 lx à midi contre 70-270 lx), poêle aux heures de soleil les 1er, 3 et 4. Les volets manuels fermés seront traités à part (formulaire prévu par Frank).

### 3.5.0 — 5 novembre 2026

- Arrêt tôt des recherches (`physics/fit.py` `_nelder_mead`, `SETTLED` = 0,05 %) : fin dès que les sommets ne diffèrent plus que de 0,05 % (relatif), ou que le meilleur coût est infini (capteur sans historique). Avant, toujours 300 (chaleur) ou 400 (air) tours ; un coût plat multipliait les rétrécissements (Chambre test, humidité 0,001 → 0,001 : 3 328 évaluations, 26 % de la nuit). Rejeu de la nuit du 5 novembre (base du labo copiée) : 170 s → 38 s en local (28 min → ~6 min au NAS), coût d'entraînement atteint à moins de 1 % de la recherche complète (2,3 % au pire), décisions dans le bruit.
- Jugement sur la veille (`nightly.judged`, `EVEN` = 1,05) : le nouveau jumeau est gardé s'il prévoit la veille pas plus de 5 % moins bien (« egal »), plus seulement s'il fait mieux (« meilleur ») ; « pire » refusé ; un jumeau à erreur infinie jamais gardé. Nuit du 5 : 9 refus sur 15 étaient à moins de 5 %, le même jumeau inchangé ratant sa veille du simple au double d'un jour à l'autre. Rejeu : 8 meilleurs, 7 égaux gardés, 8 refusés (avant : 7 gardés, 15 refusés). Rapport de nuit : champ `verdict` ajouté, `avant`/`apres` à `null` au lieu d'`Infinity` (JSON invalide, jumeau COV du Salon).
- Mesures et banc : note `apprentissage-de-nuit-mesures.md` (dossier des sessions). Reste : Chambre P humidité jamais apprise depuis le 3 novembre (+31 % sur la veille), jumeau à revoir à part.

### 3.4.0 — 5 novembre 2026

- Aération en cours (`decide.under_way`) : une fois la fenêtre ouverte, le geste « open » ou « open_more » de N min montré au pas précédent (ou montré « À essayer », `tried`, avec `held` remis à 0) devient `Gesture("close", after=N)`, « Laissez ouvert encore N min ». Avant, les scénarios d'une pièce ouverte ne parlant que de refermer, le geste suivi disparaissait et la carte disait « Rien à faire — Ouverte ou fermée » (Salon · Cuisine, 5 novembre 7 h 26, porte-fenêtre ouverte sur « Aérez 5 min », fixture `salon-cuisine-5-novembre-7h26.json`). Le maintien (`HOLD_MINUTES`) garde aussi un « close » tant qu'il ne coûte pas plus que laisser ouvert, sans le gain `GAIN / 2`.
- Jumeau d'air jamais appris (`airfit.untrained`) : paramètres identiques à ceux du départ (`first`) = aucune nuit ne l'a ajusté aux mesures (capteur sans historique, ou jamais mieux). `RoomAdvisor._proof` ne le renforce plus par le moment : sujet « supposed », geste « À essayer » seulement. Au labo, le jumeau COV du Salon (`sensor.cov_cuisine` absent de l'enregistreur, erreur de la nuit infinie) mettait « Aérez 5 min — le COV retombe en 5 min » au bandeau. `phrase()` dit au conditionnel tout effet non prouvé (avant : seulement « reinforced »), pour un geste supposé gardé à l'écran.
- Pluie annoncée qui ne vient pas (`safety.rain_believed`, `AdvisorHome.rain_soon_since`) : « la pluie arrive » (≤ `RAIN_SOON`) crue `RAIN_SOON_WAIT` = 45 min sans pluie mesurée par la station, puis ignorée jusqu'à la pluie mesurée ou une prévision au-delà de `RAIN_GONE` = 60 min (ou aucune). Sans pluviomètre, toujours crue. Nuit du 4 novembre : radar à 20 min dès 20 h 16, premières gouttes à 21 h 49, pluie à 22 h 27.

### 3.3.0 — 4 novembre 2026

- L'ombre de la station vient de Hestia Weather quand il la partage (`api.station_shade`, Weather 3.1, CAHIER-MOTEUR.md § 7.4) : apprise chaque nuit sur 92 jours de statistiques horaires du capteur de soleil face à Open-Meteo (global, direct, diffus, nuages), complétée par les cases voisines puis par l'ombre déclarée par le foyer. `AdvisorHome.shade()` la donne aux nuages manqués (`clouds_missed`) ; l'ombre apprise par Confort (`station_shade`, 7 à 60 jours d'historique) ne sert plus qu'avec un Weather plus ancien, et sa nuit n'est plus faite sinon.
- Banc du 4 novembre (56 jours de la GW2000A de la maison) : 31 cases apprises dès la première nuit (28 identiques à la règle du ciel clair, 3 de plus par le rayonnement direct), 143 des 161 positions du soleil connues avec les voisines. Au labo, dont l'archive commence le 31 octobre, Confort seul n'en avait appris aucune.
- `outside()` (« Fiabilité », « Le dehors ») : `ombre_cases` (apprises), `ombre_positions` (positions du soleil ici sur un an), `ombre_connues`, `ombre_declaree`, `ombre_source`.

### 3.2.0 — 4 novembre 2026

- Planning du chauffage lu dans ha-chauffage (issue #42, `engine/schedule.py`, `schedule_link.py`) : « Prochain changement » (`…_next_change`, armellarcier/ha-chauffage#82) s'il existe, sinon « Préréglage prévu » (`next_start`, `next_preset`, `temperatures`), et la fin de la dérogation quand elle est en cours (le créneau annoncé peut alors ne jamais venir). À défaut, Scheduler (issue #46) : les plannings en marche qui pilotent le thermostat (`entities`), l'action du prochain créneau qui change quelque chose (`actions`, `next_slot`, `next_trigger`), la température du préréglage lue dans le Versatile Thermostat ; le plus proche de plusieurs plannings. Ses conditions (jour ouvré, présence) ne sont pas prévues.
- `Thermostat.then` / `Thermostat.at` : la consigne du créneau suivant et dans combien de minutes ; `scheduled(minutes)` la donne à chaque pas de chaque scénario, aussi pour « Rallumez » et « Remettez le chauffage à … » (la consigne donnée à la main ne tient que jusqu'au créneau suivant). `heating_back` en tient compte de lui-même.
- Note « Chauffage prévu à {at} : {temperature} °C visés » (`knowing.heating_planned`) quand le créneau suivant relève la consigne dans les 6 h, jamais pendant le sommeil ; un plan, donc prouvé.
- `features.planned` : le prochain changement, pièce froide ou non (la carte complète le met dans « À venir »). `schedule.heard` le tait dans une pièce non chauffée et quand le chauffage est éteint (mode `off`, ou chauffage hors Versatile Thermostat à l'arrêt), sauf si le changement le rallume (`heat`, `auto`, `heat_cool`) ou que l'arrêt est une pause que le thermostat lève seul (fenêtre, délestage, sommeil, sécurité, inhibition).
- `schedule.is_schedule` : un planning Scheduler reconnu à ses attributs (`entities`, `actions`, `timeslots`, `next_trigger`), même recopié par Remote Home-Assistant.

### 3.1.1 — 4 novembre 2026

- « À essayer » tient comme le bandeau : l'essai affiché reste tant qu'il est presque aussi bon que le meilleur (même marge), et il traverse une rafale qui l'interdit un instant. Chambre AL, 4 novembre, rejeu de 14 h 18 à 16 h 53 : 6 changements de geste au lieu de 12 (30 changements de texte depuis 21 h la veille).
- L'heure annoncée pour l'humidité est arrondie au quart d'heure. Pour une fenêtre laissée ouverte, c'est l'heure de fin de la prévision (« 58 % d'humidité à 18 h au lieu de 70 % ») : elle n'avance plus de 5 minutes à chaque calcul.
- Une règle de sécurité qui fait refermer (pluie, rafales) ne fait plus échouer le conseil d'une pièce dont la fenêtre vient d'être vue ouverte (Salon · Cuisine, 4 novembre à 6 h 26).

### 3.1.0 — 4 novembre 2026

- Une note pour chaque geste (CAHIER-MOTEUR.md § 15.1, proposé par Frank, `advisor/notes.py`). Une aération, une marche de la VMC rapide ou du purificateur est jugée **1 h après sa fin**, contre le jumeau **sans le geste** : effet annoncé (avec − sans) et effet mesuré (mesuré − sans). Note + (de la moitié au double, ou plus), 0 (moins de la moitié), − (l'inverse).
- Rien n'est noté si autre chose a agi pendant le geste ou l'heure qui suit : fenêtre rouverte, VMC ou purificateur qui change, source d'humidité (douche, cuisine). Un geste écarté le jour (`ecartes`) l'est aussi la nuit.
- La nuit corrige chaque catégorie (pièce × geste × sujet) vers la médiane de ses notes récentes (poids divisé par 2 en 15 jours, 3 notes au moins), au plus ×2 ou ÷2 par nuit, gardée si la dernière journée n'est pas prévue plus de 5 % moins bien. Pour la chaleur, elle remplace l'ancienne correction des fenêtres ; pour l'humidité, le CO₂, les COV et les particules, elle est nouvelle ; la part du débit de la VMC (`boost_scale`) et du purificateur (`purifier_scale`, nouveau) en viennent aussi.
- Preuves : « appris » si la médiane des 10 dernières notes est entre la moitié et le double ; « démenti » dès que les 2 dernières sont à 0 ou −, quoi qu'il y ait eu avant.
- « Ce que Hestia-FB sait » reçoit pour chaque effet ses dernières notes (« 0 0 − ») et la correction de la nuit.

### 3.0.6 — 3 novembre 2026

- L'humidité se dit une heure après la fermeture de la fenêtre, et non au plus bas de l'aération : les murs et la literie rechargent l'air en quelques minutes (Chambre P, 3 novembre : 66 % fenêtre ouverte, 69 % dix minutes après l'avoir refermée). Si rien ne reste, la carte dit « l'humidité baisse pendant l'aération, puis revient ».
- Un effet démenti par les gestes redescend à « supposé » : deux aérations au moins dont l'effet mesuré fait moins de la moitié du prévu, ou va dans l'autre sens (`proof.belied`). Le geste passe en « À essayer » au lieu du bandeau, même si l'air de dehors est plus sec. Avant, une preuve ne pouvait que monter.
- L'aération qui se termine est notée tout de suite comme geste vu (prévu, mesuré), sans attendre la nuit (`opening.closed_cases`). La nuit ne l'efface plus si un trou de l'historique l'empêche de la relire.

### 3.0.5 — 3 novembre 2026

- La fenêtre ouverte est regardée au travail (`advisor/opening.py`). Au premier pas où elle est vue ouverte, le moteur garde ce que le jumeau lui prête. Dix minutes plus tard, il compare à la mesure : la température d'abord, l'eau de l'air si la température bouge trop peu. Le reste de l'aération est jugé avec la part réellement faite (0 à 1,5 fois la prévision). Chambre P, 3 novembre, un battant entrouvert : 12 % de la prévision. « Laissez ouvert encore 10 min · 13,6 points d'humidité en moins » devient « Rien à faire », avec en « Bon à savoir » : « Ouverte depuis 19 h 19 : 18,2 → 18,1 °C, 67 → 69 % : elle renouvelle peu l'air ». La part est notée dans le journal (`part_fenetre`).

### 3.0.4 — 3 novembre 2026

- « Cette nuit, pensez à ouvrir » seulement si le foyer ouvre la nuit (« Ouvrir une fenêtre la nuit », éteint par défaut). Avant, le conseil du soir oubliait ce réglage : la Chambre P le disait le 3 novembre, quand personne n'ouvre la nuit.
- Nouveau « Bon à savoir » quand l'humidité est en jeu (fenêtre ouverte, humidité au-dessus de son repère, geste ou essai pour elle) : l'air de dehors dit en eau, pas en %. Par exemple « Dehors 78 % à 9,9 °C, mais moins d'eau qu'ici : 7,3 g par m³ contre 10,7 ». Sinon « plus d'eau qu'ici, aérer fait monter l'humidité » ou « autant d'eau qu'ici ». Sans lui, le % de dehors semblait contredire le conseil.
- Le soir, l'humidité se dit en valeur (« 62 % d'humidité au lieu de 70 % ») et non plus en points. La carte ne répète plus « Cette nuit, pensez à… » dans « Bon à savoir ».

### 3.0.3 — 3 novembre 2026

- L'humidité se dit en valeur, à l'heure où le geste fait le plus : « Vers 19 h 35 : 56 % d'humidité au lieu de 67 % ». Avant : « 13,6 points d'humidité en moins », une différence à recalculer soi-même (Frank : « c'est vraiment difficile à comprendre »).
- La carte n'affiche « Optimisé par l'apprentissage » que pour un effet avéré dans la pièce. Avant, elle l'affichait aussi pour un effet seulement probable : la Chambre P le portait pour une fenêtre jamais vue ouverte.

### 3.0.2 — 3 novembre 2026

- « Plus tard » seulement pour ce que le dehors apporte (plus frais, plus sec, le soleil parti). Le moment tardif est rejoué avec le dehors figé : si la pièce seule explique qu'il batte la même aération maintenant, il est écarté. Avant, le CO₂ qui remonte d'ici la fin de la prévision (3 h) faisait paraître tout moment tardif meilleur, et le moment reculait sans jamais venir (Salon · Cuisine, 15 h à 18 h). « Aérez » vient quand aérer maintenant en vaut la peine.
- « Laissez ouvert encore 10 min » se dit face à « Refermez maintenant », et non face à la fenêtre laissée ouverte trois heures : la Chambre P, ouverte pour l'humidité, disait « 2,4 kWh de chauffage économisés » ; elle dit « 11 points d'humidité en moins ».
- Avant sa première nuit, une pièce reçoit 5 % du poêle, celle où il se trouve 60 % (au lieu de 20 % partout) : au labo, la Chambre M prévoyait 30 °C à 20 h à l'allumage du poêle et disait « Ouvrez ». Appris ensuite : 74 % au Salon · Cuisine, 0 à 27 % ailleurs.
- Une surface déclarée après coup garde la chaleur déjà apprise : seuls les jumeaux de l'air sont refaits.
- L'apprentissage de nuit fouille les 7 derniers jours (les gestes restent comptés sur tout l'historique) et ne refait plus deux fois la même prévision d'une heure : 4 jours en 3,5 s au lieu de 5,2 par pièce sur le banc, 12 jours en 7 s au lieu de 19, et un historique de 60 jours ne coûte plus que 7 jours. Même résultat qu'avant jusqu'à 7 jours.

### 3.0.1 — 3 novembre 2026

- Un « plus tard » annoncé ne recule plus à chaque calcul : « Aérez 5 min vers 17 h 15 » reste 17 h 15 tant qu'aucun autre moment ne fait nettement mieux. Avant, le moment annoncé n'était jamais comparé (les moments comparés sont espacés d'un quart d'heure à partir de maintenant), et le Salon · Cuisine a dit « dans une heure » de 15 h à 18 h.
- Un « même air » a le volume de toutes ses pièces : les surfaces déclarées du Salon et de la Cuisine s'additionnent. Avant, seule la pièce qui conseille comptait.
- Une surface déclarée après coup refait les jumeaux à la bonne taille (les effets observés sont gardés, la nuit réapprend le reste). Avant, ils gardaient pour toujours les 40 m³ d'une pièce ordinaire : au labo, le CO₂ du Salon · Cuisine montait presque trois fois trop vite.
- « À propos » le dit « 3.0.x bêta » tant que la génération 3.0 n'a pas fait ses bêtas dans de vraies maisons (`BETA` dans `advisor/__init__.py`). Le numéro écrit dans les instantanés et le journal reste nu.

### 3.0.0 — 3 novembre 2026

Le moteur entre dans l'intégration (étape C de `PASSAGE-CONFORT-3.md`). Il reprend tout ce qui a été mis au point au labo depuis le 31 octobre :

- conseils par comparaison de gestes simulés sur les jumeaux de chaque pièce (chaleur, humidité, CO₂, particules, COV) ;
- interdits de sécurité : pluie, rafales, vigilance, absence, gel ;
- la plage suit le thermostat, le poêle simulé, « Coupez le poêle » quand la consigne est dépassée trop longtemps ;
- durées de 5 en 5 min, « Laissez ouvert encore N min », source du moment, air traversant ;
- conseil gardé au moins 30 min tant qu'il aide, pas d'appareil conseillé la nuit ;
- « Bon à savoir » : le soleil en une ligne, seulement quand il compte ;
- apprentissage de chaque nuit, avec les fenêtres recalées sur les vraies ouvertures ;
- un geste « plus tard » dit son heure (« Aérez 15 min vers 13 h 50 »).
