# Kits Snowflake CrossLab — Finance & Industry

<p align="center">
	<img src="docs/assets/Snowflake-official.png" alt="Snowflake" height="42">
	&nbsp;&nbsp;&nbsp;
	<img src="docs/assets/Fabric-official.svg" alt="Microsoft Fabric" height="52">
</p>

Deux kits prêts à préparer un atelier Fabric × Snowflake sur les scénarios synthétiques CrossLab : **un kit Finance** et **un kit Industry (Refinery)**. Le déroulé reprend la structure de la préparation Snowflake Retail et de son atelier participant de 90 minutes.

**Page d’entrée GitHub Pages :** [Fabric × Snowflake — ateliers participants](https://cyphou.github.io/Fabric-Snowflake/).

## Guide utilisateur

**Vous participez à l’atelier ?** Choisissez votre parcours participant de 90 minutes : [Finance](https://cyphou.github.io/Fabric-Snowflake/docs/participant-finance.html) · [Industry / Refinery](https://cyphou.github.io/Fabric-Snowflake/docs/participant-industry.html) · [Retail officiel](https://marc-hadjeje.github.io/lab-snowflake/participant.html). Finance et Industry contiennent chacun deux captures réelles de leur workspace et de leur rapport Power BI group 01, prises le 15 décembre 2026 ; les résultats marqués dans ces rapports sont synthétiques. Le [guide d’entrée](https://cyphou.github.io/Fabric-Snowflake/docs/participant.html) aide à choisir le parcours. Pour préparer l’atelier, utilisez le [guide organisateur Snowflake](https://cyphou.github.io/Fabric-Snowflake/docs/preparation-snowflake.html).

## Kits

- [`kits/CrossLab-Finance-Snowflake.zip`](kits/CrossLab-Finance-Snowflake.zip) — dépenses, budget/réalisé et analyse du dépassement.
- [`kits/CrossLab-Industry-Snowflake.zip`](kits/CrossLab-Industry-Snowflake.zip) — performance de production, déficit d’unités bonnes et rejets.

Chaque archive contient une fiche d’atelier, un guide opérateur, un parcours participant, cinq CSV synthétiques, les scripts SQL d’installation/chargement/contrôle, des clés primaires déclaratives alignées sur le manifeste de l’étoile, un script de création d’agent Snowflake Cortex natif et des modèles optionnels pour OneLake/Iceberg et MCP. Retail fournit ses tables avec PK ; CrossLab déclare aussi explicitement les clés physiques des nouvelles tables Fact/Dimension. Chez Snowflake, ces PK standard documentent l’unicité et ne sont pas un mécanisme d’application comme dans une base OLTP : les scripts de recette contrôlent également doublons et orphelins.

## Architecture par use case

```mermaid
flowchart LR
	subgraph R[Retail · référence]
		RF[Fabric · RTI et Data Agent] -->|ventes OneLake / Iceberg| RS[Snowflake · contexte objectifs]
		RS -->|miroir ciblé| RF
		RF --> RA[Hôte commun · agents Fabric + Cortex]
		RS --> RA
	end
	subgraph I[Industry · cible à valider]
		IF[Fabric · opérations] --> IA[Data Agent Industry]
		IS[Snowflake · CRM] --> IC[Cortex CRM]
		IA --> IH[Orchestrateur approuvé]
		IC --> IH
	end
	subgraph FN[Finance · cible à valider]
		FS[Snowflake · Finance] --> FC[Cortex Finance]
		SP[SharePoint approuvé] --> FF[Fabric · self-service]
		FF --> FA[Data Agent self-service]
		FC --> FH[Orchestrateur approuvé]
		FA --> FH
	end
	classDef fabric fill:#073f3b,stroke:#36cbb4,color:#f3f7fc,stroke-width:2px
	classDef snow fill:#102f52,stroke:#38b5ee,color:#f3f7fc,stroke-width:2px
	classDef bridge fill:#443718,stroke:#ffcc70,color:#fff2cf,stroke-dasharray:6 4
	class RF,IF,IA,FF,FA,SP fabric
	class RS,IS,IC,FS,FC snow
	class RA,IH,FH bridge
```

Les flèches représentent des flux proposés : **les pointillés/bridges et les accès inter-agents ne sont pas déclarés déployés** sans test et approbation par les owners. Les archives restent des exemples synthétiques ; Retail s’appuie sur son environnement et son dépôt spécifiques.

## Guides de fonctionnement et d’usage

- [Présentation en ligne — slides interactives](https://cyphou.github.io/Fabric-Snowflake/docs/use-cases-slides.html) · [source HTML](docs/use-cases-slides.html) : cadre et bandeau de marque inspirés du deck Retail, avec logos officiels Microsoft Fabric et Snowflake hébergés localement ([sources et crédits](docs/assets/README.md)). Flèches/Page Up/Page Down pour avancer, `F` pour plein écran et `P` pour imprimer en PDF.
- **Guides participants (90 min)** : [Finance](https://cyphou.github.io/Fabric-Snowflake/docs/participant-finance.html) et [Industry/Refinery](https://cyphou.github.io/Fabric-Snowflake/docs/participant-industry.html), avec captures réelles du Task Flow et du rapport Power BI group 01 ; [page pour choisir son parcours](https://cyphou.github.io/Fabric-Snowflake/docs/participant.html) · [source Finance](https://github.com/cyphou/Fabric-Snowflake/blob/main/docs/participant-finance.md) · [source Industry](https://github.com/cyphou/Fabric-Snowflake/blob/main/docs/participant-industry.md).
- **Guide organisateur** : [ouvrir la préparation Snowflake](https://cyphou.github.io/Fabric-Snowflake/docs/preparation-snowflake.html) · [source Markdown](https://github.com/cyphou/Fabric-Snowflake/blob/main/docs/preparation-snowflake.md) : responsabilités, installation des données natives, vérification Cortex et contrôles distincts Iceberg/MCP.
- Fonctionnement des scénarios : [Industry](https://cyphou.github.io/Fabric-Snowflake/docs/scenario-industry.html) · [Finance](https://cyphou.github.io/Fabric-Snowflake/docs/scenario-finance.html) · [Retail](https://cyphou.github.io/Fabric-Snowflake/docs/scenario-retail.html) : placement des données, flux bidirectionnels cibles, agents et contrôles de chaque frontière.
- Le scénario Retail correspond au lab Retail existant et utilise ses propres scripts, assets RTI, tables, miroir et routeur Foundry. Il est décrit dans le [guide Retail officiel](https://marc-hadjeje.github.io/lab-snowflake/participant.html) ; il n’est pas contenu dans les deux ZIP de ce dépôt.
- Architecture cible demandée : **Industry** est principalement Fabric avec CRM Snowflake ; **Finance** est principalement Snowflake avec le self-service Fabric (dont SharePoint). Les propriétaires doivent confirmer systèmes maîtres, clés de rapprochement, classification et flux autorisés.
- Les kits Finance/Industry sont des snapshots synthétiques pour tester Snowflake, pas les data products métier complets. Les références OneLake/MCP pointent sur le workspace group 01 indiqué dans la fiche ; les liens des autres groupes demandent un scope explicite.

L’alignement au cadre [Microsoft × Snowflake Retail](https://retail-simulator-swc-412553.azurewebsites.net/labs/Microsoft-Snowflake-Cross-Lab.html#cross-lab-environments) porte sur le mode opératoire : environnements par industrie, assets préprovisionnés, rôles participants, tests de connexions et agents spécialistes réunis seulement avec un orchestrateur approuvé. La distribution des données suit ensuite le domaine : **Industry → Fabric, CRM → Snowflake** ; **Finance → Snowflake, self-service/SharePoint → Fabric**. Ce sont les architectures métier fournies pour cadrage ; les archives seules ne prouvent ni le provisioning ni les ponts.

### Utiliser la présentation

- Sur ordinateur, utiliser les boutons ou les flèches/Page Up/Page Down hors du sommaire. Dans le sommaire, les touches conservent leur comportement natif ; Espace/Entrée activent normalement le bouton sélectionné. Les raccourcis du navigateur ne sont pas interceptés.
- Sur mobile, le sommaire et le bouton de thème sont placés sous les logos. Les slides longues défilent verticalement depuis leur début ; les commandes précédente/suivante restent dans le bandeau inférieur.
- Pour imprimer ou enregistrer en PDF, utiliser `P` hors d’un contrôle de saisie ou l’impression du navigateur. La mise en page prévoit **A4 paysage, une slide par page**, sans bandeaux de navigation ni conteneur tronquant le contenu.

**Recette locale — 5 décembre 2026 :** huit tests passent. Les 14 slides ont été contrôlées à 320×568, 390×844, 768×1024, 1280×720, 1366×768 et 1440×900 : commandes accessibles, débuts de contenu non tronqués et aucun défilement nécessaire sur les résolutions de présentation testées. Le défilement des slides longues sur mobile est volontaire. Un export Edge avec profil isolé a produit 14 pages A4 paysage ; les contrôles clavier et les deux logos ont aussi été vérifiés. Cette recette porte sur la présentation, pas sur les connexions ou le provisioning Snowflake/Fabric.

## Démarrage

1. Télécharger **une seule** archive, correspondant au domaine du groupe.
2. Suivre `preparation-snowflake.md` avant l’atelier : vérifier le compte et le rôle Snowflake, faire approuver le warehouse dédié et son coût avant sa création, préparer la base et le stage, charger les CSV, puis contrôler les cardinalités et le résultat métier. L’emploi d’un warehouse existant exige d’adapter et de vérifier les références du kit.
3. Le script `02_upload_cli.sql` est propre au poste qui a créé le kit. Après extraction sur un autre ordinateur, exécuter `python -B prepare_upload.py`, puis lancer le SQL produit avec Snowflake CLI. Snowsight peut aussi téléverser les fichiers manuellement au stage.
4. Suivre `participant.md` pour choisir le parcours ; les ZIP embarquent chacun le guide Finance ou Industry adapté aux captures et liens group 01.

## Périmètre et état

Les archives Finance et Industry sont liées aux Lakehouses et Data Agents de référence **group 01**. Ne pas exécuter leurs modèles OneLake/MCP sur les groupes 02/03 sans remplacer et vérifier explicitement les IDs, autorisations, endpoint et chemins de métadonnées correspondants.

Les CSV sont synthétiques. Les scripts sont des livrables d’atelier ; ils n’ont pas été exécutés contre un compte Snowflake. Aucun warehouse, rôle, consentement, volume OneLake, miroir Fabric, OAuth ou connecteur MCP n’est créé ou accordé par ce dépôt. Les parcours Iceberg et MCP restent optionnels et doivent être validés séparément par les administrateurs des deux plateformes. Ne pas placer de secret, jeton ou consentement dans le dépôt.

## Maintenance des kits

Les SQL et les données de référence sont stockés dans les archives ; les guides sources sont dans `docs/`. Après modification des guides, exécuter `python -B scripts/package_docs.py` pour les recopier dans les deux ZIP. Le script `python -B scripts/declare_primary_keys.py` finalise les PK, les relations et les validations SQL des deux archives. Exécuter ensuite `python -B -m unittest discover -s tests -p 'test_*.py' -v` : les tests contrôlent notamment la synchronisation des guides, l’intégrité des ZIP et les résultats métier calculés sur les CSV. Ces contrôles locaux ne remplacent pas une validation dans Snowflake avec le rôle participant, notamment dans le Playground Cortex.

Références : [préparation Retail](https://marc-hadjeje.github.io/lab-snowflake/preparation-snowflake.html) · [atelier participant Retail](https://marc-hadjeje.github.io/lab-snowflake/participant.html) · [Snowflake avec Iceberg dans OneLake](https://learn.microsoft.com/en-us/fabric/onelake/onelake-iceberg-snowflake) · [Data Agent Fabric via MCP](https://learn.microsoft.com/en-us/fabric/data-science/data-agent-mcp-server).
