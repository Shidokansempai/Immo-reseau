---
name: montage-reel
description: Monte et rend des vidéos courtes verticales (Reels Instagram, TikTok, Shorts, Stories, Facebook) en MP4 H.264 prêt à publier, à partir de rushes et d'un plan de montage. À utiliser dès que Jules demande de monter, couper, assembler, sous-titrer, mettre en musique, exporter ou convertir une vidéo, de transformer un projet du « Studio de montage » (.json) en MP4, ou de convertir un export WebM en MP4, que ce soit pour Immo Réseau ou pour Fighter Academy Karaté.
---

# Montage reel : du rush au MP4 publiable

Ce skill est le moteur de rendu du **Studio de montage** (`studio/index.html`). Le studio sert à
composer à l'œil (plans, textes, transitions, musique) ; ce skill produit le fichier final en
qualité maximale avec ffmpeg.

## Quand l'utiliser
- Jules fournit un projet `.json` exporté du studio (ou collé via « Copier le plan pour Claude ») + ses rushes.
- Jules fournit seulement des rushes et une intention (« fais-moi un reel de la séance de ce soir ») :
  écris toi-même le projet JSON (format dans `references/format-projet.md`), puis rends-le.
- Jules a un export `.webm` du studio et veut un `.mp4` : conversion simple (voir plus bas).

## Procédure
1. **Inventaire** : liste les rushes (`ffprobe` pour durée, résolution, présence de son). Repère les
   noms de fichiers : le projet référence les médias par `mname` (nom exact du fichier).
2. **Plan de montage** : si pas de projet, écris-le en suivant `references/regles-montage.md`
   (accroche < 2 s, plan moyen 1,2 à 2,5 s, coupes sur le beat, CTA final unique). Pour un sujet
   immobilier, applique aussi le skill `reel-immo-reunion` ; pour le dojo, `reel-dojo-fighter`.
3. **Brouillon rapide** pour valider le rythme :
   `python3 .claude/skills/montage-reel/scripts/render_project.py projet.json --media DOSSIER_RUSHES --out apercu.mp4 --draft`
4. **Rendu final** (1080×1920, CRF 18, AAC 192k, faststart) :
   `python3 .claude/skills/montage-reel/scripts/render_project.py projet.json --media DOSSIER_RUSHES --out reel.mp4`
   Options : `--music fichier.mp3` (remplace la musique), `--no-slots` (supprime les plans encore « à filmer »).
5. **Contrôle qualité** : extrais 4 à 6 images clés (`ffmpeg -ss T -i reel.mp4 -frames:v 1`) et
   regarde-les : texte lisible, rien dans les zones masquées par l'interface (haut 250 px, bas 380 px,
   droite 140 px en 9:16), pas d'aplat « plan à filmer » oublié, durée annoncée.
6. **Livraison** : donne le chemin du MP4, sa durée, son poids, et la légende + hashtags
   (skill `accroches-legendes`).

## Ce que le moteur sait faire
- Plans vidéo (point d'entrée, vitesse 0,25 à 2 avec son ré-étiré), photos, cartons titre, plans vides.
- Recadrage automatique « cover » vers 9:16, 4:5, 1:1 ou 16:9 ; zoom lent Ken Burns.
- Étalonnages : `punch`, `dojo` (N&B contrasté), `tropical` (lumière péi), `cine` (vignette), `luxe`.
- Transitions : coupe, fondu, whip pan, zoom, flash blanc, glitch (le plan précédent est figé, la durée totale ne change pas).
- Textes : accroche en bandeaux, chiffre géant, sous-titres karaoké mot à mot, bandeau bas, bouton CTA.
- Signature de marque, barre de progression (rétention), musique avec fondus, décalage et mixage sous les voix.
- Polices embarquées dans `assets/fonts` (Anton, Playfair Display, Archivo) : rendu identique au studio.

## Conversions utiles
- WebM du studio → MP4 Instagram :
  `ffmpeg -i in.webm -c:v libx264 -crf 18 -preset medium -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart out.mp4`
- Horizontal → vertical flou (sans perdre le cadre) :
  `ffmpeg -i in.mp4 -filter_complex "[0]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=30[bg];[0]scale=1080:-2[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2" -c:a copy out.mp4`
- Couper les silences d'une prise face caméra : `silencedetect=noise=-35dB:d=0.4`, puis monter les segments parlés.
- Normaliser la voix : `-af loudnorm=I=-14:TP=-1.5:LRA=11` (niveau des plateformes sociales).

## Pièges
- Le projet référence les médias par nom de fichier : renomme les rushes avant si besoin, jamais le JSON au hasard.
- Un plan vidéo plus long que le rush est raccourci au rush disponible : vérifie les durées.
- Musique : seulement des titres libres de droits ou la bibliothèque sonore de la plateforme.
  Une musique commerciale peut faire couper le son ou bloquer la vidéo.
- Mineurs (cours enfants) : n'utilise que des images pour lesquelles Jules confirme l'autorisation parentale.
