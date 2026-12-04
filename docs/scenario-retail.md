# Scénario Retail — fonctionnement et frontières des flux

<p><img src="assets/Fabric-official.svg" alt="Microsoft Fabric" height="38"> &nbsp; <strong>LIVE & OBJECTIFS MIROIR</strong> &nbsp; ⇄ &nbsp; <img src="assets/Snowflake-official.png" alt="Snowflake" height="30"> &nbsp; <strong>CONTEXTE & DÉTAIL</strong></p>

Ce scénario est la référence Retail existante, distincte du kit Industry de ce dépôt. Suivez les [prérequis et IDs groupe](https://marc-hadjeje.github.io/lab-snowflake/participant.html) ainsi que le [guide de préparation Snowflake](https://marc-hadjeje.github.io/lab-snowflake/preparation-snowflake.html). N’utilisez que des environnements déjà approuvés.

## Architecture logique

```mermaid
flowchart LR
    subgraph FAB[Microsoft Fabric · plateforme de départ]
        SIM[Simulateur Retail] --> EV[Eventstream]
        EV --> EH[Eventhouse / RetailOperations]
        EH --> D[Dashboard RTI]
        EH --> LIVE[Data Agent Fabric live]
        EH --> SH[OneLake shortcut / RetailReference]
        PBI[Rapport agrégé préparé] --> SEM[Modèle sémantique agrégé]
        SEM --> FR[Agent Fabric de pilotage]
        MIRROR[Mirrored database ciblée] --> AG[Data Agent RTI + objectifs]
    end
    subgraph SNOW[Snowflake · contexte objectifs et détail]
        SN[Objectifs natifs et historique] --> MIRROR
        SN --> CX[Agent Cortex détaillé]
        SH -.->|lecture seule Iceberg| SREAD[Références tables dans Snowflake]
    end
    LIVE --> F[Routeur Foundry préparé]
    AG --> F
    FR --> F
    CX --> F
    classDef fabric fill:#073f3b,stroke:#36cbb4,color:#f3f7fc,stroke-width:2px
    classDef snow fill:#102f52,stroke:#38b5ee,color:#f3f7fc,stroke-width:2px
    classDef bridge fill:#443718,stroke:#ffcc70,color:#fff2cf,stroke-dasharray:6 4
    class SIM,EV,EH,D,LIVE,SH,PBI,SEM,FR,MIRROR,AG fabric
    class SN,CX,SREAD snow
    class F bridge
```

Le track Retail de référence présente Fabric comme l’environnement de départ : Eventstream, Eventhouse, dashboards, modèle/rapport et agents publiés. Snowflake apporte le contexte synthétique des campagnes/objectifs ainsi que le Cortex détaillé. Les équipes construisent et testent les ponts dans les deux sens : miroir des deux tables d’objectifs vers Fabric, et lecture Snowflake des tables sélectionnées du Lakehouse via OneLake. Le scénario agrégé utilise un **agent Fabric distinct** du Data Agent RTI ; le routeur Foundry peut faire appel aux spécialistes selon la question.

Ces flèches représentent l’architecture de la référence et les opérations décrites par le lab. Pour un atelier donné, le participant doit confirmer la connexion du groupe et son statut dans la fiche ; le schéma n’est pas à lui seul une preuve de déploiement.

## Sources et question métier

- Fabric temps réel : `RetailEvents`, `RetailCatalog`, `RetailStock` et `RetailSales()` dans la base RetailOperations.
- Snowflake natif : `DIM_STORE`, `DIM_PRODUCT`, `CAMPAIGN`, `SALES_TARGET_RATE`, `SALES_HISTORY_HOURLY`.
- Miroir Fabric : sélectionner uniquement `KIT.SALES_TARGET_RATE` et `KIT.DIM_PRODUCT`, sans activer l’inclusion automatique de futures tables.
- Première question : comparer pour Lille les quantités vendues aux objectifs sur la même période.
- Deuxième question : à partir des agrégats d’un rapport préparé, identifier les produits en retard puis retrouver un échantillon de tickets correspondants dans Snowflake.

Les objectifs et l’historique horaire préparés dans Snowflake sont synthétiques. Le rapport agrégé, les agents préparés et les vues du simulateur ont leurs périodes propres. Il faut relever les bornes, le fuseau UTC, les unités et les sources à chaque comparaison. Un mois incomplet ne se compare pas à un objectif mensuel complet ; cinq tickets ne représentent pas le total des ventes.

## Opération de connexion

1. Le SE Snowflake vérifie l’agent natif et la base ; le SE Microsoft vérifie Eventhouse, Lakehouse, rapport et agent dans le workspace réservé.
2. Le SE Snowflake montre les deux tables d’objectif ; le SE Microsoft crée la base miroir avec une connexion Snowflake approuvée et le périmètre de deux tables uniquement.
3. Contrôler chaque table dans le moniteur : statut, lignes (24 et 6), dernier rafraîchissement. Puis ajouter les deux tables à l’agent Retail Live existant en conservant la source RTI.
4. Pour la lecture Snowflake, créer/vérifier les trois raccourcis OneLake, puis volume et tables Iceberg selon les scripts Retail testés. Garder `ALLOW_WRITES = FALSE`. Comparer un événement payé par son EventId et RunId avec `RetailSales()` dans une fenêtre UTC correspondante.
5. Pour le parcours agrégé/détaillé, utiliser les deux spécialistes et le routeur Foundry **déjà préparés** ; vérifier dans la trace qui a répondu à chaque partie.

Aucune étape ne doit être « réparée » en créant un nouveau compte, en accordant des droits plus larges, en recopiant les événements dans des CSV ou en ajoutant des objets Iceberg au miroir. Si une ressource n’existe pas, documenter le blocage et appeler l’organisateur.

## État de ce dépôt

Les fichiers du dépôt fournissent deux archives Snowflake CrossLab : Finance et Industry. **Ils ne livrent pas** le simulateur Retail, les assets Retail Fabric, les scripts SQL Retail, la connexion de mirroring ni le routeur Foundry. Pour les exécuter, utilisez le dépôt et les guides Retail de référence.
