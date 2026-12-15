# Guide participant Finance — Snowflake et self-service Fabric · 90 min

<p><img src="assets/Snowflake-official.png" alt="Snowflake" height="30"> &nbsp; <strong>+</strong> &nbsp; <img src="assets/Fabric-official.svg" alt="Microsoft Fabric" height="40"></p>

**Fil rouge :** où se situe le dépassement de dépenses du jeu de démonstration et quel poste le contribue le plus ? Ce parcours suit la forme du [tutoriel Retail de référence](https://marc-hadjeje.github.io/lab-snowflake/participant.html), mais les données Finance CrossLab sont un instantané synthétique.

> Les deux captures intégrées sont des **captures réelles du workspace Finance 01**, prises le 15 décembre 2026 ; le rapport indique lui-même *Synthetic scenario*. Elles documentent le Task Flow et le rapport Power BI. Elles ne montrent ni des comptes Finance d’entreprise, ni SharePoint, ni un écran Snowflake. N’utilisez les liens du groupe 01 que si votre fiche vous attribue cet environnement.

## Déroulé

| Étape | Durée | Résultat attendu |
| --- | ---: | --- |
| Accès et question métier | 5 min | Compte, rôle et périmètre confirmés |
| Task Flow et sources du snapshot | 10 min | Retrouver les étapes sans lancer de pipeline |
| Rapport Power BI Finance | 20 min | Lire Q3, USD et les écarts par site/catégorie |
| Vérification SQL du kit Snowflake | 25 min | Comparer les mêmes mesures aux CSV de démonstration |
| Data Agent, s’il est publié | 20 min | Contrôler sa réponse et sa source |
| Restitution et limites métier | 10 min | Séparer la démo, Finance entreprise et SharePoint |
| **Total** | **90 min** | |

## Avant de commencer · 5 min

- Demandez à l’organisateur le workspace et rapport de **votre groupe**, le rôle et la fiche des accès Snowflake. Les captures suivantes sont celles de **wks_finance_group_01**.
- Le scénario métier cible place Finance dans Snowflake et le self-service (dont SharePoint) dans Fabric. Les kits de ce dépôt **ne contiennent pas** les données Finance d’entreprise ou SharePoint ; ils ne prouvent pas de connexion entre ces systèmes.
- N’entrez pas de mot de passe, token, consentement ou clé dans le guide. En cas d’accès refusé, demandez à l’organisateur ; ne changez pas vous-même les rôles ou les connexions.

```mermaid
flowchart LR
  Q[Question Q3] --> T[Task Flow Finance]
  T --> P[Rapport Power BI]
  P --> S[Référence SQL du kit]
  S --> A[Agent publié si disponible]
  A --> R[Restitution et limites]
```

## 1. Suivre le Task Flow du workspace · 10 min

<figure><a href="assets/workshop/finance-taskflow.png"><img src="assets/workshop/finance-taskflow.png" alt="Capture réelle du Task Flow CrossLab Finance du groupe 01, cinq étapes reliées et question de dépenses synthétiques" loading="eager" width="1280" style="max-width:100%;height:auto"></a><figcaption>Capture réelle du workspace Finance 01. Les libellés des cartes sont abrégés par l’interface ; la liste complète est donnée ci-dessous. Le Task Flow est un plan de navigation et ne déclenche pas d’exécution.</figcaption></figure>

Ouvrez [wks_finance_group_01](https://app.powerbi.com/groups/f6277b8e-f922-4e27-8352-65665b1657a9/list?ctid=51336baf-4969-42f8-9001-867d642703c5). Dans **Task Flow**, suivez ces cinq étapes :

1. **Start with the question** — quel site dépasse le budget au T3 2026 ?
2. **Load the inputs** — consulter le pipeline et le notebook déjà associés ; ne les relancer pas.
3. **Verify the data** — retrouver `dbo.DemoOperatingSpend` dans `FinancePipelineDemoLakehouse`.
4. **Review the KPIs** — ouvrir le rapport et le modèle Finance du même workspace.
5. **Ask the Data Agent** — utiliser seulement l’agent publié attribué par l’organisateur.

## 2. Lire le rapport Power BI · 20 min

<figure><a href="assets/workshop/finance-report-overview.png"><img src="assets/workshop/finance-report-overview.png" alt="Capture réelle du rapport FinanceOperatingSpendOverview : KPI Q3, graphique budget/réel par site et tableau de contributions par catégorie" loading="eager" width="1600" style="max-width:100%;height:auto"></a><figcaption>Capture réelle du rapport FinanceOperatingSpendOverview, workspace group 01. Tous les montants portent le libellé de scénario synthétique ; la table peut défiler.</figcaption></figure>

Ouvrez le [rapport Finance 01](https://app.powerbi.com/groups/f6277b8e-f922-4e27-8352-65665b1657a9/reports/9c11fa1f-a2d5-4fd8-83ad-cc7dbfe1fb7c?ctid=51336baf-4969-42f8-9001-867d642703c5). L’exercice est fixé au **Q3 civil 2026**, en **USD** : du 1er juillet inclus au 1er octobre exclu.

Sur cette capture, les KPI arrondis sont budget **3,39 M$**, réel **3,51 M$**, écart **120,05 k$**, soit **3,5 %**. Le graphique compare le budget et le réel sur les six sites. La première ligne visible du tableau est `LO04 / Energy & Utilities` : cette catégorie contribue **26 048,51 $**, mais elle n’est **pas** le total de l’écart du site. En agrégeant toutes les catégories, la référence est **LO04 : +40 369,14 $**. Utilisez l’identifiant `LO04` ; les sites du jeu sont synthétiques.

La valeur non arrondie du snapshot livré est budget **3 391 222,50 USD**, réel **3 511 274,32 USD** et écart **120 051,82 USD**. Ces totaux sont recalculés depuis les CSV du kit ; l’image garde le format d’affichage abrégé du rapport.

À relever : période, devise, budget, réel, écart total par site, puis détail des catégories. Ne confondez pas une ligne de catégorie du tableau avec l’agrégat du graphique.

## 3. Comparer au kit Snowflake · 25 min, si l’organisateur l’a préparé

Le ZIP Finance contient un **snapshot synthétique indépendant** de `dbo.DemoOperatingSpend`, pas le ledger d’entreprise. Le Snowflake cible doit être préparé avant la séance avec un compte, un rôle et un warehouse approuvés. Sinon, observez les requêtes ci-dessous mais marquez l’étape **non testée** ; n’installez pas le kit vous-même pendant l’atelier.

Dans le schéma `KIT` de `CROSSLAB_FINANCE_G01`, vérifiez les lignes attendues : fait 864, Mois 24, Site 6, Catégorie 6 et Devise 1. Pour recalculer l’écart net par site :

```sql
SELECT LocationId,
       SUM(ActualAmount - BudgetAmount) AS VarianceUsd
FROM DemoOperatingSpend
WHERE MonthStart >= '2026-07-01' AND MonthStart < '2026-10-01'
  AND CurrencyCode = 'USD'
GROUP BY LocationId
ORDER BY VarianceUsd DESC;
```

La première ligne attendue est `LO04`, **40 369,14 USD**. Pour examiner ses contributions :

```sql
SELECT SpendCategory,
       SUM(ActualAmount - BudgetAmount) AS VarianceUsd
FROM DemoOperatingSpend
WHERE MonthStart >= '2026-07-01' AND MonthStart < '2026-10-01'
  AND CurrencyCode = 'USD' AND LocationId = 'LO04'
GROUP BY SpendCategory
ORDER BY VarianceUsd DESC;
```

`Energy & Utilities` contribue **26 048,51 USD**. Conservez les cents : SQL/Delta utilise un type décimal, alors que Power BI expose les montants du modèle en double. Notez le rôle, l’ID de requête et les résultats effectivement lus.

## 4. Vérifier le Data Agent · 20 min, s’il est publié

Dans une nouvelle conversation du **FinanceOperatingSpendDemoAgent** fourni par l’organisateur, demandez :

> Which location overspent most in Q3 2026, and which category should Finance review first?

Comparez la réponse au rapport et à la référence SQL : `LO04`, **40 369,14 USD**, dont **26 048,51 USD** pour Energy & Utilities. Vérifiez la source `dbo.DemoOperatingSpend` et la période. Les liens de l’agent peuvent ouvrir son écran de préparation : utilisez uniquement son expérience **Published** remise pour l’atelier. Si vous voyez `Draft` ou des commandes d’édition, n’éditez pas et ne publiez rien ; demandez à l’organisateur et notez l’étape « non testée ».

## 5. Restituer et séparer les scénarios · 10 min

Présentez les KPI du rapport, l’agrégat `LO04`, puis la contribution `Energy & Utilities` ; montrez les valeurs SQL et la source de l’agent uniquement si ces contrôles ont réellement réussi. Terminez par la frontière métier : le kit vérifie un calcul de dépenses **synthétiques**. Le scénario Finance d’entreprise dans Snowflake et le self-service SharePoint dans Fabric sont distincts et ne sont pas connectés par ce kit.

Pour le détail de la cible et de ses prérequis, consultez le [scénario Finance](scenario-finance.html), le [guide organisateur Snowflake](preparation-snowflake.html) et le [tutoriel Retail de référence](https://marc-hadjeje.github.io/lab-snowflake/participant.html).
