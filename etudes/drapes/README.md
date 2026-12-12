# Sillage · La cape devant la jambe

Ouvrir `index.html`. Le lien terminé par `#51-49` compare le pli souple 49 à gauche et l’ourlet oblique 51 à droite. Une adresse terminée par un seul numéro, par exemple `#49`, lance la séquence de course, prise et rebond face à la V14. Le bouton Jouer applique uniquement le choix de droite dans cette salle d’essai.

![Les huit drapés, la V14 et les trois animations sources](Drapes.png)

Le pan recouvre la jambe sur les 19 poses de chaque variante. Il part de l’épaule, descend devant la hanche et se termine par un ourlet large. La mèche reste devant le tissu. Pendant la prise, l’ourlet suit le déplacement des épaules avec un léger retard. Pendant le maintien, son mouvement latéral est limité à un pixel. Seule la 53 conserve un filet de bleu à la taille.

| Essai | Silhouette |
|---|---|
| 47 · Tombé droit | Pan vertical à hauteur de cheville. |
| 48 · Pan croisé | Revers foncé en diagonale devant le mollet. |
| 49 · Pli souple | Courbe courte et ombre intermédiaire, cheville dégagée. |
| 50 · Sur le genou | Le tissu prend appui sur la cuisse et s’élargit au-dessus de la botte. |
| 51 · Ourlet oblique | Le bas accompagne la pente de la jambe vers la paroi. |
| 52 · Drapé court | Ourlet au-dessus de la cheville et ombre repliée sous le bras. |
| 53 · Biais léger | Petite ouverture bleue et tombé étroit devant le mollet. |
| 54 · Grand pli | Tombé long à deux niveaux d’ombre. |

Le parcours est enregistré depuis la simulation V14 à 60 images par seconde, avec un cadrage rapproché pour la comparaison. La salle jouable utilise la caméra et les commandes de la V14. Les archives téléchargeables depuis le jeu restent celles de la V14.

Pour reconstruire depuis `work`, lancer `python drapes.py` avec les dépendances du jeu, Playwright et Chromium. Le module réutilise la figure sans cape de `coupe.py`. Pour le test, servir la V14 à la racine du port 3000 et ce dossier sous `/drapes/`, puis lancer `python test_drapes.py`. Le contrôle compare les 171 dessins chargés en jeu aux pixels attendus.
