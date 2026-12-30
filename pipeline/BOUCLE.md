# Production automatique continue (« la boucle »)

Mise en place le 23/11/2026 à la demande d'aurelien : chaque vidéo longue publiée déclenche, le lendemain, la production de la suivante et de ses Shorts, indéfiniment, jusqu'à ce qu'il l'arrête.

## Fonctionnement

- Une **tâche programmée Claude** (« The Cost Curve : production automatique ») se lance **chaque mercredi et chaque samedi à 9 h 23 UTC** (10 h 23 à Paris). Chaque lancement ouvre une session neuve sur ce dépôt. Depuis le 29/12/2026, la vidéo longue de la semaine (vendredi 20 h UTC, 21 h à Paris) est produite le mercredi même, et chaque Short au dernier passage avant sa sortie (« Créer au dernier passage », plus bas).
- La session lit ce fichier et suit la procédure ci-dessous. Si une vidéo longue est déjà programmée dans le futur, elle n'en produit pas une deuxième (une seule vidéo d'avance, recalage automatique après une panne), mais elle **revoit** celle qui est programmée, et les Shorts programmés, avec ce qu'elle vient d'apprendre (étape 7 quater, demande d'aurelien du 23/12/2026). Rien de ce qui est programmé n'est figé.
- Branche de production : `claude/project-thread-t3c48c` (celle de `config/boucle.json`). Toutes les productions y sont commitées et les workflows y tournent, pour que `config/calendar.json` reste à jour d'une production à l'autre.

## Arrêter la boucle

Au choix :
1. Dire à Claude « arrête la production automatique » (il désactive ou supprime la tâche programmée).
2. Mettre `"active": false` dans `config/boucle.json` sur la branche de production : la tâche continue de se lancer mais s'arrête aussitôt sans rien produire.
3. Supprimer la tâche dans claude.ai (Code > tâches programmées).

Une vidéo déjà envoyée reste programmée : pour l'empêcher de sortir, la repasser en privé sans date dans YouTube Studio.

## Procédure de chaque lancement

**Créer au dernier passage, jamais avant (règle permanente d'aurelien du 29/12/2026)** : « tu ne crées pas les vidéos qui sortent après une boucle avant que la boucle ne soit passée, pour être sûr de les créer de la bonne manière dès la première création ». Une vidéo ou un Short n'est créé qu'au **dernier passage avant sa sortie**, après la veille, le bilan et les leçons de ce passage. Aucune avance au-delà. Concrètement (heures UTC, `schedule.py` exige 24 h entre l'envoi et la sortie) :
- **Mercredi** : la vidéo longue du **vendredi de la même semaine** (20 h UTC) + les Shorts du **jeudi, vendredi et samedi** (17 h UTC).
- **Samedi** : **pas de vidéo longue** ; les Shorts du **dimanche et du lundi** (17 h UTC). Mardi et mercredi : pas de Short (le seul passage possible serait trop tôt).
- Si le passage du mercredi a échoué, le samedi ne rattrape pas la longue (le vendredi est passé) : le mercredi suivant la fait.
- **Exception datée : fin des crédits Google gratuits** (aurelien, 29/12/2026 : « juste avant la fin des crédits gratuits, crée-en quelques-unes pour que ça coûte moins cher à modifier ou refaire quand ça passera payant » ; puis « j'ai passé le plafond à 300 pour faire le max de vidéos possible juste avant la fin des crédits gratuits, ensuite je le redescendrai »). Fin de l'essai : 19/10/2026 + 90 jours = **dimanche 17/01/2027** (à vérifier dans la console Google Cloud, Facturation ; si les crédits restants y sont lisibles, les noter). **Objectif : le maximum de vidéos longues d'avance que les crédits gratuits restants permettent** (≈ 200 € au 29/12 avant AMC, estimation ; ≈ 20-25 € par vidéo de 10 min ; ordre de grandeur 7-8 vidéos après celles des 08 et 15/01), plafond Vertex à 300 €/mois pendant cette période (à redescendre ensuite, c'est aurelien qui le fait), à partir de la vidéo du 22/01. **Étalement du 13 au 16/01** : seul ce qui coûte se fait avant la fin des crédits (illustrations, plans animés Veo, voix) ; le rendu et la musique (GitHub Actions, gratuits) peuvent attendre le dernier passage avant chaque sortie. `cartoon-proto.yml` traite une vidéo à la fois (≈ 3-4 h pour 100 images et 50 plans) et un dispatch en attente remplace l'autre : pousser le `cartoon.json` + `motion.json` de la vidéo suivante seulement quand la précédente a commité. Le passage du **mercredi 13/01** choisit tous les sujets, écrit tous les scripts et `cartoon.json`/`motion.json`, lance la première génération et enchaîne tant que la session tourne ; il crée ensuite deux tâches ponctuelles (create_trigger avec run_once_at, même dépôt et même branche) le **jeudi 14 et le vendredi 15/01 à 9 h 23 UTC** pour continuer la file, et le passage du **samedi 16/01** finit (voix comprises) et arrête toute génération avant le 17/01. **Sujets qui ne se périment pas** pendant 2 à 3 mois : modèles d'affaires et coûts cachés de marques du quotidien (pas d'actualité de la semaine, pas de résultats trimestriels qui seront dépassés ; les chiffres datés sont présentés avec leur année). Ce sont des bases : chacune est corrigée au dernier passage avant sa sortie avec les améliorations du moment, en ne régénérant que ce qui change (scènes, plans, voix). Garder durablement tout ce qui a coûté : illustrations et plans dans `videos/<v>/illus` et `anim` (commités), et la voix commitée dans le dépôt (les artefacts GitHub expirent à 30 jours). Elles restent privées sans date (`publish_at` = none) jusqu'à ce dernier passage. Tant qu'il en reste une non publiée, le mercredi ne crée pas de nouvelle longue : il corrige celle qui sort ce vendredi et la programme. **Une fois toutes publiées, la règle normale reprend** (création au dernier passage avant la sortie, aurelien, 29/12/2026 : « les suivantes reprendront comme maintenant pour avoir toutes les améliorations dès la première création »).
- Refaire une vidéo déjà programmée devient l'exception (étape 7 quater bis : une vidéo envoyée avant cette règle, ou une amélioration décidée entre deux passages).

**Depuis le 02/12/2026 (plan de visibilité validé par aurelien)** : 1 vidéo longue par semaine (vendredi 20 h UTC, 21 h à Paris, depuis le 23/12/2026), 5 Shorts originaux par semaine, plus de Shorts extraits. Étude complète : /mnt/project-files/etude-visibilite/etude-visibilite.html. Les règles de ce fichier priment sur le skill `produire-video-youtube` quand elles diffèrent.

1. `git fetch origin <branche>` puis travailler sur cette branche (worktree si besoin) ; pousser uniquement sur elle.
2. Garde-fous, dans l'ordre ; si l'un bloque, s'arrêter et le dire dans le compte rendu :
   - `config/boucle.json` : `active` doit valoir `true`.
   - Dans `analytics/stats.json` (étape 3), une vidéo avec `rejection`, `failure`, `upload_status` = rejected/failed, `age_restricted` ou `region_restriction` compte comme un signal négatif ci-dessous.
   - Un échec d'envoi, une réclamation Content ID, un avertissement, une monétisation limitée ou un refus YPP signalé dans le dépôt ou la mémoire du projet : mettre `active` à `false`, ne rien envoyer, prévenir aurelien (retour à la validation manuelle, checklist de conformité).
3. **Statistiques** : lancer le workflow `stats.yml` (lecture seule) sur la branche de production et lire `analytics/stats.json` (vues de chaque vidéo ; impressions, CTR, rétention et sources de trafic quand le jeton a le droit `yt-analytics.readonly`). S'en servir pour les étapes 4 à 6 : refaire ce qui marche, abandonner ce qui ne marche pas.
3 ter. **Veille « ce qui cartonne »** (section « Veille », demande d'aurelien du 21/12/2026) : lancer `veille.yml`, lire `analytics/veille.md` et regarder les planches `analytics/veille-miniatures.jpg` et `analytics/veille-shorts.jpg`, faire 3 à 5 recherches web, puis mettre à jour `config/veille.md` et en tirer ce que la production du jour change.
3 ter bis. **Constats appliqués ?** (demande d'aurelien du 23/12/2026) : relire le tableau « Constats de l'étude : appliqués ou non » de `config/veille.md`, y ajouter les nouveaux constats du jour, appliquer tout de suite ceux qui sont faciles à défaire et ne coûtent rien de plus, et pour les autres écrire pourquoi. Le compte rendu liste les constats non appliqués et la raison.
3 bis. **Apprendre** (section « Apprendre de chaque vidéo ») : lire `analytics/bilan.md`, mettre à jour `config/lecons.md`, et décider ce que la prochaine vidéo change.
3 quater. **Le mercredi : point hebdomadaire dessin animé contre ancien format** (section du même nom), dans le compte rendu.
4. **Réemballage : arrêté le 12/12/2026.** Preuve : les 5 longues réemballées le 02/12 et les 18 vidéos réemballées le 05/12 n'ont gagné aucune vue à J+7 (config/lecons.md). Ne plus réemballer ; `repackage.yml` reste disponible pour corriger un titre fautif.
5. **Vidéo longue** : **seulement le mercredi**, pour le vendredi de la même semaine (règle « créer au dernier passage »), et seulement si aucune entrée `kind: long` de `config/calendar.json` n'a déjà de `publish_at` ce vendredi-là (sinon elle est revue à l'étape 7 quater). Le samedi : jamais de vidéo longue. Au plus 1 par semaine. Toujours en dessin animé : une vidéo longue non animée ne doit plus être au planning (aurelien, 23/12/2026).
   - Choisir le sujet par l'emballage (section « Emballage d'abord »). `config/sujets.md` est une réserve d'idées, pas un ordre imposé.
   - **Format dessin animé** (section « Format dessin animé », depuis le 22/12/2026) : produire de bout en bout avec le skill `produire-video-youtube` en remplaçant photos et médias par les illustrations, et en appliquant les sections « Emballage d'abord », « Script », « Montage et son », « Habillage » et « Améliorer à chaque vidéo ». Envoi en privé avec `publish_at` = `auto` (vendredi suivant 20 h UTC, 21 h à Paris).
   - **Pas de Short extrait.** Exception : un passage qui tient seul avec une accroche « chiffre choc » ; il compte alors comme l'un des Shorts de l'étape 6.
6. **Shorts : extraits des vidéos animées** (demande d'aurelien du 23/12/2026 : « pour les Shorts utilise des extraits marquants de la vidéo, comme ça pas besoin de régénérer et donc pas de supplément budgétaire »). Plus de Shorts originaux en photos. 3 le mercredi (jeudi, vendredi, samedi), 2 le samedi (dimanche, lundi), soit 5 par semaine, `publish_at` = `auto` (un par jour, 17 h UTC ; vérifier que la date choisie tombe avant le passage suivant, sinon ne pas le faire), tirés des moments les plus forts des vidéos longues animées (déjà sorties ou programmées) : chiffre choc, révélation, réplique drôle. Réutiliser seulement les plans, la voix et la musique existants : **aucune nouvelle image, aucun nouveau plan animé, aucune nouvelle voix payante**. Ne jamais créer un Short qui sort après le passage suivant (règle « créer au dernier passage ») ; un jour déjà pris par un Short programmé est sauté. Formule : section « Shorts ».
7. Commiter les IDs YouTube (les workflows le font) et cocher les sujets dans `config/sujets.md`.
7 bis. **Entretien de la chaîne** (section plus bas) : ajouter chaque nouvelle vidéo dans la bonne playlist de `config/playlists.json` (le push lance `channel.yml`), lire `analytics/comments.json` et répondre aux commentaires sans réponse dans `config/replies.json`.
7 ter. **Validation proposée, jamais bloquante** (demande d'aurelien du 22/12/2026 : « si je ne te donne pas de validation pour la vidéo, lance-la quand même, mais propose-moi la validation quand même ») : chaque vidéo longue est envoyée en privé et programmée comme d'habitude (`publish_at` = auto). Le compte rendu la propose à aurelien pour avis, avec le lien privé, l'aperçu, la miniature, la date et l'heure de sortie (heure de Paris), et une phrase du type « Dis-moi avant <date> si tu veux changer quelque chose, sinon elle sort comme prévu ». Sans réponse, elle sort à la date prévue. S'il demande un changement avant la sortie, le faire (nouveau rendu et nouvel envoi, ou titre et miniature via `repackage.yml`) ; s'il dit de ne pas la publier, la repasser en privé sans date (`publish_at` = none).
7 quater. **Revoir les vidéos qui suivent, juste après le passage** (demande d'aurelien du 23/12/2026 : « je veux que la boucle qui tourne change les vidéos qui suivent juste après avoir tourné »). Pour chaque vidéo longue et chaque Short encore privé avec un `publish_at` futur dans `config/calendar.json`, relire titre, miniature, description, script et format à la lumière de ce que ce passage a appris (étapes 3 à 3 quater, `config/lecons.md`, `config/lecons-dessin-anime.md`, veille), puis :
   - **Format** : une vidéo longue qui n'est pas en dessin animé (`style` absent de `metadata.json`) est retirée du planning (privée sans date, rien n'est supprimé), ainsi que les Shorts qui renvoient vers elle ; la place est reprise par une vidéo animée à l'étape 5 (au lancement suivant si celui-ci n'a plus le temps).
   - **Titre, miniature, description** : si une leçon ou la veille les rend meilleurs, les changer via `repackage.json` (`repackage.yml`, la vidéo reste privée et garde sa date). Une fois par vidéo avant sa sortie, en plus du correctif possible après.
   - **Contenu** (script, plans, animation, son) : si le défaut est net (leçon prouvée, erreur, point faible déjà corrigé dans le format) et que la sortie est à plus de 48 h, refaire le rendu, envoyer la nouvelle version avec la même date, puis retirer l'ancienne (privée sans date). Si le script n'a pas changé (seulement des scènes, plans ou cartes), reprendre la voix du dernier rendu : `produce-video.yml` avec `reuse_voice` = id du run « Produire une vidéo » de moins de 3 jours (30/12/2026, AMC). Sinon noter le défaut dans `config/lecons-dessin-anime.md` pour la vidéo suivante.
   - **Date** : avancer, reculer ou retirer une vidéo du planning via `config/reschedule.json` (`{"items": [{"folder": …, "publish_at": "<date ISO>" ou "none"}]}` ; le push lance `reschedule.yml`, qui vérifie et met à jour le calendrier). Ne jamais toucher une vidéo déjà publique.
   - Shorts : même revue (titre, passage choisi, date) ; un Short qui n'est pas un extrait d'une vidéo animée est retiré du planning.
   - Le compte rendu dit, vidéo par vidéo, ce qui a été changé et pourquoi, ou « revue, rien à changer ».
7 quater bis. **Les améliorations s'appliquent d'office à tout ce qui est programmé** (règle permanente d'aurelien du 29/12/2026 : « il faut que tu prennes en compte les améliorations tout le temps », AMC « était censée déjà avoir été refaite, tout comme les améliorations décidées à chaque boucle »). Dès qu'une amélioration est décidée (retour d'aurelien, leçon, veille, nouveau contrôle), elle vaut aussi pour les vidéos et Shorts déjà programmés et encore privés : une vidéo qui échoue au contrôle du format actuel (`check_cartoon.py`, section « Contrôle à chaque passage ») est **refaite sans demander**, dans le même passage, puis envoyée à la même date à la place de l'ancienne (ses Shorts aussi). Ne jamais poser de carte pour demander s'il faut refaire. Seules limites : le plafond Vertex (120 €/mois depuis le 29/12/2026, dépense brute) et le délai (sortie à moins de ~30 h) ; si l'une empêche la refonte, le dire tout de suite à aurelien dans le compte rendu, avec ce qui a pu être corrigé quand même (titre, miniature, date).
7 quinquies. **Contrôle « est-ce qu'on s'endort ? »** (demande d'aurelien du 24/12/2026, après avoir regardé une vidéo animée : « ajoute à checker dans la boucle »). À chaque passage, pour chaque vidéo longue animée encore privée et programmée ET pour la vidéo produite ce jour, vérifier un par un les points de la section « Contrôle à chaque passage » plus bas, lancer `python3 pipeline/check_cartoon.py videos/<v>` (il échoue si une scène ou un plan animé sert deux fois, si les plans sont trop longs ou si un chapitre ne finit pas sur une relance), et comparer avec 2 vidéos stickman très vues disséquées ce jour (`dissect-video.yml`) pour trouver les défauts **qu'aurelien n'a pas cités** (il l'a demandé : « et peut-être d'autres choses que j'ai pas vu »). Un défaut net à plus de 48 h de la sortie est corrigé tout de suite (étape 7 quater, Contenu) ; sinon il est noté dans `config/lecons-dessin-anime.md`. Le compte rendu liste chaque point : OK, corrigé, ou pas encore et pourquoi.
8. Compte rendu final court : le point hebdomadaire le mercredi, l'amélioration apportée au dessin animé, titres, dates de sortie (heure de Paris), liens YouTube, miniature retenue, réemballages faits, 3 chiffres de la semaine (vues totales, meilleure vidéo, part regardée médiane), la leçon apprise, l'expérience lancée et ce que la veille a fait changer (avec l'exemple dont on s'est inspiré).

## Veille : prendre exemple sur ce qui fait des millions de vues (depuis le 21/12/2026)

Demande d'aurelien : « adapte la chaîne au fur et à mesure avec ce qui fonctionne sur YouTube, renseigne-toi à chaque boucle sur ce qui fait des millions de vues et prends exemple ». Nos propres chiffres (section « Apprendre ») disent ce qui marche chez nous ; la veille dit ce qui marche chez les autres, à une échelle où les chiffres sont fiables.

À chaque lancement, après `stats.yml` :
1. Lancer `veille.yml` (lecture seule, ~1 500 unités de quota) sur la branche de production et attendre le commit. Il écrit `analytics/veille.md` : outliers des chaînes de référence (vidéo à 1,5x et plus la médiane de sa chaîne, le meilleur signal de ce qui plaît au-delà du public habituel), vidéos longues et Shorts les plus vus du mois aux États-Unis, repères chiffrés sur les titres, et deux planches de miniatures.
2. Lire les planches (outil Read sur les .jpg) et les tableaux. Compléter par 3 à 5 recherches web : actualité de la semaine sur les marques du quotidien américain, et ce qu'on dit des formats qui montent (Shorts, durées, accroches).
2 bis. **Disséquer l'écriture** de 3 à 4 vidéos de la veille (les plus gros multiples, dont au moins 1 Short) : WebFetch sur `https://youtubetotranscript.com/transcript?v=<id>` (YouTube bloque le téléchargement depuis GitHub Actions et le conteneur) avec la consigne « analyse sans recopier, citations de 12 mots au plus : première phrase, ce que font les 3 premières, délai avant la question centrale ; qui parle et emploi de you/I/we ; longueur des phrases et rythme ; ton, humour, registre, tournures récurrentes ; façon d'amener les chiffres ; structure, transitions, boucles ouvertes ; fin et appel à l'action ». Si le site ne répond pas, essayer une autre vidéo, puis passer. Compléter la section « Comment elles sont écrites » de `config/veille.md` quand un procédé nouveau revient sur au moins 2 vidéos.
2 ter. **Disséquer l'image et le son** de 2 nouvelles vidéos (le plus gros outlier long de la veille pas encore disséqué, et 1 Short) : lancer `dissect-video.yml` avec `ids` = leurs IDs YouTube (Gemini sur Vertex AI lit la vidéo publique : ouverture à 5 images/s plan par plan, vidéo entière à 1 image/s ; quelques centimes par vidéo, plafond Vertex 5 €). Lire `analytics/dissection/<id>.md` (attention : Gemini invente des bruitages et prend toute voix pour humaine ; ne retenir du son que ce qui revient sur plusieurs vidéos) et compléter « Comment elles sont montées et sonorisées » de `config/veille.md`. Une fois par mois, disséquer aussi notre dernière vidéo longue avec la même grille pour mesurer l'écart.
3. Écrire dans `config/veille.md` une entrée datée : 3 à 6 constats concrets (sujet, angle, structure de titre, miniature, durée, rythme des Shorts), chacun avec ses exemples chiffrés (titre, chaîne, vues, multiple), et ce que la boucle en fait aujourd'hui.
4. Appliquer à la production du jour :
   - **Sujet et angle** : préférer un sujet de la même famille qu'un outlier récent (même catégorie de marque, même tension), traité sous un angle et avec des faits à nous. Un sujet qui vient de cartonner chez une grosse chaîne est pris si notre angle est différent (autre chiffre, autre question) ; jamais le même angle.
   - **Titre** : reprendre la **structure** qui marche (ex. « [Marque] Has 90% Margins. Most Still Go Broke. », « Why [habitude] Suddenly Disappeared »), avec nos mots. Au moins 3 des 10 titres candidats de `titres.md` suivent une structure vue dans la veille, en notant laquelle.
   - **Miniature** : comparer la nôtre, réduite, à la planche ; corriger ce qui la rend moins lisible ou moins intrigante (taille de l'objet, contraste, nombre de mots).
   - **Durée et format** : si la veille montre durablement autre chose que nos règles (durée, rythme), le tester comme variable de la vidéo (`experience.json`, une seule à la fois) avant d'en faire une règle.
5. Quand un constat de veille se vérifie sur nos propres vidéos (section « Apprendre »), le passer dans `config/lecons.md` et modifier la règle concernée de ce fichier, avec la date et la preuve.
6. Tous les mois environ : retirer de `config/veille.json` une chaîne qui ne publie plus, ajouter une chaîne qui revient souvent dans les recherches (push de `config/veille.json` = nouvelle veille).

Limites : s'inspirer n'est pas copier. Jamais de titre repris mot pour mot, de script paraphrasé, d'extrait, de miniature ou d'image d'une autre chaîne (règle YouTube sur le contenu réutilisé et inauthentique, checklist de conformité). Les règles de conformité et de la charte passent avant ce qui fait des vues (pas de sensationnalisme faux, pas d'accusation non sourcée, pas de politique partisane).

## Contrôle à chaque passage (retour d'aurelien du 24/12/2026)

Ses mots : « il faudrait que ce soit des stickman, des couleurs moins ternes, que ça parle plus énergiquement, on s'endort un peu en écoutant, que ça raconte une histoire dont on veut savoir la suite, là c'est juste des infos pas très intéressantes les unes après les autres » ; « tu réutilises des animations plusieurs fois, on a une impression de déjà-vu » ; « enlever pas mal d'infos et se concentrer sur l'histoire, que les infos soient du bonus dans l'histoire » ; « prends vraiment exemple sur les vidéos stickman les plus connues, même hors de notre domaine ». Références disséquées le 24/12 : The Infographics Show (Adobe 2,6 M, HP 1,5 M), Casually Explained (3 M) ; `analytics/dissection/`.

1. **Bonshommes (stickman) en couleurs vives** : style de `config/cartoon.json` (têtes rondes blanches très expressives, membres en traits noirs épais, un ou deux signes distinctifs, décors plats aux couleurs saturées, un gag visuel par image). Regarder la planche de chaque vidéo : rien de terne, rien de beige.
2. **Voix énergique** : Gemini TTS réglé par consigne de conteur (`config/voice.json`). Écouter le début du rendu ; si la voix redevient plate ou change d'un paragraphe à l'autre, corriger la consigne ou la voix.
3. **Une histoire, pas une liste** : un fil qu'on suit (un objet, un personnage, « le film numéro 34 ») avec un enjeu posé dans les 30 premières secondes et une question ouverte à la fin de CHAQUE chapitre. Les infos sont du bonus dans l'histoire : au plus 1 à 2 chiffres par chapitre, seulement les gros, chacun montré en grand.
4. **Les personnages parlent** : des bulles de dialogue (`say` dans visuals.json : `{"text", "x", "y"}`) sur au moins un plan sur cinq, comme chez les chaînes de référence.
5. **Aucune scène ni plan animé réutilisé dans une même vidéo** (`check_cartoon.py`). Une carte ne réutilise pas d'illustration en médaillon.
6. **Rythme** : un visuel toutes les 3 à 5 s (référence : 2,5 s), jamais plus de 6 s sans changement ; transitions qui alternent (glissement, déchirure, cercle, zoom, chacune avec son bruit : `transition` force un type).
7. **Autres défauts** : comparer à 2 vidéos stickman très vues du moment (dissection) et noter ce qu'elles font que nous ne faisons pas (gags, métaphores visuelles, méchant identifiable, son, miniature).

Coût d'une vidéo de 10 min dans ce format : ≈ 90 à 100 images et ≈ 45 plans animés, ≈ 20 $. Vérifier le plafond Vertex (120 €/mois depuis le 29/12/2026, dépense brute) avant de lancer la génération.

## Format dessin animé (vidéos longues, depuis le 22/12/2026, décision d'aurelien)

aurelien a vu l'essai de 50 s et a dit : « fais la version améliorée et améliore encore à chaque vidéo ». Toutes les vidéos longues sont désormais en dessin animé à personnages (modèle : Economics Decoded, 100 % dessin animé, 1,9 M sur les resorts ; s'inspirer, ne jamais copier). Première vidéo : `videos/16-cinema`, à prendre comme exemple complet.

**Fichiers d'une vidéo** (en plus de script.md, recherche.md, titres.md, metadata.json, experience.json) :
- `metadata.json` : `"style": "cartoon"` (active `CartoonVideo` dans remotion/src/CartoonVideo.tsx : pas de photos Wikimedia, pas de media.json, pas de carte de chapitre ni de HUD) et une ligne de crédits « Illustrations generated with AI for this video ». `contains_synthetic_media` reste `true`.
- `cartoon.json` : `characters` = personnages propres à la vidéo (ex. le gérant, le patron du studio : une phrase de description physique et de vêtements, sans nom de vraie personne), `scenes` = `[{"id", "prompt"}]` (une action claire, cadrage indiqué, pas de texte dans l'image), `thumbnail.prompt` = la scène de la miniature. **Maya et Sam** (config/cartoon.json, planche config/cartoon/stickman-cast.png depuis le 24/12/2026, en bonshommes) sont les personnages récurrents de la chaîne : le couple américain moyen qui vit la situation ; ils apparaissent dans l'ouverture et la fin de chaque vidéo. Ne pas changer leur apparence.
- Le push d'un `cartoon.json` lance `cartoon-proto.yml` (« Dessin animé (illustrations) ») qui génère les images manquantes dans `videos/<v>/illus/` (Gemini image sur Vertex, ≈ 1 image/min à cause du quota, ≈ 0,04 $ l'image) et les commite. Attendre le commit, regarder chaque image (outil Read) et refaire les ratées avec un dispatch `video` + `scenes`. Une image réutilisable d'une vidéo précédente (même décor) peut être copiée au lieu d'être générée.
- **Les personnages bougent** (vérifié le 22/12/2026 sur 13 vidéos, `config/veille.md` : aucune vidéo à plus d'un million n'est faite d'images fixes zoomées ; le dessin animé qui marche anime ses personnages sur 86 % des plans) : `motion.json` = `{"seconds": 4, "clips": [{"id", "prompt"}]}`, une entrée par illustration utilisée en plan, avec un geste simple et lisible (prendre, tendre, marcher, rire, cligner, pointer). Le push lance la même action, qui fait les clips manquants dans `videos/<v>/anim/` (pipeline/cartoon_motion.py, Veo 3.1 Lite, 1080p, muet, ≈ 2 min par clip). Dans `visuals.json`, `"anim": 4` sur le plan de l'illustration. **Depuis le 24/12/2026, chaque illustration ne sert qu'une fois** (aurelien : « impression de déjà-vu »). Regarder 4 images de chaque clip (ffmpeg) et refaire ceux qui déforment les personnages ou inventent des effets ou du texte (dispatch `clips`), sinon retirer `anim` (plan fixe). Veo refuse les images où figurent des enfants (réglage adultes seulement) : pas d'enfants dans les scènes à animer. Coût estimé : ≈ 0,20 à 0,30 $ par clip, ≈ 13 à 19 $ par vidéo.
- `visuals.json` : blocs `scene` (`id`, `caption` 2 à 5 mots en capitales, `move` in/out/left/right/up/punch, `focus` [x, y], `sfx` pop/tick/click/cash/rip/crowd, `source`, `cut`) et cartes dessinées `calc` (lignes + 100 pièces), `bars`, `big`, `compare`, `steps` (avec `side` = illustration en médaillon). Un visuel toutes les 4 à 6 s environ (≈ 12 par minute) ; un plan plus long est recoupé automatiquement. `"cut": true` sur 2 ou 3 révélations : la musique se coupe 1,6 s (pipeline/music_mix.py lit visuals.json) et le whoosh devient grave.
- `thumbnail.json` : `{"variant": "cartoon", "image": "thumb", "words": "2 à 4 MOTS avec un *MOT* en jaune", "labels": [{"text", "x", "y", "tx", "ty"}]}` : la scène de la miniature, un titre qui nomme le secret, 2 étiquettes fléchées vers les objets (coordonnées sur 1280 x 720). Contrôler réduite à 320 x 180.
- Ensuite la chaîne habituelle : `produce-video.yml` (voix, rendu 1440p), contrôle de l'aperçu, `add-music.yml` (piste `horizon` ou `boardroom`, plus claires que `circuit`), `upload-video.yml`.
- Script : **environ 10 min** (≈ 1 300 à 1 500 mots, demande d'aurelien du 23/12/2026 : « passe à 10 minutes ») ; plus de chapitres de vrai contenu sourcé, jamais de remplissage ; ≈ 90 à 100 illustrations toutes différentes et ≈ 45 plans animés (depuis le 24/12/2026) ; mêmes règles d'écriture (section Script) ; « you » et les personnages (« Maya and Sam… ») plutôt que « we ».

**Améliorer à chaque vidéo** (demande d'aurelien) : avant chaque vidéo longue, écrire dans `config/lecons-dessin-anime.md` une entrée datée avec (1) les chiffres de la vidéo dessin animé précédente (part regardée, rétention à 30 s et 1 min, vues/jour, source principale), (2) ce que la dernière dissection (`dissect-video.yml`, section Veille) montre de mieux chez les autres (mouvement, rythme, son, personnages, miniature), (3) **au moins une amélioration concrète** apportée à cette vidéo-ci (dans le code de CartoonVideo.tsx, les prompts, l'écriture ou la miniature) et la mesure qui dira si elle a marché. Une amélioration qui fait baisser les chiffres sur 2 vidéos est retirée.

## Point hebdomadaire : dessin animé contre ancien format (demande d'aurelien du 22/12/2026)

Une fois par semaine (le lancement du mercredi), sans attendre 4 ou 5 vidéos :
- Comparer dans `analytics/stats.json` / `analytics/bilan.md` les vidéos longues en dessin animé (`"style": "cartoon"`) aux 4 dernières longues à photos (Hershey, Kroger, Children's Place, retours) : vues à J+7, vues/jour, part regardée, rétention à 30 s et 1 min, part des vues venues de l'accueil et des suggestions.
- Donner le résultat à aurelien dans le compte rendu (3 à 5 lignes, chiffres à l'appui) avec une recommandation : continuer sur cette chaîne, ou essayer une nouvelle chaîne 100 % dessin animé si les gens regardent bien (part regardée nettement meilleure) mais que YouTube ne montre toujours pas les vidéos (impressions et vues depuis l'accueil qui ne montent pas). Créer une chaîne reste la décision d'aurelien : ne jamais le faire seul.
- Noter le point dans `config/lecons-dessin-anime.md`.

## Emballage d'abord (vidéo longue)

Le titre et la miniature décident des vues ; on les écrit avant le script.
- Chercher l'actualité de la semaine sur une marque que l'Américain moyen connaît (hausse de prix, faillite, fermetures, résultats records, rappel, polémique sourcée). Une actualité de moins de 7 jours passe avant la réserve.
- Écrire au moins 10 titres candidats dans `videos/<v>/titres.md`, puis garder le meilleur selon ces règles :
  - il **affirme un fait surprenant et vérifiable**, avec un chiffre ou un contraste (« Ferrari Makes 69x More Profit Per Car Than Toyota », « Starbucks Pays 13¢ for the Coffee in Your $9 Drink ») ;
  - **une entreprise, un conflit** : pas de « How X Makes Money », « What Really Went Wrong at X », « The Rise and Fall of X » (déjà occupés par Company Man, Modern MBA, How Money Works…) ;
  - 40 à 65 caractères, la marque dans les 3 premiers mots ;
  - vérifier par une recherche web qu'aucune grosse chaîne n'a déjà publié le même angle ; si oui, changer d'angle ou de sujet.
- Si aucun titre ne passe ces règles, prendre un autre sujet.

## Script (vidéo longue)

- Format dessin animé : environ 10 min (≈ 1 300 à 1 500 mots, aurelien, 23/12/2026), voir « Format dessin animé ». Au-delà de 8 min, la vidéo pourra porter des pubs au milieu une fois la chaîne monétisée.
- Les 30 premières secondes : le fait surprenant du titre, l'enjeu pour le spectateur et la promesse de la vidéo. Pas d'introduction de chaîne, pas de contexte historique avant 0:45.
- **Écriture des vidéos qui cartonnent (depuis le 21/12/2026, détail et exemples dans `config/veille.md`, « Comment elles sont écrites »)** :
  - Première phrase : une scène concrète au présent, ou une phrase courte sur la marque suivie d'un « But… », ou une question nue de 4 mots. Jamais un bilan chiffré. Un seul chiffre dans les 15 premières secondes, au service d'un contraste ; question centrale avant 0:45, en une phrase simple.
  - Phrases de 6 à 15 mots ; après 2-3 phrases d'explication, une phrase-choc d'une ligne isolée. Pas de « I » ni de « we » ; « you » pour faire imaginer une scène ou un budget.
  - Ton sec et ironique par la litote, anglais parlé simple ; un mot du métier est toujours suivi de son explication (« In other words, … »).
  - Jamais deux chiffres dans la même phrase ; chaque chiffre a une comparaison et, si possible, sa traduction à l'échelle d'un magasin, d'une famille ou d'un client.
  - Au moins 2 boucles ouvertes avec rappel annoncé (« Keep that in mind. It comes back. ») et une formule-signature répétée qui résume chaque idée (ex. « The cost curve: … »).
  - Fin : retour à la scène du début, verdict en une phrase courte, une question précise aux spectateurs pour les commentaires, puis « watch next ». Appel à l'abonnement au milieu, après un moment fort.
  - Avant d'envoyer la voix : relire les 30 premières secondes à voix haute contre ces règles et les réécrire si elles commencent par un chiffre.
- Une question ouverte relancée à chaque tiers ; chaque section finit sur ce qui pousse à regarder la suivante.
- Plus de mouvement à l'image : photos animées, cartes et graphiques qui bougent ; éviter les plans fixes de plus de 6 s.

## Montage et son (depuis le 22/12/2026, d'après la dissection image + son, détail dans `config/veille.md`)

- **Ouverture = une scène**, pas une donnée : 0:00-0:30 montre un lieu ou une situation où le spectateur se reconnaît (photo ou plan vivant, puis objets et personnes), avec la voix qui l'y met (« You're at… »). Les chiffres viennent dans cette scène.
- **Plus de sommaire ni de logo The Cost Curve dans la première minute** : l'ident de 3 s à 0:34 est supprimé (`config/montage.json`, `"ident": false`, lu par pipeline/synthesize.py ; logo seulement à l'écran de fin). Ne pas écrire de ligne « Ident » ni de sommaire dans le script.
- Texte à l'écran : 2 à 5 mots en capitales qui résument la phrase dite ; source en petit en bas à gauche quand un chiffre apparaît.
- Un calcul clé de la vidéo est montré ligne par ligne (total ÷ quantité = chiffre par client), puis en barres côte à côte.
- Plans de 2,5 à 4 s en moyenne, jamais plus de 6 s sans changement à l'image.
- **Musique** : dans l'ouverture, une musique qui colle à la scène (pas la nappe sombre) ; **coupure nette de la musique 1 s** sur la révélation principale et sur le chiffre le plus dur ; ensuite thème discret, voix devant (≈ -18 dB).
- Bruitages : nous n'avons que des souffles (whoosh) ; des bruitages d'objets (caisse, papier, pop) sont à tester, la dissection les signale chez les autres mais Gemini en invente (non vérifié).
- Ces règles sont la variable « montage » des prochaines vidéos : mesurer la part regardée à 0:30 et à 1:00 à J+7 contre Children's Place.

## Habillage (depuis le 22/12/2026, d'après les vidéos qui cartonnent, détail dans `config/veille.md`)

- **Description** (`metadata.json`) : `summary` commence par la thèse en 1 ou 2 phrases courtes, sans chiffre empilé (ex. « The ticket gets you in. The snack bar pays the rent. » — avec nos mots), puis 2 à 3 phrases de prose qui racontent la vidéo avec la marque et les mots qu'on tape dans la recherche. Sources : garder les principales (8 au plus), pas 30 liens. Viser 2 000 à 3 000 caractères.
- **Hashtags** : champ `hashtags` de `metadata.json`, 3 ou 4 : la marque, le sujet, `#BusinessExplained`, `#TheCostCurve` (ajoutés en dernière ligne par pipeline/description.py).
- **Question de la chaîne** : pour chaque vidéo longue envoyée, ajouter dans `config/replies.json` une entrée `{"video_id": "...", "text": "...", "not_before": "<publish_at>"}` : une question précise sur le vécu du spectateur (« When did you last pay for popcorn at the movies, and how much? »). `channel.yml` la publie au premier lancement après la sortie (épinglage impossible par l'API).
- **Heure de sortie** : à tester comme variable (une vidéo à 20 h UTC au lieu de 15 h), mesurer les vues des premières 48 h.

## Miniatures (vidéos longues, depuis le 02/12/2026)

**Depuis le 22/12/2026 : miniature `cartoon` (section « Format dessin animé ») pour toutes les vidéos longues** ; les règles ci-dessous (lisibilité, couleur franche, 2 à 4 mots qui complètent le titre) restent valables. Nouvelle référence (22/12/2026, Economics Decoded 1,9 M) : la scène elle-même, un titre de 3 mots qui nomme le secret (« THE … TRICK »), 2 ou 3 étiquettes fléchées sur les objets de la scène ; à essayer en variante. Utiliser en priorité les variantes `choc`, `duel` et `fleche` (remotion/src/ThumbnailVariantsPunch.tsx) ; les anciennes compositions sombres or/verre ne sont plus la règle.
- Une couleur franche par vidéo (champ `color` : jaune, rouge, blanc, vert, bleu vif selon la marque), plus de fond bleu nuit uniforme.
- Un objet central très gros (photo du produit ou du lieu, bien éclairée) et un chiffre géant.
- 2 à 4 mots en sans-serif très gras, jamais une phrase ; les mots ne répètent pas le titre, ils le complètent.
- Faire 3 variantes et contrôler chacune réduite à 320 x 180 (`npx remotion still … --scale=0.25`) : le chiffre et les mots doivent rester lisibles. Garder la plus lisible.

## Shorts

Depuis le 23/12/2026 (aurelien), les Shorts sont des **extraits marquants des vidéos longues animées**, sans nouvelle génération payante. Les Shorts en photos encore programmés ont été retirés du planning (privés sans date, rien n'est supprimé).
- **Outil** : dossier `videos/<v>/shorts/<n>/` avec `short.json` (`{"from": "c3p2", "to": "c3p3", "hook": "Accroche avec *mot surligné*"}` : segments de narration inclus, voir `build/timeline.json`) et `metadata.json` (title, sentence, source, tags, comme les anciens Shorts extraits). Pousser, puis lancer `cartoon-short.yml` (inputs `short` et `run_id` = le run « Ajouter la musique » de la vidéo longue, dont l'artefact `video-finale` est gardé 30 jours), puis `upload-short.yml` avec le même dossier (`publish_at` = auto : J+2 de la vidéo longue au plus tôt, un Short par jour). **Envoyer les Shorts un par un, en attendant la fin de chaque envoi** : deux envois simultanés prennent le même jour (vu le 23/12) ; si c'est arrivé, déplacer l'un via `config/reschedule.json`. Le montage vertical reprend le passage tel quel (image, voix, musique) : accroche en haut, passage 16:9 au milieu, sous-titres de la vidéo en gros, « Full video on the channel » en bas. Passé 30 jours, l'artefact a disparu : prendre une vidéo plus récente.
- Choisir un passage de 25 à 45 s qui tient seul : il commence sur le chiffre ou la question, il finit sur la révélation. Le titre affirme ce fait avec son chiffre.
- À chaque passage (étape 7 quater), les Shorts programmés sont revus comme les longues : meilleur titre, meilleur passage, ou retrait s'ils ne tiennent plus ; puis on fait les nouveaux.
- Si un Short d'un passage précédent n'a pas démarré (moins de 50 vues à J+2), ne plus tirer ce genre de passage ; noter la leçon dans `config/lecons.md`.

La formule qui a marché (Ferrari 881 vues, Nvidia 402, Big Mac 342) : **marque connue + comparaison chiffrée choquante**.
- Le titre affirme le fait avec son chiffre : « [Marque] [verbe fort] [N]x [plus/moins] que [référence connue] » ou « [Produit connu] [a fait quelque chose d'inattendu] by [$X] ». Pas de titre en question vague (« Why X Costs So Much »).
- Le chiffre et la comparaison sont à l'écran dès la première image, en très gros ; la phrase d'accroche dit le fait dans les 2 premières secondes.
- 25 à 40 secondes, 70 à 100 mots, fin qui boucle sur le début.
- Varier les marques et les secteurs ; une marque ne revient pas deux semaines de suite.

## Apprendre de chaque vidéo (depuis le 04/12/2026, demande d'aurelien)

La boucle s'améliore seule, vidéo après vidéo, à partir des chiffres et non des impressions.
- `stats.yml` écrit `analytics/stats.json` puis `analytics/bilan.md` (analytics/learn.py) : vues, vues/jour, part regardée, durée vue, abonnés, source principale, expérience menée, réemballage.
- À chaque lancement :
  1. Lire `analytics/bilan.md` et `config/lecons.md`.
  2. Évaluer chaque hypothèse arrivée à J+7 : noter le résultat chiffré, la passer en « marche » ou « ne marche pas » si 2 vidéos au moins la soutiennent, la rayer si 2 vidéos la contredisent.
  3. Appliquer toutes les leçons établies à la production du jour (sujets, titres, miniatures, durée, accroche, Shorts).
  4. **Une seule variable nouvelle par vidéo longue** (ex. accroche en question, durée 7 min, miniature duel, voix plus rapide, sujet d'actualité), écrite dans `videos/<v>/experience.json` : `{"variable": "...", "hypothese": "...", "mesure": "% regardé et vues/jour à J+7"}`, et ajoutée au tableau « Hypothèses en test ». Pour les Shorts, varier une chose par série de 3.
  5. Si une règle de ce fichier est contredite par les chiffres (ex. une durée, un style de miniature), modifier la règle ici même, avec la date et la preuve, et le dire dans le compte rendu.
- Repères : vidéo longue réussie = part regardée ≥ 35 % et plus de vues/jour que la médiane ; Short réussi = ≥ 100 vues à J+7 et ≥ 80 % regardé.
- Garde-fous : ne jamais assouplir les règles de conformité (charte, sources, pas de conseil financier, mention IA) pour gagner des vues.

## Entretien de la chaîne (sans Studio, depuis le 04/12/2026)

aurelien ne va plus du tout dans Studio. `channel.yml` (pipeline/channel_upkeep.py) fait, à chaque push de `config/playlists.json` ou `config/replies.json`, ou à la main :
- **Playlists** : celles de `config/playlists.json`, créées en public si absentes, vidéos manquantes ajoutées. Une vidéo longue va dans la playlist de son thème (créer un nouveau thème quand 2 vidéos au moins le justifient) ; un Short « chiffre choc » qui dépasse 100 vues va dans « Shocking Numbers (Shorts) ».
- **Bande-annonce** (non-abonnés) : la vidéo longue publique la plus vue, mise à jour seule.
- **Commentaires** : la liste des fils est écrite dans `analytics/comments.json` (`answered` = la chaîne a déjà répondu).

Lancer `channel.yml` au début de chaque lancement (après `stats.yml`) pour avoir les commentaires à jour.

## Commentaires

Répondre à chaque commentaire sans réponse, une fois, en ajoutant `{"thread_id": "...", "text": "..."}` dans `config/replies.json` puis en poussant (publication automatique).
- En anglais, 1 à 3 phrases, ton aimable et factuel ; remercier, répondre à la question avec un chiffre sourcé de la vidéo, ou relancer avec une question qui invite à répondre.
- Si le commentaire propose un sujet ou une correction juste : le dire, et noter l'idée dans `config/sujets.md`.
- Jamais de conseil d'investissement, de politique partisane, d'argument avec un troll, ni de lien externe. Ne pas répondre au spam, aux insultes et aux commentaires hors sujet.
- Ne jamais prétendre être un humain ; si on demande, la chaîne utilise une voix de synthèse et l'aide de l'IA (c'est dans la description).
- Un commentaire qui signale une erreur factuelle grave, une réclamation ou une menace juridique : ne pas répondre, `active` à `false` et prévenir aurelien.

## Réemballage

Une vidéo qui a raté son test peut être retentée une fois avec un meilleur titre et une meilleure miniature.
- Critère : sortie depuis au moins 7 jours, moins de 50 vues (`analytics/stats.json`), jamais réemballée (`videos/<v>/repackage.json` absent ou `done` vide).
- Écrire `videos/<v>/repackage.json` : `{"title": "…", "thumbnail": true|false}` ; si `thumbnail` vaut true, mettre la nouvelle composition dans `thumbnail.json` (l'ancienne est gardée dans `repackage.json` sous `old_thumbnail`).
- Pousser le `repackage.json` sur la branche de production : `repackage.yml` se lance tout seul (ou à la main, input `video`). Le workflow met à jour le titre (et la miniature), garde l'ancien titre et la date dans `repackage.json` (`done`).
- Ne jamais réemballer deux fois la même vidéo ; ne pas toucher aux vidéos de plus de 50 vues.

## Fin des vidéos (depuis le 28/11/2026)

aurelien ne touche plus à YouTube Studio avant la sortie : la fin est entièrement dans le rendu et la description.
- L'API YouTube Data v3 ne permet ni les éléments d'écran de fin ni la « vidéo associée » d'un Short : ne pas les mentionner comme tâche à faire.
- Vidéo longue : écran de fin intégré de 12 s (`EndScreen`, remotion/src/components/special.tsx) avec la vraie miniature et le titre de la vidéo à voir ensuite, et l'appel à l'abonnement. La même vidéo est liée en tête de description (« Watch next: … », puis « Subscribe: … »).
- Vidéo à voir ensuite : `pipeline/next_video.py`. Par défaut la dernière vidéo longue envoyée ; mettre `"next_video": "videos/<dossier>"` dans metadata.json pour choisir une vidéo plus proche (même pilier, même thème). Le choix est figé dans build/next.json au rendu.
- Description : garder environ 150 octets de marge sous 5 000 (le lien « Watch next » est obligatoire ; « Subscribe » saute si la place manque).
- Shorts : la carte finale « Full video on the channel » + titre de la vidéo longue (ou « More on the channel ») est déjà dans l'image ; rien à régler.

## Budget

Chaque vidéo coûte quelques dizaines de centimes en Google Cloud (voix Chirp 3 HD, LINEAR16) ; la musique réutilise les pistes Lyria déjà générées. Le dépôt reste public pour les minutes GitHub Actions gratuites. Budget du projet : 100 €/mois.
