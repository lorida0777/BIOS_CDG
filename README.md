# BIOS_CDG

Vidéos de présentation de l'offre **Contrôle de gestion de BIOS Madagascar** : deux versions de moins d'une minute, en 1920 × 1080 à 30 images/s, avec une voix off française (Ariane).

Les vidéos sont faites avec [HyperFrames](https://hyperframes.heygen.com) : chaque scène est une page HTML animée, rendue en vidéo image par image.

| Version | Dossier | Durée | Style | Rendu |
|---|---|---|---|---|
| 1 | `video/` | 59,5 s | Motion design corporate BIOS (fond bleu nuit, accent orange), comme la vidéo Comptabilité | `rendus/BIOS-Madagascar-CDG-v1.mp4` |
| 2 « Nuit de clôture » | `video-v2/` | 55,35 s | Film de cinéma : vrais plans vidéo étalonnés bleu nuit / orange, bandes noires 2,39:1 | `rendus/BIOS-Madagascar-CDG-v2-nuit-de-cloture.mp4` |

Les deux versions se terminent de la même façon : croissants de particules autour du logo, lumière dorée, puis signature « Contrôle de gestion. Vos chiffres au service de vos décisions. »

## Version 1

| Scène | Début | Contenu |
|---|---|---|
| 1. Accroche (`sc01-hook`) | 0 s | L'homme au clavier : « Plusieurs entités. Des chiffres dispersés. Une vision groupe qui vous échappe ? » Le clip s'embrase, comme dans la vidéo Comptabilité. |
| 2. BIOS (`sc02-bios`) | 10,1 s | Logo et photo d'équipe : « Nous fiabilisons les chiffres de votre groupe, de l'intercompany au pilotage. » |
| 3. Méthode (`sc03-expertises`) | 18,1 s | La méthode en 5 étapes : collecter, structurer, analyser, calculer, piloter. |
| 4. Livrables (`sc04-tech`) | 33,05 s | Bases intercompany, tableaux de bord, analyses et reportings. |
| 5. Références (`sc05-humain`) | 41,15 s | Types de groupes accompagnés, près de 100 entités légales, mosaïque des 26 portraits de l'équipe. |
| 6. Fin (`sc06-outro`) | 52 s | Logo, slogan, signature « Du conseil à l'exécution ». |

## Version 2 « Nuit de clôture »

La nuit de clôture d'un groupe : la ville vue du ciel est le groupe, et le film finit à l'aube, quand les chiffres sont clairs. Le découpage plan par plan est dans [STORYBOARD-v2.md](STORYBOARD-v2.md) et le storyboard en images dans `storyboard/index.html`.

| Scène | Début | Contenu |
|---|---|---|
| 1. Le constat (`sc01-constat`) | 0 s | Tableur au stylo, homme au clavier, écran flou : « Lesquels sont justes ? » Zoom dans l'écran. |
| 2. Le problème (`sc02-ecarts`) | 9,4 s | Ville de nuit avec les noms des entités, puis l'autoroute avec les étiquettes Refacturations, Redevances, Flux intercompany. Une traînée de phares fait la transition. |
| 3. BIOS (`sc03-bios`) | 17,2 s | Logo dans le ciel ; la ville passe du bleu froid à une lumière chaude. |
| 4. La méthode (`sc04-methode`) | 23,2 s | Cinq gros plans, un verbe par coupe : Collecter, Rapprocher, Expliquer, Calculer, Piloter. |
| 5. La preuve (`sc05-preuve`) | 37,4 s | L'image de l'analyste recule sur l'aube ; compteur jusqu'à 100 entités légales. |
| Transition de fin (`sc05-fin`) | 45 s | Reprise exacte de la fin de la version 1. |
| 6. Signature (`sc06-outro`) | 47,85 s | Identique à la version 1. |

Règle de cette version : aucune ligne ni réseau entre les immeubles. Le lien passe par la lumière et l'étalonnage.

## Organisation du dépôt

```
sources/fiche-offre-cdg.webp   fiche de l'offre (contenu des textes)
voix/textes.json               voix off de la version 1, scène par scène
voix-v2/textes.json            voix off de la version 2
STORYBOARD-v2.md               découpage cinéma de la version 2
storyboard/                    storyboard en images de la version 2
rendus/                        les deux vidéos finales
video/                         projet HyperFrames de la version 1
  index.html                   composition principale : scènes, voix, musique, sons
  compositions/                une page HTML par scène
  assets/footage/              clip Excel, boule de feu, transition calculée
  assets/portraits/            les 26 portraits de la mosaïque
  outils/                      boule_de_feu.py, femme_brule.py (transition de feu)
video-v2/                      projet HyperFrames de la version 2
  assets/footage/              piste-a.mp4 et piste-b.mp4 : les plans montés et étalonnés
  outils/piste_image.py        fabrique ces deux pistes à partir des clips Pexels
```

Les caches HyperFrames et les clips Pexels bruts ne sont pas versionnés (voir `.gitignore`).

## Utilisation

Depuis le dossier `video` ou `video-v2` (Node.js requis) :

```powershell
npx hyperframes preview --background   # aperçu dans le navigateur (Studio)
npx hyperframes check                   # vérification du projet
npx hyperframes render --quality delivery -o ../rendus/<nom>.mp4
```

### Refaire la piste image de la version 2

Il faut les 12 clips Pexels dans `video/assets/footage/pexels/` (numéros dans `STORYBOARD-v2.md`, nommés `p<numéro>.mp4`), Python et `ffmpeg`. Depuis `video-v2` :

```powershell
python outils/piste_image.py
```

Le script recrée `piste-a.mp4` (scènes 1 à 4 avec leurs transitions) et `piste-b.mp4` (l'aube de la scène 5).

### Refaire la transition de feu de la version 1

Depuis `video` (Python avec `numpy`, et `ffmpeg`) :

```powershell
python outils/boule_de_feu.py assets/footage/boule-de-feu.mp4
python outils/femme_brule.py assets/footage/excel-1080.mp4 assets/footage/boule-de-feu.mp4 assets/footage/excel-feu.mp4 8.0 1.0634
```

## Sources des médias

- **Plans vidéo** : Pexels (licence Pexels). Version 1 : vidéo n° 8478748 (homme au clavier). Version 2 : les numéros sont listés dans `STORYBOARD-v2.md`.
- **Boule de feu** : générée par `outils/boule_de_feu.py`, sans clip externe.
- **Voix off** : synthèse vocale, voix fr-CH-ArianeNeural.
- **Effets sonores** : bibliothèque HyperFrames (voir `assets/sfx/CREDITS.md`).
- **Musique** : la même piste que la vidéo Comptabilité ; origine et licence à documenter.

## Avant diffusion

- Version 1 : obtenir l'accord des 26 personnes des portraits et des personnes de la photo d'équipe.
- Version 2 : le plan « Piloter » montre des écrans de type bourse, à remplacer par un vrai tableau de bord BIOS si possible ; les symboles « $ » du plan « Rapprocher » restent visibles.
- Vérifier l'adresse du site affichée à la fin (`www.bios-expertise.fr`).
- Documenter la licence de la musique.
