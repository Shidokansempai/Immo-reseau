# Format du projet (.json) — Studio de montage

Le même fichier s'ouvre dans le studio (onglet Projet > Ouvrir) et se rend en MP4 avec
`scripts/render_project.py`. Les temps sont en secondes.

```json
{
  "name": "Technique de la semaine",
  "brand": "fighter",            // "fighter" | "immo"  → couleurs, polices, signature
  "fmt": "9:16",                 // "9:16" | "4:5" | "1:1" | "16:9"
  "bpm": 96,                     // tempo de la musique, sert à caler les coupes
  "clips": [                     // la piste vidéo, jouée bout à bout dans l'ordre
    {"kind": "video", "mname": "IMG_2041.MOV", "in": 3.2, "dur": 1.8, "speed": 1,
     "fx": "punch", "trans": "cut", "kb": false, "mute": false},
    {"kind": "image", "mname": "facade.jpg", "dur": 3, "fx": "luxe", "trans": "fade", "kb": true},
    {"kind": "card",  "title": "COURS D'ESSAI OFFERT", "dur": 2.5, "trans": "flash", "bg": null},
    {"kind": "slot",  "note": "Plan large du dojo", "dur": 2}
  ],
  "texts": [
    {"start": 0, "dur": 1.8, "text": "90 % des débutants ratent ce coup", "style": "hook",
     "anim": "pop", "y": 0.22, "size": 1, "color": null}
  ],
  "audio": {"name": "musique.mp3", "vol": 0.8, "fin": 0.5, "fout": 1.5, "clipVol": 1, "offset": 0},
  "opt": {"mark": true, "markText": "FIGHTER ACADEMY · LE TAMPON", "progress": true}
}
```

## Champs des plans (`clips`)
| champ | valeurs | rôle |
|---|---|---|
| kind | video, image, card, slot | slot = plan à tourner (aplat de couleur au rendu) |
| mname | nom du fichier | recherché dans `--media` (insensible à la casse, sous-dossiers compris) |
| in | s | point d'entrée dans le rush (vidéo) |
| dur | s | durée à l'écran (après changement de vitesse) |
| speed | 0.25 · 0.5 · 0.75 · 1 · 1.5 · 2 | 0.5 = ralenti ×2 |
| fx | none, punch, dojo, tropical, cine, luxe | étalonnage |
| trans | cut, fade, whip, zoom, flash, glitch | transition d'ENTRÉE du plan (0,35 s) |
| kb | bool | zoom lent de 12 % sur la durée du plan |
| mute | bool | coupe le son du rush |

## Champs des textes (`texts`)
| style | usage | position `y` conseillée |
|---|---|---|
| hook | accroche des 2 premières secondes, bandeaux couleur | 0.18 – 0.25 |
| big | chiffre ou mot géant (prix, « VENDU », « L'ERREUR ») | 0.40 – 0.50 |
| sub | sous-titre karaoké, le mot courant passe en couleur | 0.68 – 0.74 |
| lower | bandeau d'info (lieu, surface, nom de technique) | 0.78 – 0.84 |
| cta | bouton d'appel à l'action final | 0.84 – 0.88 |

`anim` : pop, slide, type, none (au rendu MP4 : fondu d'entrée/sortie, sauf none).
Sous-titres : 2 à 4 mots par bloc, un bloc toutes les 0,6 à 1,2 s.
