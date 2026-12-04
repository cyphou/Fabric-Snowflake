# Scénario Industry (Refinery) — fonctionnement et frontières des flux

Ce parcours s’appuie sur l’archive [`CrossLab-Industry-Snowflake.zip`](../kits/CrossLab-Industry-Snowflake.zip). Son référentiel Snowflake est un snapshot synthétique construit à partir des sources qui alimentent le workspace CrossLab Refinery group 01. Les ressources et IDs groupe 02/03 ne sont pas inclus dans cette archive.

## Architecture logique

```mermaid
flowchart LR
    CSV[Deux CSV synthétiques] --> NB[Notebook Python CrossLab]
    NB --> LH[Lakehouse Fabric : fact + 4 dimensions]
    LH --> SM[Modèle Direct Lake en étoile]
    SM --> PBI[Rapport Power BI]
    FACT[DemoShiftPerformance] --> SN[Snowflake KIT : cinq tables natives synthétiques]
    SN --> SV[Vue sémantique Snowflake NATIVE_STAR]
    SV --> CX[Agent Cortex natif / Analyst]
    LH -. lecture optionnelle, Iceberg .-> RO[Snowflake FABRIC_RO]
    AG[Data Agent Fabric publié : table de faits] -. MCP séparé .-> CLIENT[Client MCP autorisé]
    CLIENT -. connecteur Cortex pilote, non validé .-> CX
```

La flèche d’accès OneLake et l’appel MCP sont deux intégrations indépendantes. La première expose des lignes de table par références Iceberg ; le second expose un outil métier qui renvoie une réponse. Le Data Agent Fabric de groupe 01 reste configuré sur la table de faits et n’hérite pas automatiquement des dimensions Power BI.

## Grain, modèle et résultat attendu

- Fait : `operations.DemoShiftPerformance`, grain date de production × ligne × shift, 1 512 observations.
- Dimensions : Date (56 valeurs), Line (9), Shift (3), Product (10) ; quatre relations actives filtrent le fait. `PlantId` est un attribut de Line.
- Période : `ProductionDate >= 2026-11-23 AND ProductionDate < 2026-11-30`.
- Calcul : bonnes unités = produites − rejetées ; déficit = planifiées − bonnes = gap de production + rejets.
- Référence : `P02-L03`, 14 103 planifiées, 10 259 bonnes ; déficit 3 844 = 3 259 de gap + 585 rejets.

## Opération Snowflake native

1. Vérifier la fiche et le compte cible. Sous le rôle opérateur, lancer `00_create_warehouse.sql`, puis `01_setup.sql`. Le warehouse est XSMALL, suspendu à la création et à suspension automatique courte ; ce n’est pas un budget plafond.
2. Téléverser les cinq CSV à la racine du stage. Utiliser l’interface de stage Snowsight ou regénérer le SQL local avec `prepare_upload.py`, puis Snowflake CLI. Confirmer les noms au `LIST`.
3. Lancer `02_load.sql` et inspecter les cinq sorties `COPY INTO`. Puis exécuter `03_validate_native.sql` : effectifs, clés, orphelins et réponse exacte doivent concordant avec la fiche. Pas de rechargement forcé.
4. Lancer `04_semantic_view.sql`, `05_cortex.sql` et valider avec `06_validate_cortex.sql` sous l’identité participant. Contrôler le SQL réellement exécuté par Cortex Analyst.

## Snowflake lit Fabric via OneLake / Iceberg

**Snowflake lit le Lakehouse.** Contrôler dans Fabric les logs de conversion Iceberg et enregistrer le chemin versionné des métadonnées des tables nécessaires. L’administrateur approuve l’identité Snowflake, les réglages tenant/réseau et la lecture du workspace/Lakehouse. Générer les scripts via `prepare_iceberg.py`, puis vérifier les comptes, types, conversions et la même agrégation métier dans Snowflake et Fabric. Le SQL du snapshot `KIT` ne remplace pas ce test live.

## Data Agent Fabric via MCP — une autre connexion

**Un client appelle le Data Agent Fabric.** Utiliser l’URL MCP publiée, le client Streamable HTTP et un token Fabric acquis selon l’autorisation approuvée. Découvrir l’outil et le schéma par le protocole ; comparer sa réponse avec le SQL. Une requête Snowflake `SELECT` ne parle pas MCP.

Le modèle `12_fabric_mcp_connector.sql.template` est seulement une expérience Cortex vers un MCP externe : désactivé et non validé. Il nécessite son propre OAuth/Entra review, les administrateurs des deux produits et une recette sous rôle pilote. Il n’est pas nécessaire pour utiliser Cortex natif, Iceberg, ou un client MCP autonome.
