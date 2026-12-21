# Compactage 1-D (passe X)

**Module id:** module02-05-compact-1d
**Lab:** compact-1d
**Tracks:** A (implémentation) · B (lab dans le navigateur)

## Slide 1 — Les étiquettes ne sont pas des cellules

Le lab cinq a placé chaque nœud de contrainte à sa distance de plus long chemin depuis la source. Mais celles-ci étaient des étiquettes sur des nœuds de graphe, pas des cellules. Les cellules ne bougeaient jamais. Ce lab réécrit leurs vraies coordonnées. Cette réécriture est la passe de compactage.

## Slide 2 — La disposition de départ

Notre disposition est la petite puce du Lab deux. Trois cellules, nommées A, B et C, et un fil, W. A commence à zéro, B à huit, et C à seize. De vastes espaces vides séparent les cellules. Toute la disposition fait vingt unités de large au départ.

## Slide 3 — Deux étapes sont déjà faites

Le graphe de contraintes existe déjà depuis le Lab quatre. Les deux étapes précédentes restent exactement telles quelles. Rien à leur sujet n'est reconstruit ici. Ce lab ajoute la troisième étape.

## Slide 4 — La passe en trois étapes

La passe de compactage a trois étapes. Construisez le graphe. Trouvez le plus long chemin. Réécrivez les coordonnées. Une dimension signifie un axe. Ce lab exécute l'axe x.

## Slide 5 — Réécrire signifie que les cellules bougent

Réécrire signifie que la géométrie change vraiment. Chaque cellule glisse jusqu'à la position que donne son étiquette. Pensez à des livres sur une étagère, chacun glissant jusqu'à sa place marquée. Après la réécriture, les étiquettes et les cellules sont d'accord.

## Slide 6 — Vingt, ou plus petit ?

L'étiquette de la cellule B dit cinq. B commence actuellement à huit, et son bord droit est à douze. Faites une pause et devinez : après la réécriture, la largeur reste-t-elle à vingt ou diminue-t-elle ?

## Slide 7 — Elle rétrécit

Elle diminue. Regardez les cellules glisser, une par une. L'étiquette de la cellule A est zéro, donc A ne bouge pas du tout. Son bord gauche reste à zéro. A est déjà aussi loin à gauche que possible.

## Slide 8 — Un objet à la fois

La passe réécrit les objets dans l'ordre du fichier. A d'abord, puis B, puis C, puis le fil. L'ordre du fichier signifie l'ordre dans lequel les objets sont listés. Chaque objet bouge exactement une fois.

## Slide 9 — B glisse jusqu'à cinq

La cellule B commence à huit. Son étiquette dit cinq. B glisse vers la gauche de trois cases. Son bord gauche s'arrête à cinq, et son bord droit à neuf. B garde sa largeur de quatre.

## Slide 10 — C glisse jusqu'à dix

La cellule C commence à seize. Son étiquette dit dix. C glisse vers la gauche de six cases. Son bord gauche s'arrête à dix, et son bord droit à quatorze.

## Slide 11 — Le fil glisse aussi

Le fil W glisse aussi. Son extrémité gauche passe de quatre à zéro. Son extrémité droite passe de seize à douze. W a aussi une étiquette, donc la passe le déplace. Trois des quatre objets bougent réellement.

## Slide 12 — Vingt devient quatorze

Mesurons maintenant à nouveau la largeur. Avant la passe, elle était de vingt. Après la passe, elle est de quatorze. Six unités de largeur ont disparu. La puce autour de la disposition n'a jamais changé de taille. Le bord droit de la disposition est passé de vingt à quatorze.

## Slide 13 — Toujours quatre, ou plus petit ?

L'écart entre A et B était de quatre cases. Faites une pause et devinez : après la passe, cet écart est-il encore de quatre ou est-il plus petit ?

## Slide 14 — Exactement le minimum

Plus petit. Beaucoup plus petit. Chaque écart atterrit exactement sur l'écart minimum. L'écart minimum de notre disposition est d'une case. Pas zéro, et pas deux non plus.

## Slide 15 — Aussi loin à gauche que autorisé

Pourquoi exactement le minimum ? Chaque cellule glisse vers la gauche jusqu'à ce qu'une règle l'arrête. Ici, la règle d'arrêt est l'écart minimum.

## Slide 16 — Écart A B, quatre à un

L'écart entre A et B était de quatre. Il est maintenant exactement d'un. A finit à quatre, et B commence à cinq. L'espace vide entre eux a rétréci de trois cases.

## Slide 17 — Écart B C, quatre à un

L'écart entre B et C était aussi de quatre. Il est maintenant exactement d'un également. B finit à neuf, et C commence à dix. Cet écart a aussi rétréci de trois cases.

