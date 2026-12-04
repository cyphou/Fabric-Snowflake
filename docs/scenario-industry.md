# Scénario Industry (Refinery) — fonctionnement et frontières des flux

<p><img src="assets/Fabric-official.svg" alt="Microsoft Fabric" height="38"> &nbsp; <strong>OPÉRATIONS</strong> &nbsp; ⇄ &nbsp; <img src="assets/Snowflake-official.png" alt="Snowflake" height="30"> &nbsp; <strong>CRM</strong></p>

L’architecture cible suit le principe du [Track Retail](https://retail-simulator-swc-412553.azurewebsites.net/labs/Microsoft-Snowflake-Cross-Lab.html) mais inverse le système maître du scénario : **la majorité des données opérationnelles Industry est dans Fabric ; le CRM est dans Snowflake**. Il faut confirmer cette répartition, les propriétaires, tables, champs, fréquence et autorisations auprès des équipes avant de déclarer les flux en service.

## Architecture logique

```mermaid
flowchart LR
    subgraph F[Microsoft Fabric · système opérationnel]
        OPS[Sources opérationnelles Industry] --> FABRIC[Lakehouse + pipeline + modèle en étoile]
        FABRIC --> PBI[Rapport Power BI Industry]
        FABRIC --> FDA[Data Agent Fabric · production]
        MIRROR[Mirrored database CRM ciblée]
        MIRROR --> MODEL[Modèle ou agent Fabric combiné]
    end
    subgraph S[Snowflake · source CRM]
        CRM[CRM gouverné] --> SNOW[Tables CRM autorisées]
        SNOW --> SEM[Semantic view CRM]
        SEM --> CORTEX[Cortex Agent CRM]
    end
    SNOW -.->|miroir facultatif, approuvé| MIRROR
    FABRIC -.->|lecture OneLake / Iceberg| SFREAD[Contexte production dans Snowflake]
    FDA --> ROUTER[Orchestrateur approuvé]
    CORTEX --> ROUTER
    classDef fabric fill:#073f3b,stroke:#36cbb4,color:#f3f7fc,stroke-width:2px
    classDef snow fill:#102f52,stroke:#38b5ee,color:#f3f7fc,stroke-width:2px
    classDef bridge fill:#443718,stroke:#ffcc70,color:#fff2cf,stroke-dasharray:6 4
    class OPS,FABRIC,PBI,FDA,MIRROR,MODEL fabric
    class CRM,SNOW,SEM,CORTEX,SFREAD snow
    class ROUTER bridge
```

Fabric demeure le système maître opérationnel pour production, lignes, shifts, dates et mesures. Snowflake demeure le système CRM. Si une question exige la relation d’un client avec un incident, un ordre, une ligne ou une période de production, le métier doit valider la clé de rapprochement et l’éligibilité des données CRM avant de choisir le pont. Un miroir CRM ne porte que les tables/champs minimaux vers Fabric ; le chemin Iceberg est une lecture Snowflake de tables Fabric publiées. Aucune flèche pointillée n’est activée par la seule présence de ce schéma.

Le Data Agent Fabric et le Cortex Agent CRM gardent des responsabilités séparées. L’orchestrateur approuvé peut router une demande à l’un ou aux deux ; ses traces doivent prouver les appels et les sources. Un appel MCP autonome au Data Agent Fabric est encore un autre client et protocole : ce n’est ni le miroir ni une requête SQL Snowflake.

## Grain, modèle et résultat attendu

- Fait : `operations.DemoShiftPerformance`, grain date de production × ligne × shift, 1 512 observations.
- Dimensions : Date (56 valeurs), Line (9), Shift (3), Product (10) ; quatre relations actives filtrent le fait. `PlantId` est un attribut de Line.
- Période : `ProductionDate >= 2026-11-23 AND ProductionDate < 2026-11-30`.
- Calcul : bonnes unités = produites − rejetées ; déficit = planifiées − bonnes = gap de production + rejets.
- Référence : `P02-L03`, 14 103 planifiées, 10 259 bonnes ; déficit 3 844 = 3 259 de gap + 585 rejets.

Ce résultat valide le scénario de production synthétique CrossLab, pas une analyse CRM. L’architecture métier CRM+Industry a besoin de ses propres tables et d’une clé de rapprochement approuvée ; ces éléments ne sont pas contenus dans le ZIP.

## Opération Snowflake native

1. Vérifier la fiche et le compte cible. Sous le rôle opérateur, lancer `00_create_warehouse.sql`, puis `01_setup.sql`. Le warehouse est XSMALL, suspendu à la création et à suspension automatique courte ; ce n’est pas un budget plafond.
2. Téléverser les cinq CSV à la racine du stage. Utiliser l’interface de stage Snowsight ou regénérer le SQL local avec `prepare_upload.py`, puis Snowflake CLI. Confirmer les noms au `LIST`.
3. Lancer `02_load.sql` et inspecter les cinq sorties `COPY INTO`. Puis exécuter `03_validate_native.sql` : effectifs, clés, orphelins et réponse exacte doivent concordant avec la fiche. Pas de rechargement forcé.
4. Lancer `04_semantic_view.sql`, `05_cortex.sql` et valider avec `06_validate_cortex.sql` sous l’identité participant. Contrôler le SQL réellement exécuté par Cortex Analyst.

## Ponts possibles — à approuver et tester séparément

**Snowflake lit les tables opérationnelles Fabric.** Contrôler dans Fabric les logs de conversion Iceberg et relever les versions réelles des métadonnées. L’administrateur approuve l’identité Snowflake, la portée en lecture et les réglages réseau/tenant. Vérifier comptes, types, agrégats et dates dans les deux plateformes. Le `DemoShiftPerformance` du kit natif est une copie synthétique de référence ; il ne prouve pas une connexion live au Lakehouse.

**Fabric reçoit le contexte CRM Snowflake.** L’administrateur peut préparer une connexion et une base miroir sur un allowlist CRM approuvé. Vérifier les lignes par table, l’état de réplication et le dernier rafraîchissement avant d’ajouter ces tables à un modèle/Data Agent. Ne pas miroir toute la base CRM et ne pas ajouter les tables sans clé ou usage validé.

## Agents réunis — une autre intégration

Tester d’abord le Data Agent Fabric contre son fait de production et le Cortex Agent Snowflake contre ses seules tables CRM. Puis utiliser l’orchestrateur autorisé pour une question croisée ; vérifier ses deux appels, les mêmes périodes et la jointure métier. Le test doit démontrer qu’aucun agent ne s’attribue les données de l’autre.

Le modèle `12_fabric_mcp_connector.sql.template` est seulement une expérience Cortex vers MCP Fabric : désactivé et non validé. Il nécessite un examen OAuth/Entra par les deux administrateurs et un test séparé sous un rôle pilote. Il ne remplace ni l’orchestrateur, ni les appels séparés des agents, ni le miroir CRM.
