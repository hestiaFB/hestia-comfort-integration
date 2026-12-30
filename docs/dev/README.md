# Notes techniques

Pour les développeurs. Le guide pour les utilisateurs est [ici](../guide.md).

## Tests et compilation

- Tests Python : Python 3.14, `pip install -r requirements-test.txt`, puis `python -m unittest discover -s tests -p 'test_*.py'`.
- Types : `pip install mypy`, puis `python -m mypy --follow-imports=silent --ignore-missing-imports custom_components/hestia_comfort/api.py custom_components/hestia_comfort/recorder_history.py custom_components/hestia_comfort/room/constants.py` (les fichiers déjà typés ; la liste grandit avec eux).
- Le moteur (`engine/`) est du Python pur : `level.py` (le niveau), `house.py` (le conseil et les notifications), `journal.py` (jours, nuits, semaines), `words.py` (les phrases). Le coordinateur d’une pièce (`coordinator.py`) lit les capteurs, `home.py` réunit les pièces et envoie les notifications.
- Panneau : `cd frontend && npm ci && npm run validate` (produit `custom_components/hestia_comfort/frontend/panel.js`).
- Carte : `cd card && npm ci && npm run validate` (produit `custom_components/hestia_comfort/frontend/hestia-comfort-card.js`).
- Chargement des cartes : `cd card && npx playwright install chromium firefox && HESTIA_TEST_FIREFOX=1 npm run test:loading`. Vérifie les cartes logement et pièce, et leur éditeur, avant et après l’initialisation de Home Assistant, sur deux onglets, avec cache et rechargement.

## Bancs visuels

Données fictives, aucune connexion à un Home Assistant réel :

- `card/preview/` : toutes les cartes compilées, sur des pièces inventées. `python card/preview/exemples.py` les recalcule avec le moteur, `cd card && npm run preview` en fait des images ;
- `frontend/tests/hub-harness.mjs` : le panneau Hestia-FB.

Les images de `docs/images/` viennent de ces bancs.

## Traduire

Hestia Confort parle français et anglais. Le français est écrit dans le code ; chaque autre langue est un dictionnaire « phrase française → traduction ». Pour ajouter une langue, traduisez ces fichiers en partant de l’anglais :

| Fichier | Ce qu’il traduit |
| --- | --- |
| `card/src/i18n/en.ts` | Les cartes et le bilan |
| `frontend/i18n-en.ts` et `frontend/socle/i18n-en.ts` | Le panneau Hestia-FB |
| `custom_components/hestia_comfort/engine/i18n_en.py` | Les conseils et les textes calculés pour la carte et le panneau |
| `custom_components/hestia_comfort/translations/en.json` | L’assistant de Paramètres et les noms des entités |

Les valeurs des entités restent en français : elles servent aux automatisations. Les tests vérifient qu’aucune phrase n’est oubliée et que les `{noms}` entre accolades sont gardés.

Pas à l’aise avec ces fichiers ? [Ouvrez une demande « Traduction »](https://github.com/hestiaFB/hestia-comfort-integration/issues/new?title=Traduction%20%3A%20) : on vous envoie la liste des phrases, et on s’occupe du reste.

## Interfaces

- API WebSocket : `hestia_comfort/entries`, `hestia_comfort/view`, `hestia_comfort/subscribe`, `hestia_comfort/home_subscribe` en lecture (vue version 2) ; `hestia_comfort/respond` (« C’est voulu ») et `hestia_comfort/set_notify` (administrateur).
- Hestia Weather : `weather_link.py` lit son API publique (station, prévisions, `air()` depuis Weather 2.5.7).

## Notes de conception

| Note | Sujet |
| --- | --- |
| [CHARGEMENT-CARTES.md](CHARGEMENT-CARTES.md) | Chargement fiable des cartes (0.6) |
| [MOTEUR-VERSIONS.md](MOTEUR-VERSIONS.md) | Les versions du moteur de conseil |

Les notes du moteur 3 (cahier, conception, habitudes, réglages) ont été retirées avec lui en 4.0 : elles restent dans l’historique, étiquette `v3.5.0b4`.
