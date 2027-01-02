# Veille : ce qui fait des millions de vues (journal)

Tenu par la boucle à chaque lancement (pipeline/BOUCLE.md, section « Veille »). Une entrée datée par lancement, la plus récente en haut : constats chiffrés tirés de `analytics/veille.md` et des recherches web, puis ce que la production du jour en fait. Un constat qui se vérifie sur nos propres vidéos passe dans `config/lecons.md`.

## Photos, vidéo filmée ou animation ? Les personnages bougent-ils ? (22/12/2026)

Question d'aurelien. Vérification par Gemini sur 13 vidéos (analytics/motion_check.py, `analytics/dissection/mouvement.json`) : 0:00-0:40 et 2:00-2:40 à 4 images/s plan par plan, avec la consigne explicite qu'une image fixe zoomée n'est pas une animation, puis la vidéo entière à 1 image/s. Témoin : notre Children's Place, bien reconnue comme photos fixes et graphiques, 0 % de personnage qui bouge.

| Vidéo | Vues | Images | Personnages qui bougent |
|---|---|---|---|
| Economics Decoded, resorts | 1,9 M | dessin animé 2D 75 %, graphiques 25 % | 86 % des plans : yeux (clignent), bouche (parle), bras, objets ; quelques marches |
| AniMoney (Inde) | 1,6 M | illustrations 2D | incertain : 85 % des plans en gros plan, mais « mouvement de caméra seulement » sur la vidéo entière |
| Zack D. Films (Short) | 34,5 M | 3D | 93 % des plans : bras, tête, objets |
| How Money Works | 3,1 M | archives, illustrations fixes, graphiques ; présentateur dessiné en découpe | non (ou découpe qui glisse) |
| CNBC data centers / pizza | 2,6 M / 2,1 M | vidéo filmée 48-68 %, interviews, graphiques | sans objet |
| Economics Explained | 2,6 M | archives et images d'actualité 40 %, graphiques 56 % | sans objet |
| Insider Food | 13,4 M | vidéo filmée 78 %, interviews | sans objet |
| rooked., Mr. Company, Company Man, Modern MBA | 0,7-1,7 M | archives, vidéo filmée, photos, graphiques, présentateur | sans objet |

Constats : (1) aucune des vidéos à plus d'un million n'est faite d'images fixes zoomées comme les nôtres ; c'est soit de la vidéo (filmée, archives), soit de l'animation où les personnages bougent vraiment. (2) Le seul dessin animé du créneau qui dépasse le million fait bouger ses personnages sur presque tous les plans, avec des gestes simples (cligner, parler, prendre, verser, marcher). (3) Les graphiques animés restent 20 à 55 % de l'image partout.
Conséquence (BOUCLE.md, « Format dessin animé ») : chaque plan de personnage est animé (Veo 3.1 Lite, image -> vidéo de 4 s depuis notre illustration, test réussi le 22/12 sur la vidéo 16 : personnages et style conservés).

## Habillage : miniatures, titres, descriptions, commentaires, publication (22/12/2026)

Source : analytics/habillage.md (12 outliers des chaînes de référence comparés à nos 6 dernières vidéos longues) et la planche analytics/veille-miniatures.jpg.

