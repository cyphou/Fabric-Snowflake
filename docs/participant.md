# Atelier participant — parcours Industry et Retail

Ce guide reprend le format d’animation du [lab Retail](https://marc-hadjeje.github.io/lab-snowflake/participant.html). Les deux scénarios sont **distincts** : utilisez les liens et la fiche correspondant à l’environnement préparé. Le ZIP Industry ne contient pas les ressources Retail, et les ressources Retail ne valident pas les connexions Industry.

## Avant de commencer

- Ouvrez la fiche de votre groupe. Les comptes, rôles, liens, périodes, objets déjà testés et personne d’assistance doivent y figurer.
- N’entrez aucun mot de passe, token, clé ou consentement dans une page Markdown, un SQL partagé ou le chat.
- N’accordez pas vous-même des droits et ne recréez pas une connexion refusée. Appelez le SE responsable.
- Notez les périodes, fuseaux, unités et sources avant de comparer. Les filtres du rapport ne sont pas automatiquement transmis à un Data Agent ou à Foundry.

# Parcours Retail — observer le live, comparer, puis détailler · 90 min

Ce scénario suit le lab Retail de référence. **Il suppose que le simulateur RTI, le kit Snowflake, les connexions, les raccourcis OneLake, le miroir et les agents ont été préparés par les organisateurs.** Si un élément manque, ne simulez pas le résultat avec les CSV statiques.

Voir aussi [le schéma et les frontières du scénario Retail](scenario-retail.md).

## 1. Observer les ventes et apporter les objectifs · 30 min

1. Ouvrez le workspace et son Task Flow ; repérez RetailLiveEvents, l’Eventhouse RetailOperations, le Lakehouse RetailReference, le dashboard, le modèle et le rapport. Le Task Flow est une carte de navigation, pas une action d’exécution.
2. Dans le dashboard, choisissez Lille et notez la période affichée. Les valeurs sont live : ne comparez pas une fenêtre glissante aux objectifs d’une journée complète.
3. Dans Snowsight, ouvrez `SALES_TARGET_RATE` pour `STORE_ID = LIL` et la campagne `CAMP_LILLE_20261215`, puis `DIM_PRODUCT`. Ces tables contiennent objectifs, rythmes et remises, pas les ventes réalisées.
4. Dans Fabric, créez la base miroir avec la connexion Snowflake approuvée. Sélectionnez **uniquement** `KIT.SALES_TARGET_RATE` et `KIT.DIM_PRODUCT` ; laissez la réplication future automatique désactivée. Ne miroir pas toutes les tables.
5. Dans le moniteur, confirmez que les **deux** tables sont `Running`, avec 24 et 6 lignes respectivement et un rafraîchissement terminé. Un statut général seul ne suffit pas.
6. Ajoutez ces deux tables au Data Agent Retail existant en conservant sa source live KQL et ses fonctions. Publiez après validation par le SE Microsoft.
7. Posez : « Pour Lille, quelles sont les quantités vendues par produit, les objectifs sur la même période et les écarts ? » Vérifiez sources live + miroir, bornes temporelles et unités.

## 2. Lire les ventes Fabric depuis Snowflake · 25 min

1. Avec le SE Microsoft, confirmez les raccourcis OneLake RetailEvents, RetailCatalog et RetailStock dans `RetailReference.Tables/snowflake_live`.
2. Dans Snowsight, le SE Snowflake utilise le rôle et le warehouse préparés, crée le volume de lecture, constate l’identité Snowflake retournée et demande au SE Microsoft de confirmer le consentement et la portée.
3. Créez ou utilisez le catalogue et les références Iceberg selon les scripts validés dans l’environnement. Gardez les écritures désactivées et vérifiez les noms, logs de conversion et versions de métadonnées.
4. Lisez les trois tables et examinez une vente `SaleCompleted`. Relevez son EventId, RunId, Timestamp UTC, StoreId et GrossCents.
5. Dans `RetailOperations`, utilisez `RetailSales()` avec une plage UTC qui encadre cet événement et confirmez les identifiants. Les exemples de dates et IDs dans le guide officiel sont illustratifs : utilisez un événement observé, pas des valeurs recopiées.

Résultat : même événement Fabric lisible côté Snowflake, sans en déduire une réplication complète ou une fraîcheur instantanée.

## 3. Repérer l’écart agrégé · 10 min

Ouvrez le rapport Power BI agrégé préparé, distinct du dashboard RTI. Sur les pages magasins puis produits, choisissez Lille et la période de référence. Notez quantité, objectif, écart et SKU. Il s’agit d’agrégats sur une période définie, pas de tickets détaillés.

## 4. Du rapport aux transactions avec Foundry · 15 min

Utilisez le routeur Foundry et les deux spécialistes préparés par l’organisateur. N’ajoutez pas un agent ou un outil vous-même.

1. Demandez les deux produits les plus en retard à Lille pour la période du rapport ; vérifiez l’appel à l’agent Fabric agrégé.
2. Dans la même conversation, demandez cinq tickets Snowflake pour ces SKU, Lille et la même période ; vérifiez l’appel à Cortex/Snowflake. Cinq tickets représentent un échantillon, pas le total.
3. Dans une nouvelle conversation, demandez les deux réponses ensemble. Vérifiez la trace des deux appels, les SKU, les frontières UTC et les citations.

## 5. Restituer · 10 min

Montrez le dashboard live, les objectifs miroir, un événement Fabric vu dans Snowflake, l’agrégat Power BI et la trace Foundry avec les tickets correspondants. Distinguez les périodes, le total des ventes et l’échantillon de tickets. Signalez toute étape manquante.

# Parcours Industry (Refinery) — même question dans les deux plateformes · 90 min

Utilisez l’archive [`CrossLab-Industry-Snowflake.zip`](../kits/CrossLab-Industry-Snowflake.zip). Son instantané est synthétique et couvre **le 23 novembre inclus au 30 novembre exclu 2026**. Il n’y a pas de simulateur RTI, de tickets Retail ni de miroir d’objectifs Retail dans ce kit.

Voir aussi [le schéma et la préparation du scénario Industry](scenario-industry.md).

## 1. Se repérer dans Fabric · 15 min

Ouvrez le workspace de la fiche, puis le Task Flow, le rapport et le Lakehouse. La table de faits est `operations.DemoShiftPerformance`; le rapport Power BI utilise le modèle Direct Lake en étoile. Les dimensions sont `DimProductionDate`, `DimProductionLine`, `DimProductionShift` et `DimProductionProduct`. `PlantId` est un attribut de ligne. Notez l’objectif de la question et ses dates.

## 2. Lire le même cas dans Snowflake · 25 min

Sous le rôle et le warehouse fournis, ouvrez la base et la vue de référence dans le schéma `KIT`. Examinez le grain date × ligne × shift et demandez à l’agent Cortex natif : « Which line missed its good-unit target most in the week of November 23, 2026: low output or rejects? »

Vérifiez que la réponse suit `GoodUnits = ProducedUnits - RejectedUnits` et `Shortfall = OutputGap + RejectedUnits`. Résultat attendu : `P02-L03`, 14 103 planifiées, 10 259 unités bonnes, déficit 3 844 = gap de production 3 259 + 585 rejets. Une réponse seule ne suffit pas : observez l’appel Analyst et la requête exécutée.

## 3. Lire les tables Fabric par OneLake · 20 min — si le chemin est validé

Cette étape est distincte du snapshot natif. L’organisateur doit avoir vérifié conversion Delta vers Iceberg, dernières métadonnées, réseau, identité et portée de lecture. Dans Snowflake, utilisez les références de `FABRIC_RO`, comparez les comptes et les tables avec la requête SQL Fabric et **n’affirmez pas que les données sont live**. Lisez une ligne de faits et une dimension ; contrôlez fraîcheur et clés.

Si le volume/consentement ou les fichiers de métadonnées n’ont pas été validés avant l’atelier, marquez cette étape « non testée » et passez à l’étape MCP. Ne tentez pas de contourner le refus de sécurité.

## 4. Questionner le Data Agent publié · 20 min

Dans l’interface de l’agent ou avec le client MCP autorisé de la fiche, demandez la même question de production. Vérifiez l’agent, l’outil annoncé, le scope de jeton Fabric et la réponse avec SQL. Le Data Agent de groupe est configuré sur la table de faits ; la présence des dimensions dans le modèle Power BI ne change pas automatiquement son périmètre.

L’interface directe du Data Agent et un client MCP autonome sont des tests séparés. Un connecteur Snowflake Cortex → MCP Fabric est optionnel, désactivé/non validé et ne fait pas partie de cette recette de base.

## 5. Comparer et restituer · 10 min

Montrez le même KPI dans Power BI, la référence native Snowflake, l’éventuelle lecture OneLake et l’éventuelle réponse Data Agent MCP. Assurez-vous que période, ligne, unités et source concordent. Distinguez les tests réussis, non testés et bloqués ; une réponse cohérente ne constitue pas une preuve d’accès à la source attendue.

# Matrice de dépannage

| Symptôme | Vérification à demander au SE |
| --- | --- |
| Lien Fabric ou Snowflake inaccessible | Identité et accès déjà attribués, workspace et compte indiqués sur la fiche. |
| Table OneLake vide ou refusée | Identité externe, consentement, droit sur l’objet exact, conversion Delta→Iceberg, dernière métadonnée et région/réseau. |
| Miroir Retail absent de l’agent | Réplication de chacune des deux tables, Refresh de la source, sélection des tables et publication. |
| Réponses différentes | Même plage temporelle, timezone, filtre store/line, définition des mesures et unités ; exécuter la référence SQL. |
| Agent/MCP indisponible | Vérifier publication, URL depuis l’onglet MCP, scope/token et traces ; marquer non validé, ne pas créer un agent de remplacement. |

## Références Retail

[Préparation organisateur](https://marc-hadjeje.github.io/lab-snowflake/preparation-snowflake.html) · [Parcours participant Retail](https://marc-hadjeje.github.io/lab-snowflake/participant.html) · [Dépôt et scripts Retail](https://github.com/marc-hadjeje/lab-snowflake).
