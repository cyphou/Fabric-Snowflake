# Guide utilisateur — atelier participant Retail, Industry et Finance

<p><img src="assets/Snowflake-official.png" alt="Snowflake" height="32"> &nbsp; <strong>+</strong> &nbsp; <img src="assets/Fabric-official.svg" alt="Microsoft Fabric" height="42"></p>

Ce guide reprend le format d’animation du [lab Retail](https://marc-hadjeje.github.io/lab-snowflake/participant.html). Les **trois scénarios sont distincts** : utilisez la fiche et les accès de votre atelier. Les deux ZIP CrossLab contiennent seulement des exemples Finance et Industry ; les assets Retail proviennent d’un environnement séparé. Aucun parcours n’implique que l’autre système, les tables ou les agents sont déjà connectés.

## Comment lire les visuels

Les quatre écrans Finance/Industry ci-dessous sont des **maquettes annotées**, pas des captures d’une session Power BI, Snowsight ou Cortex. Leurs mesures ont été recalculées depuis les CSV synthétiques livrés ; le navigateur Fabric exige une connexion de groupe et aucun compte Snowflake cible n’est fourni au dépôt. Ouvrez les liens authentifiés de votre fiche à côté du guide et remplacez les repères par les captures de votre propre session seulement si les responsables les autorisent. Les étapes non préparées restent « non testées ».

```mermaid
flowchart LR
	P[Préparer les accès] --> D[Lire les données]
	D --> V[Vérifier la référence]
	V --> A[Interroger les agents séparément]
	A --> J[Question croisée si le pont est validé]
	J --> R[Restituer et tracer]
```

## Avant de commencer

- Ouvrez la fiche de votre groupe. Les comptes, rôles, liens, périodes, objets déjà testés et personne d’assistance doivent y figurer.
- N’entrez aucun mot de passe, token, clé ou consentement dans une page Markdown, un SQL partagé ou le chat.
- N’accordez pas vous-même des droits et ne recréez pas une connexion refusée. Appelez le SE responsable.
- Notez les périodes, fuseaux, unités et sources avant de comparer. Les filtres du rapport ne sont pas automatiquement transmis à un Data Agent ou à Foundry.

# Parcours Retail — observer le live, comparer, puis détailler · 90 min

Ce scénario suit le lab Retail de référence. **Il suppose que le simulateur RTI, le kit Snowflake, les connexions, les raccourcis OneLake, le miroir et les agents ont été préparés par les organisateurs.** Si un élément manque, ne simulez pas le résultat avec les CSV statiques.

Voir aussi [le schéma et les frontières du scénario Retail](scenario-retail.html).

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

Utilisez l’archive [`CrossLab-Industry-Snowflake.zip`](../kits/CrossLab-Industry-Snowflake.zip) comme démonstration Snowflake. Dans l’architecture métier cible, la majorité des données opérationnelles est dans Fabric et le CRM est dans Snowflake. Le ZIP ne contient aucune table CRM. Son instantané de production est synthétique et couvre **le 23 novembre inclus au 30 novembre exclu 2026**. Il n’y a pas de simulateur RTI, de tickets Retail ni de miroir d’objectifs Retail dans ce kit.

Voir aussi [le schéma et la préparation du scénario Industry](scenario-industry.html).

### Écran 1 — ouvrir le parcours et le rapport Fabric

<figure><a href="assets/workshop/industry-report.svg"><img src="assets/workshop/industry-report.svg" alt="Maquette du Task Flow Refinery 01 et du classement synthétique des neuf lignes de production pour la semaine du 23 au 29 novembre 2026" loading="eager" width="1280" style="max-width:100%;height:auto"></a><figcaption>Maquette annotée : Task Flow, période et résultat de référence. Elle n’est pas une capture du rapport Power BI.</figcaption></figure>

Pour le groupe de référence, ouvrez le [portail sécurisé Refinery 01](https://app.powerbi.com/groups/c7fb5dc9-df36-45e4-b955-809aeff196c1/appbackends/7e311c25-07fb-426c-8dfb-ba963a3e52d7?ctid=51336baf-4969-42f8-9001-867d642703c5), puis le [rapport Industry 01](https://app.powerbi.com/groups/c7fb5dc9-df36-45e4-b955-809aeff196c1/reports/4bf06ae4-e6fd-40ee-8f2f-f0f3ccca7d38?ctid=51336baf-4969-42f8-9001-867d642703c5). Ces liens demandent l’accès au tenant CrossLab. Les autres groupes utilisent les liens de leur propre fiche, jamais les liens group 01 d’un autre groupe.

## 1. Se repérer dans Fabric · 15 min

1. Dans le workspace indiqué sur votre fiche, sélectionnez **Task Flow** et suivez les cinq cartes : démarrage, chargement, contrôle des données, KPI, agent. Les flèches sont des repères ; elles ne lancent aucun pipeline.
2. Ouvrez le Lakehouse **IndustryPipelineDemoLakehouse** et repérez `operations.DemoShiftPerformance`. Les dimensions `DimProductionDate`, `DimProductionLine`, `DimProductionShift` et `DimProductionProduct` alimentent le modèle Direct Lake. `PlantId` est un attribut de ligne.
3. Dans le rapport préparé, gardez la période du 23 au 29 novembre 2026 inclus et comparez la ligne, les unités planifiées, produites, bonnes et rejetées. Les montants/volumes affichés par cette démo sont **synthétiques**.
4. Notez la référence avant d’ouvrir un agent : `P02-L03`, 14 103 planifiées, 10 844 produites, 585 rejets et 10 259 bonnes. Le déficit de 3 844 unités se décompose en 3 259 d’écart de production et 585 de rejets.

## 2. Comparer le résultat à Snowflake · 25 min

<figure><a href="assets/workshop/industry-proof.svg"><img src="assets/workshop/industry-proof.svg" alt="Maquette comparant la requête SQL de référence sur le kit Industry et la réponse synthétique de l’agent Fabric" loading="eager" width="1280" style="max-width:100%;height:auto"></a><figcaption>Maquette annotée : contrôle numérique indépendant et périmètre de l’agent. Aucun résultat Snowsight en direct n’est représenté.</figcaption></figure>

Cette étape Snowflake se fait seulement si l’organisateur a installé le kit et fourni un compte, un rôle et un warehouse autorisés. Le kit Finance/Industry est un **instantané de démonstration**, pas la base opérationnelle de Refinery. Vérifiez les cinq comptages : fait (1 512), Date (56), Line (9), Shift (3) et Product (10). Dans le schéma `KIT`, exécutez la référence suivante pour contrôler la semaine ; elle n’active ni lecture OneLake ni accès CRM :

```sql
SELECT LineId,
	   SUM(PlannedUnits) AS Planned,
	   SUM(ProducedUnits) AS Produced,
	   SUM(RejectedUnits) AS Rejected,
	   SUM(ProducedUnits) - SUM(RejectedUnits) AS GoodUnits,
	   SUM(PlannedUnits) - SUM(ProducedUnits) AS OutputGap,
	   SUM(PlannedUnits) - SUM(ProducedUnits) + SUM(RejectedUnits) AS Shortfall
FROM DemoShiftPerformance
WHERE ProductionDate >= '2026-11-23' AND ProductionDate < '2026-11-30'
GROUP BY LineId
ORDER BY Shortfall DESC;
```

Résultat attendu : `P02-L03`, 14 103 planifiées, 10 844 produites, 585 rejetées, 10 259 bonnes et déficit 3 844 = 3 259 de gap + 585 rejets. Vérifiez le rôle, l’ID de requête et la période. Si le Snowflake cible n’a pas été préparé, laissez cette étape « non testée » au lieu de créer un environnement vous-même.

## 3. Comparer avec le Data Agent publié · 20 min

Dans une nouvelle conversation du [Data Agent Refinery 01](https://app.powerbi.com/groups/c7fb5dc9-df36-45e4-b955-809aeff196c1/aiskills/75e5f390-a6ff-4dd7-8c08-c7f0bc5cb477?ctid=51336baf-4969-42f8-9001-867d642703c5), posez : « Which line missed its good-unit target most in the week of November 23, 2026: low output or rejects? » Comparez les valeurs au rapport et à la référence SQL.

L’agent publié de ce groupe démo est borné au fait `operations.DemoShiftPerformance`; le modèle Direct Lake en étoile ne lui ajoute pas automatiquement les dimensions. Inspectez la source/trace accessible et notez si l’agent a justifié le même calcul. La maquette ci-dessus reprend la réponse de référence documentée, pas une capture d’écran.

## 4. OneLake et CRM Industry · 20 min, si les accès sont préparés

La lecture OneLake/Iceberg est une **autre** preuve, facultative : elle exige une conversion Delta réussie, une métadonnée relevée dans Fabric, un accès Snowflake en lecture approuvé et une validation préalable de l’identité et du réseau. Le CRM cible est encore un autre domaine et n’est contenu ni dans le snapshot local, ni dans l’agent de production du groupe.

Si un organisateur a fourni la portée et les tests, comparez une lecture Fabric dans Snowflake, l’agent Cortex CRM et l’agent Fabric **séparément**. Ne joignez pas CRM et production sans clé métier, période, allowlist et trace d’orchestration approuvées. Le connecteur Snowflake Cortex → MCP Fabric reste optionnel et n’est pas configuré par ces kits.

## 5. Comparer et restituer · 10 min

Montrez le rapport Fabric, la sortie SQL Snowflake si elle a réellement été exécutée et la réponse du Data Agent. Alignez semaine, ligne, unité et formule. Notez séparément chaque preuve OneLake/CRM effectivement testée ; sinon, marquez « non testé ». Une valeur identique n’est pas la preuve que les agents ont consulté la même source.

# Parcours Finance — Finance Snowflake, self-service Fabric · 90 min

Utilisez le ZIP [`CrossLab-Finance-Snowflake.zip`](../kits/CrossLab-Finance-Snowflake.zip) pour répéter les contrôles du warehouse, des données synthétiques, de la vue étoile et de Cortex. **Ce ZIP n’est pas le système Finance d’entreprise et ne contient pas les éléments SharePoint self-service.** Dans l’architecture cible, les données du domaine Finance sont gouvernées dans Snowflake ; le self-service est dans Fabric, notamment via une connexion SharePoint approuvée. Le groupe de l’atelier doit fournir une fiche avec le cas, la période, le workspace, les objets, les rôles et les connexions réellement testées.

Voir aussi [l’architecture Finance](scenario-finance.html).

### Écran 1 — ouvrir le parcours et le rapport Finance

<figure><a href="assets/workshop/finance-report.svg"><img src="assets/workshop/finance-report.svg" alt="Maquette du Task Flow Finance 01, de la période Q3 et des écarts synthétiques par site et catégorie" loading="eager" width="1280" style="max-width:100%;height:auto"></a><figcaption>Maquette annotée : rapport du snapshot Finance démo. Les montants ne sont pas ceux d’une entreprise cliente.</figcaption></figure>

Pour le groupe de référence, ouvrez le [portail sécurisé Finance 01](https://app.powerbi.com/groups/f6277b8e-f922-4e27-8352-65665b1657a9/appbackends/15371442-04e9-434c-a396-754c1a44d970?ctid=51336baf-4969-42f8-9001-867d642703c5), puis le [rapport Finance 01](https://app.powerbi.com/groups/f6277b8e-f922-4e27-8352-65665b1657a9/reports/9c11fa1f-a2d5-4fd8-83ad-cc7dbfe1fb7c?ctid=51336baf-4969-42f8-9001-867d642703c5). Les comptes group 02/03 suivent leur propre fiche d’accès.

## 1. Explorer le workspace Finance de démonstration · 15 min

1. Dans le workspace de la fiche, suivez le Task Flow et ouvrez **FinancePipelineDemoLakehouse**. La table de démonstration est `dbo.DemoOperatingSpend`; le pipeline et le notebook chargent deux CSV synthétiques, qui ne contiennent aucune donnée Finance d’entreprise.
2. Ouvrez le rapport Power BI FinanceOperatingSpendOverview. La fenêtre fixe est Q3 civil 2026 : du 1er juillet inclus au 1er octobre exclu, en USD. Repérez les six sites, puis concentrez-vous sur `LO04` et sa ventilation par catégorie.
3. Valeur de référence de la démonstration : `LO04` dépasse le budget de 40 369,14 USD ; Energy & Utilities contribue 26 048,51 USD. Le jeu compte 864 lignes, 24 mois, 6 sites, 6 catégories et 1 devise. `LO04` est un code synthétique, pas une localisation réelle.

## 2. Réconcilier la démonstration Finance avec Snowflake · 20 min

<figure><a href="assets/workshop/finance-proof.svg"><img src="assets/workshop/finance-proof.svg" alt="Maquette comparant le calcul du snapshot Finance dans SQL et le résultat de référence de l’agent Fabric" loading="eager" width="1280" style="max-width:100%;height:auto"></a><figcaption>Maquette annotée : l’agent démo et le kit Snowflake doivent être comparés au même filtre. Aucun SQL Snowflake en direct n’est capturé.</figcaption></figure>

Si l’organisateur a réellement préparé le compte et le rôle du kit Snowflake, contrôlez d’abord les effectifs : fait 864, Mois 24, Site 6, Catégorie 6, Devise 1. La base du kit `CROSSLAB_FINANCE_G01`, schéma `KIT`, est un snapshot synthétique indépendant du système Finance cible. Pour comparer le classement des sites :

```sql
SELECT LocationId,
			 SUM(ActualAmount - BudgetAmount) AS VarianceUsd
FROM DemoOperatingSpend
WHERE MonthStart >= '2026-07-01' AND MonthStart < '2026-10-01'
	AND CurrencyCode = 'USD'
GROUP BY LocationId
ORDER BY VarianceUsd DESC;
```

Pour analyser LO04, ajoutez `AND LocationId = 'LO04'` et regroupez par `SpendCategory`. Vérifiez la requête Analyst, le rôle et les valeurs au centime ; Delta/SQL conserve le type décimal, tandis que le modèle Power BI expose les montants en double. Si Snowflake n’a pas été provisionné par l’organisateur, cette lecture est « non testée ».

## 3. Séparer le Finance cible du snapshot · 25 min

L’architecture métier demandée place Finance dans Snowflake et le self-service, notamment SharePoint, dans Fabric. **Ces sources d’entreprise SharePoint et Finance ne sont pas dans les kits CrossLab et les captures de démonstration ne les représentent pas.** Si une fiche organisateur confirme un site SharePoint, une liste blanche, un rapport et un Data Agent déjà autorisés, ouvrez-les sous le compte participant et notez le site/liste, la date, le périmètre et le propriétaire. Sinon, utilisez ce temps pour comparer avec les propriétaires l’écran attendu, l’allowlist et les critères de recette ; ne créez pas de connexion ou de données fictives.

## 4. Question Finance croisée · 20 min, uniquement si le pont est préparé

Si des agents d’entreprise sont disponibles et prétestés, demandez d’abord séparément l’indicateur Finance et le contexte self-service ; contrôlez leurs sources. Une question combinée n’est permise que via un orchestrateur approuvé, après preuve d’un pont (miroir Finance allowlisté ou lecture OneLake/Iceberg) et d’une clé de rapprochement autorisée. Sans ces preuves, n’inventez pas le résultat : décrivez les deux réponses distinctes et consignez la jointure « non testée ».

## 5. Restituer · 10 min

Présentez une réponse Finance issue de Snowflake, une réponse self-service issue de Fabric/SharePoint, puis la trace d’orchestration éventuelle. Distinguez système maître, copie/miroir, snapshot de démonstration et contenu self-service. Documentez les étapes manquantes comme « non testées ».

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