- **Miniature d'Economics Decoded (resorts, 1,9 M)** : la scène du dessin animé elle-même (touriste au bar, barman au sourire en coin), un titre de 3 mots en capitales condensées très grasses en haut (« THE ALL-INCLUSIVE TRICK »), et **3 petites étiquettes avec flèches** sur les objets (« 90% PROFIT MARGIN », « $2 DAILY WAGE », « FREE DRINKS »). Le titre de la miniature ne répète pas celui de la vidéo : il nomme le secret. Chez CNBC et CNBC Make It : une photo nette du produit ou de la personne + 3 à 5 mots ; Economics Explained : un visage + bandeau jaune de 4 mots.
- **Description** : médiane 2 000 caractères et 7 liens chez eux, contre 4 750 et 31 liens chez nous. Leur **première ligne est la thèse en une ou deux phrases courtes** (« The ticket gets you on the ship. The ship gets paid after that. »), puis un paragraphe en prose qui raconte la vidéo avec les mots qu'on cherche (marque, produit, « how … makes money »), les chapitres (58 %), et **3 à 4 hashtags à la fin (100 % d'entre eux, 0 % chez nous)** : #marque #businessexplained #nomdelachaine. Notre première ligne empile des chiffres ; nos sources prennent la moitié de la place.
- **Commentaires** : sous les vidéos d'Economics Decoded, **la chaîne pose elle-même une question précise** (« What's the most you've ever spent on board a cruise beyond the fare, and what was it on? »). Les commentaires les plus aimés chez Mr. Company sont des témoignages de clients (« I used to go there twice a month… can't justify the price ») : les sujets où le spectateur a vécu quelque chose font commenter. Nous : 0 commentaire de la chaîne.
- **Heure de publication** : 7 des 12 entre 19 h et 21 h UTC (après-midi aux États-Unis), le reste vers 14-15 h ; nous : toujours 15 h UTC le mardi ou le vendredi. Jours variés chez eux (mercredi et dimanche fréquents).
- **Rythme** : Economics Decoded, Company Man, How Money Works ≈ 1 vidéo par semaine ; nous sommes au même rythme pour les longues. Playlists : de 0 (Mr. Company) à 50 ; pas un facteur visible.
- Pas de sponsor dans les 12 ; tags 7 à 21 (comme nous) : sans effet visible.

## Constats de l'étude : appliqués ou non (tenu à chaque boucle, demande d'aurelien du 23/12/2026)

aurelien (23/12) : « il faut que tu prennes en compte ce genre de chose, c'est la raison pour laquelle je t'ai demandé de faire l'étude ». Chaque constat est soit appliqué, soit marqué avec la raison et signalé à aurelien dans le compte rendu.

| Constat | État | Depuis / pourquoi |
|---|---|---|
| Dessin animé à personnages récurrents qui bougent | Appliqué | 22/12 (vidéos 16 et 17) |
| Durée des outliers longs : médiane 12 min 30 | Appliqué en partie | 23/12 : ≈ 10 min (aurelien) au lieu de 4 min 30-7 min |
| Sortie entre 19 h et 21 h UTC (après-midi aux États-Unis) | Appliqué | 23/12 : vidéos longues à 20 h UTC (21 h à Paris), dès Noël ; on compare les vues à 48 h |
| Jours de sortie variés (mercredi, dimanche) | Non appliqué | On garde le vendredi tant que le test de l'heure tourne (une variable à la fois) |
| Description : thèse en 1re ligne, ≈ 2 000 caractères, 8 liens au plus | Appliqué | 22/12 ; vidéo 17 ramenée à 8 sources |
| La chaîne pose une question précise en commentaire | Appliqué | 22/12 (replies.json, à la sortie) |
| Miniature : la scène, 3 à 4 mots, 2-3 étiquettes fléchées | Appliqué | 22/12 (miniature cartoon) |
| Pas de générique ni de logo au début, scène dès la 1re seconde | Appliqué | 22/12 |
| Musique coupée sur les révélations, texte 2-5 mots, source en bas à gauche | Appliqué | 22/12 |
| Titre sans chiffre (Economics Decoded) | À tester | Prochaine vidéo longue après Noël, comme variable (`experience.json`) |
| Shorts : divertissement, astuce ou piège côté client | Appliqué en partie | Shorts tirés des vidéos animées depuis le 23/12 : choisir les passages les plus « astuce / coulisses » (ex. la fausse neige) |
| Sujets : chaînes de restaurants en difficulté, coût caché d'un moment connu | Appliqué | Choix des sujets (BOUCLE.md « Emballage d'abord ») |

