# Kits Snowflake CrossLab — Finance & Industry

Deux kits prêts à préparer un atelier Fabric × Snowflake sur les scénarios synthétiques CrossLab : **un kit Finance** et **un kit Industry (Refinery)**. Le déroulé reprend la structure de la préparation Snowflake Retail et de son atelier participant de 90 minutes.

## Kits

- [`kits/CrossLab-Finance-Snowflake.zip`](kits/CrossLab-Finance-Snowflake.zip) — dépenses, budget/réalisé et analyse du dépassement.
- [`kits/CrossLab-Industry-Snowflake.zip`](kits/CrossLab-Industry-Snowflake.zip) — performance de production, déficit d’unités bonnes et rejets.

Chaque archive contient une fiche d’atelier, un guide opérateur, un parcours participant, cinq CSV synthétiques, les scripts SQL d’installation/chargement/contrôle, un modèle sémantique en étoile, un agent Snowflake Cortex natif et des modèles optionnels pour OneLake/Iceberg et MCP.

## Guides de fonctionnement et d’usage

- [Présentation en ligne — slides interactives](https://cyphou.github.io/Fabric-Snowflake/docs/use-cases-slides.html) · [source HTML](docs/use-cases-slides.html) : cadre et bandeau de marque inspirés du deck Retail, avec logos officiels Microsoft Fabric et Snowflake hébergés localement ([sources et crédits](docs/assets/README.md)). Flèches/Page Up/Page Down pour avancer, `F` pour plein écran et `P` pour imprimer en PDF.
- [Préparation opérateur](docs/preparation-snowflake.md) : responsabilités, installation des données natives, vérification Cortex et contrôles distincts Iceberg/MCP.
- [Parcours participant](docs/participant.md) : trois parcours de 90 minutes, **Retail**, **Industry/Refinery** et **Finance**.
- [Fonctionnement du scénario Industry](docs/scenario-industry.md) · [Finance](docs/scenario-finance.md) · [Retail](docs/scenario-retail.md) : placement des données, flux bidirectionnels cibles, agents et contrôles de chaque frontière.
- Le scénario Retail correspond au lab Retail existant et utilise ses propres scripts, assets RTI, tables, miroir et routeur Foundry. Il est décrit dans le [guide Retail officiel](https://marc-hadjeje.github.io/lab-snowflake/participant.html) ; il n’est pas contenu dans les deux ZIP de ce dépôt.
- Architecture cible demandée : **Industry** est principalement Fabric avec CRM Snowflake ; **Finance** est principalement Snowflake avec le self-service Fabric (dont SharePoint). Les propriétaires doivent confirmer systèmes maîtres, clés de rapprochement, classification et flux autorisés.
- Les kits Finance/Industry sont des snapshots synthétiques pour tester Snowflake, pas les data products métier complets. Les références OneLake/MCP pointent sur le workspace group 01 indiqué dans la fiche ; les liens des autres groupes demandent un scope explicite.

L’alignement au cadre [Microsoft × Snowflake Retail](https://retail-simulator-swc-412553.azurewebsites.net/labs/Microsoft-Snowflake-Cross-Lab.html#cross-lab-environments) porte sur le mode opératoire : environnements par industrie, assets préprovisionnés, rôles participants, tests de connexions et agents spécialistes réunis seulement avec un orchestrateur approuvé. La distribution des données suit ensuite le domaine : **Industry → Fabric, CRM → Snowflake** ; **Finance → Snowflake, self-service/SharePoint → Fabric**. Ce sont les architectures métier fournies pour cadrage ; les archives seules ne prouvent ni le provisioning ni les ponts.

## Démarrage

1. Télécharger **une seule** archive, correspondant au domaine du groupe.
2. Suivre `preparation-snowflake.md` avant l’atelier : vérifier le compte et le rôle Snowflake, créer le warehouse dédié, la base et le stage, charger les CSV, puis contrôler les cardinalités et le résultat métier.
3. Le script `02_upload_cli.sql` est propre au poste qui a créé le kit. Après extraction sur un autre ordinateur, exécuter `python -B prepare_upload.py`, puis lancer le SQL produit avec Snowflake CLI. Snowsight peut aussi téléverser les fichiers manuellement au stage.
4. Suivre `participant.md` pendant l’atelier : observer Fabric et le rapport Power BI, comparer le snapshot Snowflake, puis distinguer la lecture OneLake via Iceberg de l’appel au Data Agent publié par MCP.

## Périmètre et état

Les archives Finance et Industry sont liées aux Lakehouses et Data Agents de référence **group 01**. Ne pas exécuter leurs modèles OneLake/MCP sur les groupes 02/03 sans remplacer et vérifier explicitement les IDs, autorisations, endpoint et chemins de métadonnées correspondants.

Les CSV sont synthétiques. Les scripts sont des livrables d’atelier ; ils n’ont pas été exécutés contre un compte Snowflake. Aucun warehouse, rôle, consentement, volume OneLake, miroir Fabric, OAuth ou connecteur MCP n’est créé ou accordé par ce dépôt. Les parcours Iceberg et MCP restent optionnels et doivent être validés séparément par les administrateurs des deux plateformes. Ne pas placer de secret, jeton ou consentement dans le dépôt.

Références : [préparation Retail](https://marc-hadjeje.github.io/lab-snowflake/preparation-snowflake.html) · [atelier participant Retail](https://marc-hadjeje.github.io/lab-snowflake/participant.html) · [Snowflake avec Iceberg dans OneLake](https://learn.microsoft.com/en-us/fabric/onelake/onelake-iceberg-snowflake) · [Data Agent Fabric via MCP](https://learn.microsoft.com/en-us/fabric/data-science/data-agent-mcp-server).
