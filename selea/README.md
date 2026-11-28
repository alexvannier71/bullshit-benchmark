# Édition Selea de BullshitBench

Fork de [petergpt/bullshit-benchmark](https://github.com/petergpt/bullshit-benchmark) (licence MIT, © Peter Gostev), habillé aux couleurs Selea pour les formations et présentations en clientèle. Les données et le code d'analyse restent ceux du dépôt d'origine.

## Principe

Le code d'origine (`viewer/next/`, `viewer/index.next.html`) n'est jamais modifié. `selea/theme.py` en tire une copie convertie :

| Fichier généré | Rôle |
| --- | --- |
| `viewer/selea/` | Copie du tableau de bord, couleurs et polices converties |
| `viewer/index.selea.html` | Page d'entrée Selea (logo, mention de la source) |
| `index.html` | Redirection vers la page Selea |
| `viewer/index.original.html` | Charte d'origine, avec un bouton de retour vers la charte Selea |

Sources propres à Selea : `selea/theme.py` (correspondance des couleurs), `selea/selea.css` (polices, logo, mention), `selea/assets/` (polices Fahkwang et IBM Plex Sans sous licence OFL, logos, favicon, repris de `selea-site`).

## Bascule entre les chartes

Le bouton « Original theme » du bandeau ouvre la même vue dans la charte d'origine, filtres compris ; « Selea theme » ramène à la charte Selea.

L'export PNG de la version Selea porte le logo Selea et la mention « BullshitBench by Peter Gostev · MIT licence · Selea edition ».

## Correspondance des couleurs

| Rôle | Origine | Selea |
| --- | --- | --- |
| Bandeau | vert forêt `#18493F` | `--blue-dark` `#0C2470` |
| Accent d'interface | `#1D5B50` | `--blue-mid` `#2757D6` |
| Rejet clair | vert `#23804D` | `--blue-mid` `#2757D6` |
| Contestation partielle | ambre `#B97816` | `--copper-brand` `#CC6633` |
| Absurdité acceptée | rouge `#B6493F` | `--framboise` `#9C3A5F` |
| Refus | gris `#89928F` | gris chaud `#9B968D` |
| Fonds | crèmes | `--cream` `#FAF7F2`, `--cream-deep` `#F4EFE6` |
| Texte | `#1D2521` | `--on-light` `#081840` |

Les autres teintes suivent la même règle (verts vers bleus, ors vers cuivres, rouges vers framboise). Les couleurs propres à chaque laboratoire (`brands.mjs`) sont conservées.

## Mettre à jour depuis le dépôt d'origine

1. Sur GitHub, bouton « Sync fork » du fork, ou en local `git fetch upstream && git merge upstream/main`.
2. Régénérer : `python3 /Users/alexandre/Documents/GitHub/bullshit-benchmark/selea/theme.py`
3. Le script s'arrête avec un message explicite si la structure de `index.next.html` a changé.

## Consultation

En local, depuis la racine du dépôt :
`python3 -m http.server 8795 --bind 127.0.0.1`, puis http://127.0.0.1:8795/

En ligne : activer GitHub Pages sur le fork (Settings › Pages › branche `main`, dossier racine). Aucun build Netlify n'est concerné.
