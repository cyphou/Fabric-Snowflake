# Kits Snowflake CrossLab — Finance & Industry

Deux kits prêts à préparer un atelier Fabric × Snowflake sur les scénarios synthétiques CrossLab : **un kit Finance** et **un kit Industry (Refinery)**. Le déroulé reprend la structure de la préparation Snowflake Retail et de son atelier participant de 90 minutes.

## Kits

- [`kits/CrossLab-Finance-Snowflake.zip`](kits/CrossLab-Finance-Snowflake.zip) — dépenses, budget/réalisé et analyse du dépassement.
- [`kits/CrossLab-Industry-Snowflake.zip`](kits/CrossLab-Industry-Snowflake.zip) — performance de production, déficit d’unités bonnes et rejets.

Chaque archive contient une fiche d’atelier, un guide opérateur, un parcours participant, cinq CSV synthétiques, les scripts SQL d’installation/chargement/contrôle, un modèle sémantique en étoile, un agent Snowflake Cortex natif et des modèles optionnels pour OneLake/Iceberg et MCP.

## Guides de fonctionnement et d’usage

- [Préparation opérateur](docs/preparation-snowflake.md) : responsabilités, installation des données natives, vérification Cortex et contrôles distincts Iceberg/MCP.
- [Parcours participant](docs/participant.md) : deux parcours chronométrés de 90 minutes, **Retail** et **Industry/Refinery**.
- [Fonctionnement du scénario Industry](docs/scenario-industry.md) · [Fonctionnement du scénario Retail](docs/scenario-retail.md) : sources, sens de circulation, modèle de données et contrôles de chaque frontière.
- Le scénario Retail correspond au lab Retail existant et utilise ses propres scripts, assets RTI, tables, miroir et routeur Foundry. Il est décrit dans le [guide Retail officiel](https://marc-hadjeje.github.io/lab-snowflake/participant.html) ; il n’est pas contenu dans les deux ZIP de ce dépôt.
- Le kit Industry est l’instantané synthétique CrossLab. Ses références OneLake/MCP pointent sur le workspace group 01 indiqué dans la fiche ; le guide met en évidence les différences avec le parcours Retail et les limites de portée.

## Démarrage

1. Télécharger **une seule** archive, correspondant au domaine du groupe.
2. Suivre `preparation-snowflake.md` avant l’atelier : vérifier le compte et le rôle Snowflake, créer le warehouse dédié, la base et le stage, charger les CSV, puis contrôler les cardinalités et le résultat métier.
3. Le script `02_upload_cli.sql` est propre au poste qui a créé le kit. Après extraction sur un autre ordinateur, exécuter `python -B prepare_upload.py`, puis lancer le SQL produit avec Snowflake CLI. Snowsight peut aussi téléverser les fichiers manuellement au stage.
4. Suivre `participant.md` pendant l’atelier : observer Fabric et le rapport Power BI, comparer le snapshot Snowflake, puis distinguer la lecture OneLake via Iceberg de l’appel au Data Agent publié par MCP.

## Périmètre et état

Les archives Finance et Industry sont liées aux Lakehouses et Data Agents de référence **group 01**. Ne pas exécuter leurs modèles OneLake/MCP sur les groupes 02/03 sans remplacer et vérifier explicitement les IDs, autorisations, endpoint et chemins de métadonnées correspondants.

Les CSV sont synthétiques. Les scripts sont des livrables d’atelier ; ils n’ont pas été exécutés contre un compte Snowflake. Aucun warehouse, rôle, consentement, volume OneLake, miroir Fabric, OAuth ou connecteur MCP n’est créé ou accordé par ce dépôt. Les parcours Iceberg et MCP restent optionnels et doivent être validés séparément par les administrateurs des deux plateformes. Ne pas placer de secret, jeton ou consentement dans le dépôt.

Références : [préparation Retail](https://marc-hadjeje.github.io/lab-snowflake/preparation-snowflake.html) · [atelier participant Retail](https://marc-hadjeje.github.io/lab-snowflake/participant.html) · [Snowflake avec Iceberg dans OneLake](https://learn.microsoft.com/en-us/fabric/onelake/onelake-iceberg-snowflake) · [Data Agent Fabric via MCP](https://learn.microsoft.com/en-us/fabric/data-science/data-agent-mcp-server).
