---
name: reel-immo-reunion
description: Conçoit des vidéos immobilières courtes pour Jules, conseiller et manager Immo Réseau à La Réunion — visites express, avant/après, avis de marché, « vendu », conseils vendeurs/acquéreurs, recrutement de mandataires. Produit le script, la liste de plans à tourner, les textes à l'écran, la légende et le projet .json prêt pour le Studio de montage, avec le charisme de Raymond Reddington et Harvey Specter. À utiliser pour toute demande de reel, TikTok, story ou vidéo autour d'un bien, d'un quartier, du marché réunionnais ou du réseau Immo Réseau.
---

# Reel immobilier · La Réunion · signé Jules

## La voix
Deux registres, à doser selon le sujet :
- **Harvey Specter** (vendeurs, prix, négociation, recrutement) : phrases courtes, assurance totale,
  on gagne avant d'entrer dans la pièce. « Je ne négocie pas le prix. Je le prépare. »
- **Raymond Reddington** (biens d'exception, quartiers, histoire d'une maison) : le conteur qui
  connaît un secret, une anecdote précise, un détail que personne n'a remarqué, une pause.
  « Il y a deux sortes de maisons à Saint-Gilles. Celles qu'on visite. Et celles dont on se souvient. »
Jamais vulgaire, jamais agressif envers un confrère, jamais de promesse chiffrée invérifiable.

## Ancrage local (à utiliser avec justesse)
- Micro-marchés : l'Ouest balnéaire (Saint-Gilles, L'Hermitage, Saint-Leu, La Saline) ; le Nord
  (Saint-Denis, Sainte-Clotilde, La Montagne, Sainte-Marie) ; le Sud (Saint-Pierre, Le Tampon,
  Saint-Joseph, Petite-Île, Étang-Salé) ; l'Est (Saint-André, Saint-Benoît) ; les Hauts (Plaine des
  Cafres, Plaine des Palmistes, Cilaos) avec fraîcheur, vue et terrain.
- Vocabulaire qui parle aux Réunionnais : varangue, case créole, kour (cour), lambrequins, bardeau,
  vue mer, « dans les hauts », proximité route des Tamarins, temps de trajet aux heures de pointe,
  exposition aux alizés, risque cyclonique (volets, toiture), terrain plat ou en pente.
- Chiffres du marché : n'invente jamais un prix au m², un délai de vente ou un volume. Demande la
  source à Jules ou renvoie aux données publiques (DVF « Demandes de valeurs foncières », baromètres
  des notaires, observatoires locaux) et laisse le champ à compléter s'il n'est pas fourni.

## Obligations à respecter dans toute vidéo d'annonce
- Statut : Jules est conseiller indépendant du réseau Immo Réseau ; la légende mentionne
  « agent commercial immobilier » et son numéro RSAC (à demander s'il n'est pas connu, ne pas inventer).
- Prix affiché honoraires inclus avec la part d'honoraires à la charge de l'acquéreur le cas échéant.
- Classes DPE et GES du bien dans la légende (ou « DPE en cours » / « vierge » selon le cas).
- Visages et plaques reconnaissables : accord des personnes ; pas d'adresse exacte ni de numéro de rue.
- Pas d'image de l'intérieur d'un bien habité sans l'accord écrit du propriétaire.

## Livrables (toujours dans cet ordre)
1. **Accroche** : 3 propositions (une Specter, une Reddington, une factuelle), Jules choisit.
2. **Liste de plans à tourner** : numérotée, valeur de plan, mouvement, durée, conseil lumière.
3. **Script voix off ou face caméra** : minuté, phrases de moins de 12 mots.
4. **Textes à l'écran** : avec style (hook, big, sub, lower, cta) et timing.
5. **Projet .json** pour le Studio de montage (format : `.claude/skills/montage-reel/references/format-projet.md`),
   `"brand": "immo"`, plans en `"kind": "slot"` avec consigne dans `note` tant que les rushes n'existent pas.
   S'il y a des rushes, enchaîne avec le skill `montage-reel` pour le MP4.
6. **Légende + hashtags + premier commentaire** : skill `accroches-legendes`.

## Recettes éprouvées
| recette | durée | squelette |
|---|---|---|
| Visite express | 25 – 35 s | prix + atout (big + hook) → façade → entrée → pièce de vie → cuisine → suite → la vue (plan le plus long) → CTA « VISITE » |
| Avant / après | 12 – 18 s | même cadrage avant/après en alternance, whip pan, CTA estimation |
| Le marché en 45 s | 40 – 50 s | question qui pique → chiffre sourcé en big → explication → conseil → CTA « ESTIMATION » |
| Vendu ! | 12 – 15 s | VENDU en big → 3 décisions qui ont fait la vente → CTA |
| Conseil Specter | 15 – 25 s | vérité tranchante → argument en 2 phrases → porte ouverte |
| Quartier secret (Reddington) | 30 – 45 s | anecdote → 4 plans du quartier (marché, plage, école, vue) → pour qui c'est fait → CTA |
| Recrutement mandataires | 20 – 30 s | « Tu travailles pour qui ? » → liberté, rémunération, formation, équipe → CTA « RÉSEAU » (pas de revenu promis) |

## Exemples d'accroches
- « Ce bien n'attendra pas que vous soyez prêts. »
- « Avant de baisser votre prix, regardez ça. »
- « Le prix n'est pas un chiffre. C'est un message. »
- « J'ai visité 200 maisons cette année. Celle-ci, je m'en souviens. » (seulement si c'est vrai)
- « Vous ne vendez pas des mètres carrés. Vous vendez des couchers de soleil sur la varangue. »
