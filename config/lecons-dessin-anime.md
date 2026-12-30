# Leçons du format dessin animé

Journal tenu par la boucle (pipeline/BOUCLE.md, « Améliorer à chaque vidéo » et « Point hebdomadaire »). Une entrée datée par vidéo longue et par point du mercredi.

## 22/12/2026 : essai de 50 s puis vidéo 16 (cinéma)

- Essai (videos/proto-cartoon) montré à aurelien : « fais la version améliorée et améliore encore à chaque vidéo ».
- Améliorations de la vidéo 16 par rapport à l'essai : Maya et Sam deviennent les personnages récurrents de la chaîne ; plans de 6 s au plus (recoupés automatiquement en plans plus serrés) ; transitions glissées avec whoosh ; bulles qui apparaissent mot à mot ; 5 cartes dessinées (calcul, barres, chiffre, duel, étapes) au lieu de 2 ; coup de zoom et coupure de musique sur les révélations ; écran de fin dessiné ; miniature dessinée avec titre et étiquettes fléchées.
- Mesure : part regardée, rétention à 30 s et 1 min, vues/jour à J+7, contre Hershey (3 %), Kroger (1 %), Children's Place et retours.

## 23/12/2026 : point hebdomadaire (mercredi)

- Aucune vidéo en dessin animé n'est encore publiée : la 16 (AMC, kUKm9KjAyU4) sort le vendredi 01/01/2027 à 15 h UTC. Rien à comparer.
- Témoins à photos au 23/12 : Hershey 9 vues (3 %), Kroger 3 vues (1 %), Children's Place 11 vues en 4 jours (8 %, 0:39 vue en moyenne), retours (sortie le 25/12).
- Premier vrai point le mercredi 06/01/2027 (AMC à J+5) ; recommandation sur une chaîne dédiée seulement après 2 vidéos.

## 24/12/2026 : vidéo 17 (Noël) refaite après le retour d'aurelien

- Retour d'aurelien après avoir regardé une vidéo animée : trop terne, « on s'endort un peu en écoutant », « juste des infos les unes après les autres », animations réutilisées (« impression de déjà-vu »). Il veut des bonshommes (stickman), des couleurs vives, une voix énergique, une histoire dont on veut la suite, les infos en bonus.
- Dissection du 24/12 (The Infographics Show : Adobe 2,6 M, HP 1,5 M ; Casually Explained 3 M) : plans de 2,5 s, les personnages parlent en bulles, un méchant ou un enjeu clair dès la 1re phrase, une transition différente à chaque changement de chapitre, métaphores visuelles (barreaux de prison, cornes de diable), peu de chiffres et en très grand.
- Changements de la v3 : style bonshommes vifs (config/cartoon.json), voix Gemini TTS réglée en conteur (config/voice.json), récit qui suit « le film numéro 34 » avec une relance à chaque fin de chapitre, 1 317 mots dont bien moins de chiffres, 97 scènes toutes différentes (46 animées), 26 bulles de dialogue, 4 transitions qui alternent, cartes sur fond bleu vif, 4,8 s par visuel (contre 5,7).
- Mesure : part regardée à 30 s et 1 min et durée moyenne de la vidéo 17 à J+7 contre la vidéo 16 (AMC, ancien style, 01/01) ; si aurelien trouve encore que « ça endort », raccourcir encore les plans vers 3 s.

## 26/12/2026 : revue du samedi (pas de vidéo longue produite)

- Noël (17, bonshommes) sortie le 25/12 à 20 h UTC : 2 vues à J+0, rien à juger. Mesure prévue au point du 06/01.
- AMC (16, ancien style, 01/01) : `check_cartoon.py` échoue (21 illustrations réutilisées 2 à 5 fois, 5,8 s par visuel, 0 bulle, 6 chapitres sans relance). Défaut net à plus de 48 h, mais la refaire coûte ≈ 20 € sur un mois de décembre proche du plafond de 80 €. Décision demandée à aurelien (garder, refaire maintenant, ou décaler au 08/01 et refaire en janvier). Sans réponse, elle sort comme prévue et sert de témoin ancien style contre Noël.
- Shorts de Noël (27, 28, 29/12) et d'AMC (3, 4, 5/01) : extraits de vidéos animées, titres ≤ 60 caractères, revue, rien à changer.

## 29/12/2026 : AMC refaite en bonshommes (décision d'aurelien)

- aurelien a répondu le 29/12 : « Refait la vidéo dans ce cas ». La refonte d'AMC (videos/16-cinema) en bonshommes est EN COURS dans le fil « The Cost Curve : production automatique » du 26/12, pour la même sortie (01/01 20 h UTC) et ses 3 Shorts (3-5/01).
- **Boucle du 30/12 : ne pas toucher AMC ni ses Shorts** (pas de revue, pas de reschedule, pas de nouvelle génération sur videos/16-cinema). L'ancienne version reste programmée tant que la nouvelle n'est pas envoyée.
- 29/12 (règle d'aurelien « créer au dernier passage ») : les 3 Shorts AMC (3, 4, 5/01) seront créés au passage du **samedi 02/01** à partir de la nouvelle version (passages pré-choisis dans `videos/16-cinema/shorts/<n>/short.json`, à revoir ce jour-là ; avec la nouvelle règle, seuls dim. 3 et lun. 4/01 ont un Short). Les anciens Shorts AMC sont retirés du planning à l'envoi de la nouvelle version.
- 29/12 : AMC v3 en bonshommes envoyée : PDfIvQjlD1k (01/01/2027 20 h UTC, 10 min 56). 106 scènes uniques, 59 plans animés, 21 bulles, voix Gemini (Puck, conteur). L'ancienne uZ3JZM6vTYM et ses Shorts 0tZJ2oqe3bg, 8ZprcE4R5Nc, v8YYwvyyvK0 sont privés sans date. Pièges du jour : jeton Google expiré après ≈ 2 h de génération (401 sur Veo et images, relancer les manquantes) ; Gemini TTS très lent (nouvel essai ajouté dans synthesize.py) ; le champ `duration` de timeline.json sous-estime la durée réelle (narration 10 min 43 contre 569 s), donc check_cartoon sous-estime le temps par visuel (réel ≈ 5,4 s) : viser ≈ 130 visuels pour 10 min.

## 30/12/2026 : point hebdomadaire (mercredi) et AMC complétée

- **Point dessin animé contre ancien format** : Noël (17, bonshommes) à J+4 : 112 vues (28/jour), 59 % regardé, 5:59 vues en moyenne, source n° 1 les suggestions (56 %). Les 4 dernières longues à photos : Hershey 11 vues (3 %), Kroger 3 (1 %), Children's Place 11 (9 %), retours jamais publiée. Les gens regardent beaucoup mieux ET YouTube montre la vidéo. Recommandation : continuer sur cette chaîne ; pas de chaîne dédiée à envisager tant que ça dure. À confirmer avec AMC (01/01) au point du 06/01.
- **AMC (16)** : `check_cartoon.py` signalait 5,5 s de narration par visuel (règle : 5 s au plus). 13 scènes ajoutées sur les plans les plus longs (12 s au plus avant, 8,3 s maintenant), 4,9 s par visuel, 72 plans animés, 24 bulles. Voix reprise du rendu du 29/12 (nouvelle entrée `reuse_voice` de produce-video.yml) : pas de nouvelle prise, même script. Coût ≈ 4 $.
- Leçon outil : produce-video peut reprendre la voix d'un run de moins de 3 jours quand seul l'image change ; à utiliser pour toute correction visuelle.