## Slide 18 — Toujours légal

La disposition était légale avant la passe. Elle doit rester légale après. Le contrôle d'espacement du Lab trois autorise un écart exactement au minimum. Les deux écarts de cellules sont exactement là, donc la disposition est toujours légale.

## Slide 19 — Le drapeau improved

La passe rapporte aussi un drapeau appelé improved. Il n'est vrai que lorsque l'envergure après est strictement plus petite que l'envergure avant. Notre passe a rétréci la disposition, donc le drapeau est vrai. L'affichage du lab et le vérificateur impriment tous deux ce drapeau.

## Slide 20 — Déjà compact ?

Sur notre disposition, improved est vrai. Faites une pause et devinez : si la disposition était déjà compactée, improved serait-il encore vrai ?

## Slide 21 — Non, quatorze reste quatorze

Non. Une disposition déjà compacte garde sa largeur. Quatorze reste quatorze. Rien ne peut bouger plus près, donc improved est faux. La passe a tourné, mais elle n'avait rien à faire. Le dossier examples contient cette instance, déjà compacte.

## Slide 22 — La passe peut même agrandir

La passe peut même élargir une disposition. Une autre instance d'exemple a deux cellules qui se touchent. Les règles les écartent jusqu'à l'écart minimum. Une envergure de huit passe à neuf. L'élargissement est rare, mais il peut arriver.

## Slide 23 — Étiquettes entre les cases

Les étiquettes n'atterrissent pas toujours sur une case. Un plus long chemin peut se terminer entre deux cases. La réécriture doit arrondir chaque position à une case entière. Sinon, les cellules seraient entre les cases.

## Slide 24 — La moitié arrondit au pair

La règle d'arrondi est moitié au pair. Deux virgule cinq s'arrondit à deux. Quatre virgule cinq s'arrondit à quatre. Chaque implémentation doit arrondir de la même façon.

## Slide 25 — Même disposition, même résultat

La passe est aussi déterministe. La même disposition donne toujours le même résultat. Il n'y a aucune part de hasard dans la passe. Exécutez-la deux fois et rien ne change. Vous pouvez la rejouer autant de fois que vous voulez.

## Slide 26 — Un écart minimum plus grand

L'écart minimum change aussi la réponse. Un troisième exemple fixe l'écart minimum à trois. Chaque écart atterrit alors sur trois. La largeur ne descend qu'à dix-huit, pas quatorze. Les mêmes cellules affrontent une règle plus stricte. Un écart minimum plus grand signifie moins de rétrécissement.

## Slide 27 — Une hauteur a-t-elle changé ?

Chaque cellule a glissé vers la gauche. Faites une pause et devinez : la hauteur d'une cellule a-t-elle changé ?

## Slide 28 — Aucune hauteur ne change

Aucune hauteur ne change. Une passe x pure ne réécrit jamais une coordonnée y. Chaque cellule garde sa hauteur exacte sur la puce.

## Slide 29 — Chaque valeur y reste

A commence toujours à la hauteur deux. B commence toujours à la hauteur deux. C commence toujours à la hauteur un. Le fil reste à la hauteur sept. Pas une seule valeur y n'a bougé pendant toute la passe.

## Slide 30 — Plus étroit, tout aussi haut

La disposition est plus étroite, mais tout aussi haute. Sa largeur est descendue à quatorze. Sa hauteur est toujours de six. La passe a rendu la disposition plus dense, pas plus plate.

## Slide 31 — Retenez

Retenez la passe : construisez le graphe, trouvez le plus long chemin, réécrivez les coordonnées. La largeur est descendue de vingt à quatorze. Les écarts ont atterri exactement sur un. Improved n'est vrai que lorsque l'envergure rétrécit strictement. Et une passe x pure ne touche jamais une coordonnée y.

## Slide 32 — À vous

Dans le lab du navigateur, lancez la passe x et regardez le compteur de largeur descendre à quatorze. Parcourez le rejeu pas à pas et regardez chaque cellule glisser. En Python, lancez le vérificateur sur l'instance tiny. Il imprime le même vingt à quatorze, et improved vrai. Ouvrez ensuite les instances d'exemple et regardez le drapeau changer.

## Slide 33 — Un axe est fait

Un axe est maintenant compacté. L'axe y est intact, donc la disposition est plus étroite mais tout aussi haute. Le prochain lab exécute x puis y, et rapporte la largeur et la hauteur finales. Cet axe restant est le travail du prochain lab.

## Slide 34 — Une deuxième passe ?

La largeur est de quatorze, et chaque écart est à un. Réfléchissez à ce que les règles autorisent encore. Faites une pause et devinez : une deuxième passe x réduirait-elle la largeur sous quatorze ?
