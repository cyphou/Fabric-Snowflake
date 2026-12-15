# Guide participant Industry / Refinery — Fabric et Snowflake · 90 min

<p><img src="assets/Fabric-official.svg" alt="Microsoft Fabric" height="40"> &nbsp; <strong>+</strong> &nbsp; <img src="assets/Snowflake-official.png" alt="Snowflake" height="30"></p>

**Fil rouge :** quelle ligne manque le plus sa cible d’unités bonnes, et cette perte vient-elle du volume ou des rejets ? Ce parcours reprend la forme du [tutoriel Retail de référence](https://marc-hadjeje.github.io/lab-snowflake/participant.html), mais suit le placement Industry : données opérationnelles dans Fabric, CRM dans Snowflake.

> Les deux captures intégrées sont des **captures réelles du workspace Refinery 01**, prises le 15 décembre 2026 ; le rapport porte le libellé *Synthetic scenario*. Elles montrent le Task Flow et le rapport Power BI. Le kit Snowflake est une démonstration hors ligne ; aucune connexion CRM/OneLake n’est montrée ni impliquée.

## Déroulé

| Étape | Durée | Résultat attendu |
| --- | ---: | --- |
| Accès et question métier | 5 min | Groupe, rôle, période et unités confirmés |
| Task Flow et grain du fait | 10 min | Retrouver table, modèle et rapport locaux |
| Rapport Power BI Refinery | 20 min | Classer les lignes et lire le déficit d’unités bonnes |
| Vérification SQL du kit Snowflake | 25 min | Décomposer le déficit avec la même période |
| Data Agent, s’il est publié | 20 min | Comparer réponse et source du fait |
| Restitution et cible CRM | 10 min | Séparer le résultat démo des ponts à valider |
| **Total** | **90 min** | |

## Avant de commencer · 5 min

- Ouvrez la fiche de votre groupe. Les liens et captures ci-dessous correspondent au **groupe de référence `wks_refinery_group_01`** ; les groupes 02/03 utilisent leurs propres éléments.
- La fenêtre de démo est du **23 novembre inclus au 30 novembre exclu 2026**. L’unité est le nombre entier d’unités produites.
- Le kit Snowflake ne contient aucun CRM. Ne créez pas de compte, de consentement ou de connexion pendant l’atelier ; demandez au responsable en cas de refus.

```mermaid
flowchart LR
    Q[Question good units] --> T[Task Flow Refinery]
    T --> P[Rapport par ligne]
    P --> S[Référence SQL du kit]
    S --> A[Agent publié si disponible]
    A --> R[Restitution et limites]
```

## 1. Suivre le Task Flow et trouver le fait · 10 min

<figure><a href="assets/workshop/industry-taskflow.png"><img src="assets/workshop/industry-taskflow.png" alt="Capture réelle du Task Flow CrossLab Refinery du groupe 01 avec cinq étapes reliées" loading="eager" width="1280" style="max-width:100%;height:auto"></a><figcaption>Capture réelle du workspace Refinery 01. Les titres de certaines cartes sont abrégés par l’interface ; le guide les donne en entier. Les flèches ne déclenchent pas de traitements.</figcaption></figure>

Ouvrez [wks_refinery_group_01](https://app.powerbi.com/groups/c7fb5dc9-df36-45e4-b955-809aeff196c1/list?ctid=51336baf-4969-42f8-9001-867d642703c5), puis suivez les cinq cartes : **01 Start with the question**, **02 Load the inputs**, **03 Verify the data**, **04 Review the KPIs**, **05 Ask the Data Agent**. Les deux fichiers CSV nourrissent un notebook Python et un pipeline déjà préparés ; le Task Flow est une carte et n’exécute rien.

Dans **IndustryPipelineDemoLakehouse**, le fait est `operations.DemoShiftPerformance`, au grain **date de production × ligne × shift**. Les dimensions du modèle Direct Lake sont Date (56 valeurs), Line (9), Shift (3) et Product (10). `PlantId` est un attribut de Line, pas une clé de jointure supplémentaire.

## 2. Lire le rapport Power BI · 20 min

<figure><a href="assets/workshop/industry-report-overview.png"><img src="assets/workshop/industry-report-overview.png" alt="Capture réelle du rapport IndustryShiftPerformanceOverview : KPI de production et qualité, écart de production, rejets et déficit par ligne" loading="eager" width="1600" style="max-width:100%;height:auto"></a><figcaption>Capture réelle du rapport IndustryShiftPerformanceOverview, workspace Refinery 01. Le libellé du rapport précise que le scénario et ses volumes sont synthétiques.</figcaption></figure>

Ouvrez le [rapport Industry 01](https://app.powerbi.com/groups/c7fb5dc9-df36-45e4-b955-809aeff196c1/reports/4bf06ae4-e6fd-40ee-8f2f-f0f3ccca7d38?ctid=51336baf-4969-42f8-9001-867d642703c5). Les KPI observés sur la capture sont : plan **133 376**, bonnes **119 558**, déficit **13 818** et rejets **4 500**. Le tableau est trié par déficit décroissant ; `P02-L03` est en tête.

Pour cette ligne, vérifiez les colonnes du tableau : plan **14 103**, bonnes **10 259**, gap de production **3 259**, rejets **585**, déficit **3 844**. La production brute est **10 844** ; on retire les rejets pour obtenir les bonnes unités. Le déficit décrit un écart, il n’en explique pas la cause opérationnelle.

## 3. Contrôler le kit SQL Snowflake · 25 min, si l’organisateur l’a préparé

Le ZIP Industry fournit un snapshot synthétique indépendant pour répéter les contrôles Snowflake/Cortex. Il ne contient pas les données d’usine réelles. Un compte, un rôle et un warehouse doivent avoir été installés et vérifiés par l’organisateur avant l’atelier. Sinon, passez directement au Data Agent Fabric et inscrivez la partie Snowflake « non testée ».

Dans le schéma `KIT` de `CROSSLAB_REFINERY_G01`, vérifiez les cardinalités : fait 1 512, Date 56, Line 9, Shift 3, Product 10. Puis exécutez la référence de la semaine :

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

Résultat attendu : **P02-L03**, plan 14 103, produit 10 844, rejets 585, bonnes 10 259, gap 3 259, déficit 3 844. `Shortfall = OutputGap + Rejected`. Notez le rôle, l’ID de requête et la période effectivement utilisée.

## 4. Vérifier le Data Agent · 20 min, s’il est publié

Utilisez le lien du **Data Agent publié** communiqué pour votre groupe et posez :

> Which line missed its good-unit target most in the week of November 23, 2026: low output or rejects?

Comparez `P02-L03`, **3 844** unités, et la décomposition au rapport et à la référence SQL. La portée du Data Agent de démo est le fait `operations.DemoShiftPerformance`; la présence des dimensions dans le modèle Power BI ne change pas automatiquement sa source. Utilisez uniquement l’expérience **Published** destinée aux participants. Si le lien ouvre `Draft` ou des commandes d’édition, ne modifiez/publiez pas l’agent ; demandez à l’organisateur et notez l’étape « non testée ».

## 5. Restituer et discuter CRM/OneLake · 10 min

Montrez le rapport Fabric, puis les résultats SQL et agent uniquement s’ils ont été réellement vérifiés. Distinguez l’instantané synthétique du système de production. Dans la cible métier, le CRM est dans Snowflake ; aucune donnée CRM ne figure dans le kit. Une lecture OneLake/Iceberg ou un miroir CRM est une connexion séparée : ne déclarez le pont actif qu’après observation de ses métadonnées, droits, identité et résultat.

Pour les architectures et contrôles détaillés, consultez le [scénario Industry](scenario-industry.html), le [guide organisateur Snowflake](preparation-snowflake.html) et le [tutoriel Retail de référence](https://marc-hadjeje.github.io/lab-snowflake/participant.html).