## Comment elles sont montées et sonorisées (dissection image + son du 22/12/2026)

Méthode : Gemini 3.5 Flash (Vertex AI) a regardé et écouté les vidéos directement sur YouTube : ouverture (0:00-1:30) à 5 images/s, plan par plan, puis vidéo entière à 1 image/s. Analyses complètes dans `analytics/dissection/` (workflow `dissect-video.yml`). Vidéos : Economics Decoded « All Inclusive Resorts » (1,9 M), « Luxury Hotels » (494 k), « Price Is Right car » (65 k en 5 jours), et notre Children's Place pour comparer. Limites vérifiées : Gemini dit « voix humaine » pour toutes, y compris la nôtre (synthétique) ; et il **invente des bruitages** : il décrit dans notre Children's Place un tic-tac, un marteau de juge, une caisse enregistreuse et un carillon, alors que notre rendu ne contient que des souffles (whoosh) et le son de l'ident (vérifié dans remotion/src, 22/12). Ce qu'il dit de l'image (plans, textes, types d'images) se recoupe avec les miniatures et les transcriptions ; **ce qu'il dit du son (bruitages précis, coupures de musique) est à traiter comme une hypothèse**, pas comme un fait observé.

**Image.**
- **100 % dessin animé 2D** (80 à 100 % des plans), personnages simples et expressifs, **personnages récurrents** (le couple de touristes, le directeur en costume, l'employé « Tico ») qui portent l'histoire ; aucune photo, aucune vidéo d'archive. Nous : 30 % photos animées, 25 % vidéos d'illustration, 35 % graphiques, aucun personnage.
- **On est dans une scène dès la 1re seconde** : bar de piscine à Cancún, plateau de jeu télévisé, hôtel qui verrouille ses portes. Le spectateur est mis dans la scène (« You're at a pool bar in Cancun »).
- **Palette claire et vive** (fonds beiges ou colorés, code couleur constant : vert = gains/salaires, rouge = pertes, jaune = prix, orange = nourriture). Nous : bleu nuit et or, sombre.
- **Texte à l'écran** : 2 à 5 mots en capitales grasses sans-serif, dans une bulle ou un encadré, qui résume la phrase dite (« NOBODY ASKS FOR MONEY », « WHY NOT HERE? », « TAX DUE »). Source en tout petit en bas à gauche quand un chiffre est montré (« Source: Playa 10-K, 2024 »).
- **Calcul montré ligne par ligne** (104,2 M$ ÷ 1,71 M nuits ≈ 61 $), puis donut ou barres côte à côte (« $61 food vs $114 wages : almost 2x »). Objets physiques pour l'argent : liasse qui monte, billet découpé, rouleau de facture qui se déroule, tampon « TAXED ».
- **Rythme** : ≈ 5 s par plan dans l'ouverture (8 plans en 30 s), ≈ 2,5 s en moyenne sur la vidéo, aucun plan fixe de plus de 5-6 s ; zoom lent permanent. Nous : 6 s par plan dans l'ouverture, 3,5 s en moyenne : l'écart est moins dans la vitesse que dans ce qu'on montre.
- **Humour visuel muet** en fond (pile d'assiettes ridicule, poches vides, clin d'œil de l'animateur) pendant les passages techniques.
- **Pas de générique** : ni logo ni sommaire avant la fin de la première scène. Nous : sommaire « Year by year » à 0:31 puis logo The Cost Curve de 3 s sans voix à 0:34, au moment où l'on perd le plus de monde.
- **Fin** : le personnage tient lui-même le panneau de la vidéo suivante ; abonnement intégré à la scène.

**Son.**
- **Musique qui colle à la scène d'ouverture** (guitare acoustique à la plage, big band de jeu télévisé), puis un thème « enquête » discret ; **coupure nette de la musique sur la révélation** (« Except it isn't. » : silence 1 s, puis thème d'enquête) et silence dramatique sur le chiffre le plus dur (salaire de l'employé). Nous : une nappe synthé sombre du début à la fin.
- **Bruitages réalistes calés sur chaque action** toutes les 3 à 5 s selon Gemini (shaker, tiroir-caisse, feutre, page tournée, cadenas, klaxon) : **non vérifié**, Gemini en a aussi inventé dans notre vidéo. Nous n'avons que des souffles aux changements de plan.
- Voix très en avant (musique ≈ -18 dB dessous), proche, sans réverbération ; pauses juste avant le chiffre surprenant ; ≈ 140-150 mots/min.

**Ce que ça veut dire pour nous.** Les procédés de texte à l'écran, de calcul montré et de fin s'appliquent tout de suite dans notre pipeline (règles « Montage et son » de BOUCLE.md). Le passage au **dessin animé à personnages récurrents** est un changement de format de fond : décision d'aurelien, à prototyper avant de l'appliquer.

## Comment elles sont écrites (dissection du 21/12/2026, demande d'aurelien : « absolument tout »)

Méthode : transcriptions lues et analysées (pas recopiées) de 7 vidéos : Economics Decoded (hôtels de luxe 494 k, resorts tout compris 1,9 M), CNBC (pizzas 2,1 M), Mr. Company (Wingstop 692 k, Five Guys 838 k), Company Man (Root Beer Wars 874 k), Logically Answered (Temu 596 k), Zack D. Films (Short Chipotle 34 M). YouTube bloque le téléchargement depuis les serveurs GitHub : le montage et le son n'ont pas pu être analysés, seulement le texte et les miniatures.

**Première phrase.** Jamais un bilan chiffré. Trois ouvertures qui marchent :
- une **scène concrète au présent**, comme un plan de film : « Early in the pandemic, a five-star hotel in Manhattan locks its front doors » ; un bar de piscine à Cancún ; « a single receipt lit up the internet » ;
- une **phrase courte qui pose la marque ou le décor**, puis un contraste : « Pizza dominated delivery for decades. » puis « But… » ; « At Wingstop, it's all about flavor. Cooked fresh. » puis une croissance record « Yet… » ;
- une **question nue de 4 mots** : « What happened to Temu? ».
Le chiffre arrive en 2e ou 3e phrase, seul, et sert le contraste (« $50,000 a night », « no paying guest for four years »). La question centrale tombe en 20 à 45 secondes, en une phrase simple (« So if the owner isn't living off the rooms, who is? »).

**Phrases et rythme.** Phrases courtes (6 à 15 mots chez Economics Decoded, 15-18 chez Mr. Company), beaucoup de **phrases d'une ligne isolées** pour frapper (« Yet, no profit. », « Not by a long shot. », « The celebration didn't last. »). Alternance : explication de 2-3 phrases, puis une phrase-choc courte. Fragments assumés.

**Personne.** Le narrateur sans visage ne dit ni « I » ni « we » (Economics Decoded, Mr. Company) ; « you » sert à faire **imaginer une scène ou un budget au spectateur** (« picture a vintage sports car », « Try the math a family actually faces today »), avec parcimonie. Les chaînes qui disent « I » ont un vrai narrateur connu (Company Man) : pas pour nous.

**Ton et langue.** Anglais parlé, simple, sec et ironique par la litote, jamais criard : « He could afford to wait. », « That's the Temu quality. », « the name on the door never has to buy the door ». Mots du métier (same-store sales, royalty, margins) toujours expliqués en mots simples juste après (« Basically, … », « In other words, … »). Mots qui reviennent : quietly, on paper, almost, ironically, bet, lever, here's.

**Chiffres.** Peu à la fois, jamais deux dans la même phrase ; chacun avec **une comparaison** (avant/après, multiple, un concurrent connu) et souvent **ramené à l'échelle humaine** (« $290,000 less revenue through a typical store every year », « 20 years of sold-out nights just to earn back its price »). Arrondis annoncés (roughly, about). Pour une décomposition, un seul montant de base découpé en parts (« sur 1 500 $, … »).

**Structure et transitions.** Fil chronologique ou « question → mécanisme → exemples → retour à la scène du début ». Transitions courtes à l'oral : « So, what happened? », « But we're not even done. », « Which leaves a question. », « Here's where most explanations get it wrong. », « Step back and… ». **Boucles ouvertes avec rappel annoncé** : « Keep that Wyoming resort in mind. It comes back twice. », « Remember that weakness. Years later it would become the whole story. » Une **formule-signature** répétée (« Decoded: a luxury hotel is a building for sale. ») résume chaque idée.

**Fin.** Retour à l'image du début (le bar de piscine, le burger, la porte de l'hôtel) + une phrase-verdict courte (« Five Guys never made a worse burger. »). Puis **une question précise aux spectateurs** (« when did you last eat at Five Guys? What did your receipt say? ») et « watch this next » vers une vidéo liée. L'appel à l'abonnement se place souvent au milieu, après un moment fort, pas à la fin.

**Shorts qui font des millions (Zack D. Films 34 M).** Impératif dès le premier mot (« Order a bowl, but when they ask… »), « you » d'un bout à l'autre, une astuce contre-intuitive puis des gains qui montent, un « parce que » à chaque étape, ton complice de secret partagé, vocabulaire de tous les jours.

**Écart avec nos scripts (vidéos 12 à 15).** Nos ouvertures commencent par un bilan chiffré (« In 2021, The Children's Place had the best year in its history. One hundred eighty seven million dollars of profit. »), avec 2 à 4 chiffres dans les 20 premières secondes ; c'est là qu'on perd 70 à 99 % des spectateurs. Nos rappels (« Remember that number », « Hold on to that ») et nos questions de tiers vont dans le bon sens. Il nous manque : la scène d'ouverture, les phrases-chocs isolées, l'ironie sèche, la conversion des chiffres à l'échelle humaine, la formule-signature, le retour à l'image du début et la question précise aux spectateurs.

## 21/12/2026 (première veille, faite à la demande d'aurelien)

Sources : analytics/veille.md du 21/12 (14 chaînes de référence, 10 recherches longues et 8 recherches Shorts aux États-Unis sur 30 jours), pages OutlierKit et NexLev de Company Man, Modern MBA, MagnatesMedia, Economics Explained.

### Constats

1. **Le gagnant le plus proche de nous est une petite chaîne sans visage** : Economics Decoded, « How All Inclusive Resorts Make Money When It's All Free », 1,9 M vues en 30 jours, plus de 1 000 fois sa médiane ; « How Luxury Hotels Make Money When the Rooms Are Empty », 494 k. La formule : **l'économie cachée d'une expérience que le spectateur connaît, posée comme un paradoxe** (« gagner de l'argent quand c'est gratuit / vide »). Leurs titres avec un seul chiffre précis font peu (« Marriott Owns Less Than 1% of Its Hotels » 11 k, « Your Costco Card Has a Break-Even Number » 26 k).
2. **Les chaînes de fast-food et de restauration en difficulté, au présent**, sont le sujet qui cartonne le plus ce mois-ci : CNBC « Why Big Pizza Chains Are Struggling » 2,1 M (6x sa médiane, 6 min 26) ; Mr. Company « The Shocking Collapse of Wingstop » 692 k en 3 jours, et sa série « [Wendy's / McDonald's / Five Guys] Is (Finally) Getting What They Deserve… » 614 k à 838 k chacune (13 à 18x) ; rooked. « The (Overdue) Collapse of Bullsh*t Restaurants » 1,7 M ; Modern MBA « Why Buffets Suddenly Disappeared » 858 k ; Company Man « The Decline of Fazoli's… », « Popeyes - The Rise and Fall? », « The Root Beer Wars » 874 k.
3. **Les titres gagnants sont courts et posent une tension, pas un chiffre** : 47 caractères en moyenne, 20 % seulement avec un chiffre, 0 % en question. Structures qui reviennent : « Why [catégorie familière] Is Struggling / Suddenly Disappeared », « The [X] Situation Gets Worse… », « [Marque] Is (Finally) Getting What They Deserve… », « [Industrie] Has 90% Margins. Most Still Go Broke. », « How [X] Makes Money When [paradoxe] ». Nos titres empilent deux chiffres (« Kroger's Ad Sales Grew 27%. Its Store Sales Grew 0.1% ») : à l'opposé de la tendance.
4. **Sujet au niveau d'une catégorie** plutôt que d'une seule entreprise : « Big Pizza Chains », « Buffets », « Bars », « Cheaper Car Sales », « All Inclusive Resorts ». Le spectateur s'y reconnaît sans connaître la marque.
5. **Miniatures** (planche analytics/veille-miniatures.jpg) : une photo pleine image (patron connu, produit ou lieu), 2 à 5 mots énormes qui disent l'émotion ou la tension (« It's getting worse. », « WTF happened to Microsoft? », « Why big pizza is struggling »), pas de duel de chiffres. Le texte de la miniature complète le titre au lieu de le répéter.
6. **Shorts** : sur les marques du quotidien (Costco, Walmart, Starbucks, McDonald's), ce qui fait des millions est du divertissement, de l'astuce ou du « POV » (Zack D. Films « The Chipotle Bowl Ordering Hack » 34 M en 9 jours ; « Costco's $300 Arcade Cabinet Has an AMAZING Hack! » 2,6 M ; « World's Most Expensive McDonald's Burger » 2 M en 4 jours). Aucun Short « chiffre de bilan financier » dans le top. L'angle utile au spectateur (astuce, piège, ce que la marque ne dit pas) l'emporte sur le chiffre d'entreprise.
7. Durée : médiane 12 min 30 pour les outliers longs, mais CNBC fait 2 M en 6 min sur une catégorie de fast-food. Pas de signal net contre notre test à 6 min.

### Ce que la boucle en fait (à partir du 23/12/2026)

- **Vidéo longue** : choisir en priorité un sujet « catégorie familière en difficulté ou paradoxe économique du quotidien » (ex. chaînes de restaurants, buffets, abonnements, cinémas, centres commerciaux, salles de sport, croisières), avec un angle et des faits à nous. Au moins 3 des 10 titres candidats sur une structure du constat 3 ; tester comme variable de la vidéo un **titre sans chiffre, en tension** (un chiffre reste possible dans la miniature).
- **Miniature** : tester une photo pleine image + 2 à 5 mots d'émotion, à côté de la variante duel ; garder la plus lisible à 320 x 180.
- **Shorts** : sur une série de 3, en faire au moins 1 « astuce ou piège côté client expliqué par l'économie » (ce que la marque ne dit pas, comment payer moins), toujours sourcé et sans conseil financier.
- Règle « Emballage d'abord » de BOUCLE.md : elle interdit « What Really Went Wrong at X » et « Rise and Fall ». La veille montre que ces formats marchent encore chez Company Man et Mr. Company, mais ce sont leurs séries : on prend la tension au présent (« is struggling », « gets worse »), pas leur formule.

## 23/12/2026 (boucle du mercredi, pas de vidéo longue)

Sources : analytics/veille.md du 23/12, recherches web (NRN, Nilson/MPC, Disney).

### Constats

1. **Les chaînes de restaurants en chute restent le sujet n° 1** : Mr. Company « The Shocking Collapse of Wingstop » 728 k en 5 jours (153 k/jour, 11,9x) ; Michael Girdley « The rise and fall of Wingstop » 697 k ; Hungerwise « Every Restaurant Chain That Completely Self-Destructed » 348 k ; In Plain Bite « 9 Big US Restaurant Chains Got Too Pricey — Then Trouble Came » 306 k ; Casey Simpson « Restaurants Got TOO EXPENSIVE… Now They're Paying The Price. » 399 k. Même tension partout : trop cher, donc les clients partent.
2. **Economics Decoded confirme le paradoxe d'expérience** : « Winning a Car on The Price Is Right Comes With a Bill » 114 k en 7 jours (81x) ; « The True Price of Skipping Lines at Disney World » 21 k. Le « coût caché d'un moment connu » marche encore, avec un titre sans chiffre.
3. **Courses et prix** : « Americans Are Suddenly Ditching SODA And Snacks… » 702 k ; « What the heck is happening to our groceries? » 594 k ; « The $7 Bag of Air That Backfired on Doritos » 295 k (MarketMajors, 9 min 40). La rétractation (shrinkflation) revient dans 3 vidéos du top.
4. **Shorts** : toujours du divertissement et des astuces (Zack D. Films 34,8 M, Starbucks Bearista, Costco), aucun Short de chiffre d'entreprise dans le top 30.

### Ce que la boucle en fait aujourd'hui

- Short 27 : Ruby Tuesday (actualité NRN du 21/12), même famille que Wingstop/« restaurants too pricey », angle à nous (893 → 134 restaurants, ventes 1,58 Md$ → 274 M$).
- Short 28 : « piège côté client » (frais de carte payés aussi en espèces), comme demandé le 21/12.
- Short 29 : Disney World 3,50 $ → 209 $, de la famille « le vrai prix d'une expérience connue » (Economics Decoded, Disney).
- Pour la prochaine vidéo longue (boucle du 02/01) : candidats « Why [chaîne de restaurants assis] is disappearing » ou la rétractation des paquets (Doritos est pris ; prendre une autre marque et un autre chiffre). Dissection image et son reportée à cette boucle-là (pas de vidéo longue aujourd'hui).

## 26/12/2026 (boucle du samedi, pas de vidéo longue : AMC programmée le 01/01)

### Constats
- **Le dessin animé « question du quotidien » reste en tête** : Economics Decoded, « Winning a Car on The Price Is Right Comes With a Bill » (150 k en 10 j, 106x sa médiane, 8 min 11) après les resorts (1,9 M, 1 343x) et les hôtels (503 k, 358x). Structure : une situation que tout le monde connaît + le coût caché qu'on ne voit pas. C'est notre format exact ; leurs durées gagnantes vont de 8 à 13 min (nous ≈ 10 min : OK).
- **Chaîne de restaurants en chute = sujet n° 1 du mois** : « The Shocking Collapse of Wingstop » (Mr. Company, 738 k en 8 j, 95 k/jour), « The rise and fall of Wingstop » (Michael Girdley, 711 k), « Crumbl Cookies Fooled the World… » (1,9 M en 7 j), série « (Finally) Getting What They Deserve » sur Five Guys, Wendy's, McDonald's (600-900 k chacune). Le public punit les marques trop chères.
- **Prix trop élevés = colère** : « 9 Big US Restaurant Chains Got Too Pricey — Then Trouble Came » (394 k), « Restaurants Got TOO EXPENSIVE… » (402 k), « What the heck is happening to our groceries? » (606 k).
- Titres : 16 % des outliers ont un chiffre, 20 % commencent par Why/How ; « (Finally) », « Collapse », « Got What They Deserved » reviennent. Nos titres sont plus chiffrés que la moyenne ; à tester sur une vidéo, pas en règle.
- Shorts du mois : tout est sketch, astuce ou réaction filmée (Chipotle hack 35 M, Walmart, Starbucks) ; rien d'économique dans le top 30. Notre formule extrait + chiffre choc reste la seule faisable sans tournage.

### Ce que la boucle en fait
- Prochaine vidéo longue (production le 02/01 pour le 08/01) : sujet de la famille « chaîne de restaurants trop chère qui chute » (Wingstop, Crumbl, ou un angle « coût caché » à la Price Is Right), avec un fait à nous ; jamais le même angle que Mr. Company ou Girdley. Ajouté en tête de la réserve.
- Au moins 3 des 10 titres candidats suivront la structure « situation connue + coût caché » ou « [Marque] Got Too Expensive. Then… », avec nos mots.

## 30/12/2026 (boucle du mercredi, pas de nouvelle longue : AMC programmée le 01/01)

### Constats
- **Economics Decoded continue de dominer avec la formule « situation connue + coût caché »** : resorts 1,9 M (1 488x), hôtels vides 512 k (403x), « Winning a Car on The Price Is Right Comes With a Bill » 165 k en 14 j (130x), « Your Costco Card Has a Break-Even Number » 27 k en 16 j (21x). Leur « Why Your Popcorn Is More Expensive Than The Movie » ne fait que 7 k (5,7x) : le cinéma n'est pas leur meilleur sujet, notre AMC sort avec un angle différent (où va chaque dollar, l'histoire d'un samedi soir).
- **Restaurants punis** : « The Shocking Collapse of Wingstop » 746 k en 12 j (63 k/jour), série « (Finally) Getting What They Deserve » (Five Guys 893 k, Wendy's 644 k, McDonald's 625 k), « Crumbl Cookies Fooled the World and Got What They Deserved » 2,1 M en 11 j, « Why Big Pizza Chains Are Struggling » (CNBC, 2,1 M). Toujours le sujet n° 1, confirmé pour la vidéo du 08/01.
- Titres des outliers : 48 caractères en moyenne, 16 % avec un chiffre ; durée médiane 12 min 9.
- **Chez nous**, la première vidéo en bonshommes (Noël) prend 56 % de ses vues des suggestions : YouTube la propose à côté d'autres vidéos, ce qu'aucune vidéo à photos n'avait obtenu.

### Ce que la boucle en fait
- Vidéo du 08/01 (produite le mer. 06/01) : famille « chaîne de restaurants trop chère », angle « coût caché » à nous ; au moins 3 titres candidats en « situation connue + coût caché » (structure Price Is Right / Costco break-even).
- Shorts du jour : passages « coulisses + chiffre » de la vidéo de Noël (2 $ de pub pour 1 $ de film, un film moins cher qu'un épisode, payé une fois et rediffusé chaque année), dans la lignée du Short « neige au baiser » (135 vues en 2 jours).

## 02/01/2027 (boucle du samedi, pas de vidéo longue)

### Constats
- **Economics Decoded toujours en tête** : resorts 1,9 M (1 571x), hôtels 519 k (431x), « Winning a Car on The Price Is Right Comes With a Bill » 190 k en 17 j (158x, il accélère), « Your Costco Card Has a Break-Even Number » 27 k (22x). Formule inchangée : situation connue + coût caché, 8 à 13 min.
- **Restaurants punis, encore** : Wingstop 751 k en 15 j (Mr. Company), série « (Finally) Getting What They Deserve » 626-905 k, « Why Big Pizza Chains Are Struggling » (CNBC, 2,2 M), « The (Overdue) Collapse of Bullsh*t Restaurants » (rooked., 1,8 M). Confirmé pour la vidéo du 08/01.
- **Déclin de grandes marques** dans les recherches US du mois : Nike (NBC, 1,7 M en 9 j), Oracle (How Money Works, 1,7 M en 3 j).
- Titres des outliers : 47 caractères, 20 % avec chiffre ; durée médiane 12 min 9.

### Ce que la boucle en fait
- Vidéo du 08/01 (produite le mer. 06/01) : famille « chaîne de restaurants trop chère », angle coût caché à nous (pas le même que Mr. Company ni rooked.) ; Nike ajouté à la réserve comme marque du quotidien en déclin.
- Shorts du jour : un extrait « histoire + gag » et un extrait « chiffre » d'AMC, pour mesurer lequel part le mieux (voir config/lecons.md).
