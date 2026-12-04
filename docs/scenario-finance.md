# Scénario Finance — fonctionnement et frontières des flux

<p><img src="assets/Snowflake-official.png" alt="Snowflake" height="30"> &nbsp; <strong>FINANCE</strong> &nbsp; ⇄ &nbsp; <img src="assets/Fabric-official.svg" alt="Microsoft Fabric" height="38"> &nbsp; <strong>SELF-SERVICE / SHAREPOINT</strong></p>

Cette architecture reprend le principe Retail « Fabric détecte et contextualise, Snowflake apporte son expertise, les agents coopèrent », mais respecte le placement indiqué pour Finance : **le domaine financier est dans Snowflake ; le self-service est dans Fabric, avec SharePoint comme une de ses sources**. Il s’agit du scénario cible fourni pour cadrage : les données, connexions, rôles, rapports, agents et flux SharePoint/OneLake doivent être confirmés auprès de leurs propriétaires avant de le déclarer déployé.

## Architecture logique cible

```mermaid
flowchart LR
    subgraph S[Snowflake · système maître Finance]
        FIN[Sources Finance autorisées] --> SN[Données financières gouvernées]
        SN --> SV[Semantic views et métriques Finance]
        SV --> CX[Cortex Agent Finance]
    end
    subgraph F[Microsoft Fabric · self-service]
        SP[SharePoint · contenus autorisés] --> FAB[Connexion et ingestion gouvernées]
        FAB --> LH[Lakehouse · données préparées]
        LH --> SM[Modèle sémantique et rapport]
        SM --> DA[Fabric Data Agent self-service]
        MIR[Mirrored database Finance ciblée] -.-> SM
    end
    SN -.->|miroir Finance autorisé| MIR
    LH -.->|lecture OneLake / Iceberg| SREAD[Contexte self-service dans Snowflake]
    CX --> ROUTER[Orchestrateur approuvé]
    DA --> ROUTER
    classDef fabric fill:#073f3b,stroke:#36cbb4,color:#f3f7fc,stroke-width:2px
    classDef snow fill:#102f52,stroke:#38b5ee,color:#f3f7fc,stroke-width:2px
    classDef bridge fill:#443718,stroke:#ffcc70,color:#fff2cf,stroke-dasharray:6 4
    class SP,FAB,LH,SM,DA,MIR fabric
    class FIN,SN,SV,CX,SREAD snow
    class ROUTER bridge
```

**Sens des données :** le système maître Finance est Snowflake. SharePoint ne devient pas une base financière : ses éléments destinés au self-service sont sélectionnés, contrôlés et préparés dans Fabric. Si une question exige de joindre les deux domaines dans Fabric, l’administrateur Snowflake/Fabric peut mirrorer seulement les tables financières explicitement autorisées. Pour une question pilotée dans Snowflake, Snowflake peut lire les tables Fabric publiées pour le self-service via les métadonnées OneLake/Iceberg. Le miroir et Iceberg sont des ponts indépendants et facultatifs ; ni l’un ni l’autre n’est le Data Agent ou l’orchestrateur.

## Parcours métier proposé

1. Dans Snowflake, Cortex Analyst répond à la question Finance retenue par le métier à partir de la semantic view financière, sous le rôle Snowflake autorisé.
2. Dans Fabric, le rapport/Data Agent répond à la question de self-service à partir des données SharePoint préparées. Vérifier la connexion SharePoint, le propriétaire du site, le périmètre, la classification et les permissions effectives ; n’ingérer que les listes, fichiers et colonnes autorisés.
3. Si la question croise Finance et self-service, récupérer la réponse de chaque spécialiste séparément ou faire router les deux agents par l’hôte approuvé. Vérifier dans la trace les deux appels, les filtres/périodes, les sources et les droits. Ne jamais présenter le résultat d’un seul spécialiste comme une jointure validée.
4. Ne créer le pont de données que si la question le requiert : mirroring Snowflake→Fabric sur une allowlist Finance, ou lecture Snowflake→OneLake d’une table Fabric préparée. Revalider ensuite des résultats de référence des deux côtés.

Le libellé précis des indicateurs, l’autorité des tables Finance et le sens des jointures sont à valider avec le propriétaire Finance. Ne pas inférer de chiffres, de causes, de devise ou de règles de confidentialité à partir du seul modèle de démonstration.

## Relation avec le kit Finance de ce dépôt

[`CrossLab-Finance-Snowflake.zip`](../kits/CrossLab-Finance-Snowflake.zip) est un **kit de démonstration synthétique** pour tester l’installation Snowflake, warehouse, stage, étoile, Cortex Analyst et les procédures optionnelles. Il contient `DemoOperatingSpend` et quatre dimensions produites à partir du même snapshot CrossLab. Il n’est **pas** le système Finance d’entreprise, n’est pas la source de vérité d’actuals/budgets, ne contient pas les données SharePoint et ne prouve aucun flux bidirectionnel.

## Contrôles de livraison

- Vérifier les propriétaires, la classification et les rôles Snowflake/SharePoint/Fabric.
- Tester la connexion SharePoint avec le compte participant et une liste blanche de contenus/colonnes ; tester absence d’accès en dehors du périmètre.
- Faire valider chaque semantic view et chaque mesure Finance par le propriétaire du domaine ; vérifier les requêtes SQL et les résultats de référence.
- Tester indépendamment Data Agent Fabric, Cortex Agent Snowflake, les deux ponts de données éventuels et l’orchestration inter-agents.
- Enregistrer IDs de requêtes et appels, pas les tokens. Un schéma ou un modèle d’architecture est une cible, non une preuve de provisioning.
