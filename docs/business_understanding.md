# Business Understanding

## Contexte

D17 est l'application mobile de paiement de La Poste Tunisienne, destinée aux clients disposant d'un compte virtuel e-Dinar. Elle permet notamment de consulter son solde, d'effectuer des opérations financières et d'accéder à des services digitaux. *(Source : description de l'application D17 sur Google Play, identifiant `tn.mobipost`, consultée le 1er décembre 2026.)*

Elle est utilisée par les clients de La Poste Tunisienne pour gérer leurs paiements et leurs comptes depuis leur téléphone. Les avis comptent particulièrement pour un service public, car ils reflètent l'expérience directe des usagers et peuvent révéler des difficultés d'accès, de fiabilité ou de compréhension du service.

Selon la fiche Google Play (consultée le 1er décembre 2026), D17 cumule 6 412 notes pour une moyenne de 3,81/5. Notre jeu de données porte sur les **1 986 avis écrits** collectés, publiés entre octobre 2018 et novembre 2026. Ces avis écrits ne représentent qu'une partie des utilisateurs : ceux qui prennent le temps de s'exprimer.

## Objectif métier

La Poste Tunisienne se demanderait : **« Qu'est-ce qui satisfait et qu'est-ce qui frustre les utilisateurs de D17, et ces problèmes s'améliorent-ils avec le temps et les mises à jour ? »**

## Objectif data mining

L'objectif est de réaliser une tâche de classification de sentiment à partir des avis écrits.
L'entrée est le texte d'un avis utilisateur ; la sortie est une catégorie de sentiment : positif, négatif ou neutre.
Il s'agit d'un problème de classification supervisée en traitement automatique du langage naturel.

Les étiquettes sont dérivées des étoiles (1–2★ : négatif, 3★ : neutre, 4–5★ : positif), faute d'annotation manuelle : il s'agit donc d'une classification supervisée à **étiquettes faibles** (*weak supervision*). Au-delà de la classification, l'objectif est d'expliquer les sentiments : identifier les thèmes associés aux avis négatifs et suivre leur évolution.

## Critères de succès

- **Critère métier :** identifier au moins 3 causes d'insatisfaction, chacune appuyée par un chiffre et un graphique, et formuler pour chacune une recommandation à La Poste Tunisienne.
- **Critère technique :** la métrique principale est le **F1 macro**, car les classes sont déséquilibrées (58 % négatif, 5 % neutre). Une prédiction systématique de la classe majoritaire atteint 58 % d'accuracy mais seulement 0,245 de F1 macro : c'est la référence à dépasser nettement. Objectifs proposés : **F1 macro ≥ 0,60** et **rappel de la classe Négatif ≥ 0,85**, pour ne pas manquer les plaintes. Ces cibles sont à valider avec l'équipe.

## Risques

- **Biais d'auto-sélection :** les avis écrits ont une moyenne de 2,57 contre 3,81 pour l'ensemble des notes ; les conclusions décrivent les utilisateurs qui s'expriment, pas tous les utilisateurs.
- **Déséquilibre des classes :** la classe Neutre ne représente que 5,4 % des avis (107) ; un modèle peut l'ignorer tout en affichant une bonne accuracy.
- **Étiquettes imparfaites :** la note ne reflète pas toujours le texte (ex. « Efficace » noté 2★).
- **Langues mélangées :** français, arabe, anglais et probablement du derja ; la langue de collecte ne correspond pas toujours à la langue du texte.
- **Données partielles :** version inconnue pour 21,5 % des avis ; environ 20 avis par mois seulement, d'où une analyse temporelle par trimestre.
