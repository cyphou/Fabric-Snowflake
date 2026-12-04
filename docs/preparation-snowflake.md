# Préparation Snowflake — guide organisateur

**À exécuter avant l’atelier.** Ce dépôt regroupe deux parcours distincts, qui suivent le même principe que le [guide de préparation Retail](https://marc-hadjeje.github.io/lab-snowflake/preparation-snowflake.html) : réserver les ressources, charger et vérifier une source, préparer l’agent, puis valider séparément chaque connexion externe. Ne présentez jamais une étape documentée comme une étape déployée.

## Choisir le scénario

| Parcours | Kit / source | But | État attendu avant l’atelier |
| --- | --- | --- | --- |
| Industry (Refinery) | Archive [`CrossLab-Industry-Snowflake.zip`](../kits/CrossLab-Industry-Snowflake.zip) | Comparer le plan de production à la production bonne ; examiner une ligne et ses shifts. | Instantané synthétique natif préparé dans Snowflake. OneLake Iceberg et Data Agent MCP sont des contrôles séparés, validés ou marqués non testés. |
| Retail | Kit et assets décrits par le [guide Retail officiel](https://marc-hadjeje.github.io/lab-snowflake/preparation-snowflake.html) | Observer les ventes RTI dans Fabric, apporter les objectifs Snowflake par mirroring, puis comparer les résultats et suivre les transactions. | Utiliser l’environnement et les scripts Retail dédiés ; ils ne sont pas inclus dans le ZIP Industry. Assets, accès, rapports et routeur Foundry doivent être contrôlés avant la session. |

Le ZIP Finance reste disponible pour l’autre exercice : [`CrossLab-Finance-Snowflake.zip`](../kits/CrossLab-Finance-Snowflake.zip). Finance n’est pas le parcours Retail : il n’y a ni simulateur de tickets, ni miroir d’objectifs Retail.

## 1. Contrôles communs de sécurité et de compte

Avant les scripts, inscrivez dans la fiche d’atelier le compte, la région, le rôle opérateur, le rôle participant, le warehouse autorisé, le namespace retenu et les owners des connexions. Vérifiez la disponibilité Cortex, les règles de coûts, les politiques de réseau, les capacités Fabric requises et les personnes d’astreinte. Utilisez des identités déjà approuvées ; ne mettez dans Git, le navigateur, les journaux partagés ou les scripts ni mot de passe, clé privée, secret OAuth, token ou URL de consentement personnelle.

Séparez au minimum :

- **Opérateur Snowflake** : création du périmètre et des objets ; reçoit les droits de création requis.
- **Participant Snowflake** : lecture du jeu de données et de la vue sémantique, usage de l’agent Cortex et du warehouse ; aucun droit de création ou d’écriture non nécessaire.
- **Application OneLake** : identité Snowflake retournée par la description du volume ; droits Fabric minimaux sur les objets choisis et uniquement après validation par les deux administrateurs.
- **Client MCP** : identité Entra/compte Snowflake et rôles autorisés explicitement ; test distinct de la lecture SQL.

Ne réutilisez pas une base, un warehouse, un stage ou un nom d’objet existant sans en faire vérifier l’owner et la destination. Si un nom est déjà occupé, arrêtez-vous : pas de `OR REPLACE`, de suppression, de `FORCE=TRUE`, de changement de rôle de sécurité ni d’écrasement pour contourner le conflit.

## 2. Parcours Industry — préparer le kit natif

Téléchargez et extrayez le ZIP Industry. La fiche de l’archive indique le workspace Fabric de référence, l’ID du Lakehouse et de l’agent, la base Snowflake, le warehouse et les attendus. Les références du kit sont group 01 ; ne réutilisez pas les IDs pour un autre groupe.

Exécutez les scripts dans cet ordre, en examinant le résultat après chaque étape :

1. `sql/00_create_warehouse.sql` : création dédiée `XSMALL`, initialement suspendue, auto-resume, auto-suspend à 60 secondes et statement timeout 120 secondes. Vérifiez que le rôle a bien la permission `CREATE WAREHOUSE` et que les contrôles de budget du compte sont en place. Auto-suspend n’est pas un plafond de crédit.
2. `sql/01_setup.sql` : base dédiée, schéma `KIT`, format CSV, stage interne et cinq tables. Le script ne doit pas remplacer d’objet existant.
3. Téléversez les cinq CSV du dossier `data/` à la racine du stage sans les renommer ni les compresser. Pour l’upload Snowsight, utilisez le navigateur du stage. Pour Snowflake CLI, le `sql/02_upload_cli.sql` de l’archive source a des chemins propres à l’ordinateur qui a préparé le ZIP. Sur un autre poste, exécutez `python -B prepare_upload.py` depuis la racine extraite, puis le SQL généré. `PUT` ne fonctionne pas dans une feuille SQL Snowsight. Confirmez `LIST` et les cinq noms avant de continuer.
4. `sql/02_load.sql` : cinq `COPY INTO`. Vérifiez séparément le statut et les lignes de chaque chargement. Le script ne force pas l’import et ne supprime pas le stage.
5. `sql/03_validate_native.sql` : contrôlez cardinalités, clés nulles/dupliquées, relations et réponse de référence. Attendus Industry : 1 512 lignes de faits ; dates 56, lignes 9, shifts 3, produits 10 ; aucun doublon/orphelin. Pour le 23 novembre inclus au 30 novembre exclu 2026, `P02-L03` a un déficit de 3 844 unités bonnes : 3 259 de gap de production et 585 de rejets.
6. `sql/04_semantic_view.sql`, `sql/05_cortex.sql`, puis `sql/06_validate_cortex.sql`. La vue `NATIVE_STAR` représente le fait et les quatre dimensions. Testez le playground sous l’identité participant ; vérifiez l’appel Analyst, le SQL, la date et les valeurs. La source est un snapshot synthétique, pas du RTI.

Consignez l’heure, le rôle, l’ID de requête, le résultat de chaque validation et l’état du warehouse. Suspendez le warehouse après les tests si le compte ne gère pas déjà cette durée par politique.

## 3. Parcours Retail — préparer le kit et les assets réels

Le kit Retail est distinct des archives CrossLab. Suivez le [guide organisateur Retail](https://marc-hadjeje.github.io/lab-snowflake/preparation-snowflake.html) et vérifiez les versions actuelles des scripts dans le [dépôt Retail](https://github.com/marc-hadjeje/lab-snowflake). Le parcours de référence prépare le jeu natif `RETAIL_CROSS_LAB_KIT_V2.KIT` : `DIM_STORE` (4), `DIM_PRODUCT` (6), `CAMPAIGN` (1), `SALES_TARGET_RATE` (24) et `SALES_HISTORY_HOURLY` (210 240). Charger les cinq CSV via `01_setup.sql` puis `02_load_reference_history.sql`, et comparer les résultats exacts à la section 4 du guide. Les objectifs de Lille sont synthétiques et les ventes horaires ne sont pas les événements live.

Avant l’exercice Cortex, préparer/tester les semantic views natives, le Cortex Agent de référence et ses outils Analyst selon les scripts `08_prepare_cortex_native.sql`, `09_create_cortex_agent.sql` et `10_validate_cortex_preparation.sql` du dépôt Retail. Faire le test sous le rôle participant. Garder hors du périmètre les étapes RTI tant qu’elles n’ont pas été préparées. Pour le lab croisé, vérifier les assets Retail Live, le rapport agrégé, les trois raccourcis OneLake, la connexion de mirroring et le routeur Foundry en suivant la checklist officielle. Ce dépôt ne fournit pas ces ressources Retail.

## 4. Connexions à tester séparément

### Snowflake lit Fabric via OneLake / Iceberg

- **Industry** : vérifier la conversion Delta→Iceberg, le fichier `.metadata.json` le plus récent, la casse et les types physiques des cinq tables ; générer les scripts de métadonnées depuis les cinq chemins réellement observés avec `prepare_iceberg.py`.
- **Retail** : suivre la section « lire les ventes Fabric dans Snowflake » du [guide participant Retail](https://marc-hadjeje.github.io/lab-snowflake/participant.html). Confirmer dans Fabric les trois raccourcis `snowflake_live/RetailEvents`, `RetailCatalog` et `RetailStock`, puis utiliser le volume, le catalogue et les noms Iceberg exacts du compte préparé. Ne transposez pas les scripts CrossLab.
- Pour les deux domaines : Snowflake doit être sur Azure et la politique réseau doit autoriser l’accès public à OneLake. Snowflake n’accède pas aux workspaces protégés par Private Link par ce chemin. L’administrateur Fabric vérifie ses réglages tenant, les IDs, le consentement, le bon workspace, les autorisations minimales et les logs de conversion. `ALLOW_WRITES = FALSE` ne remplace pas l’autorisation OneLake. Exiger une requête de lecture réussie et une comparaison métier à la référence Fabric ; sinon inscrire « non validé ».

### Fabric Data Agent via MCP

Vérifier que l’agent est publié, obtenir son URL depuis **Settings → Model Context Protocol**, découvrir l’outil et tester avec un client Streamable HTTP authentifié selon le [guide Microsoft MCP](https://learn.microsoft.com/en-us/fabric/data-science/data-agent-mcp-server). Comparer la question, la période, la source et les chiffres avec la référence SQL. La simple présence des dimensions dans le modèle sémantique Industry ne change pas la source du Data Agent : il lit sa table de faits sélectionnée.

L’option Snowflake Cortex vers le Data Agent Fabric est un **connecteur pilote distinct**, pas une connexion OneLake. Le template `12_fabric_mcp_connector.sql.template` est désactivé et ne prouve pas l’interopérabilité OAuth. Le tester seulement avec l’approbation des deux administrateurs, une app Entra, callbacks et scopes validés, un agent pilote distinct et un chemin de traitement des réponses approuvé. Ne modifiez pas l’agent publié existant pour ce test.

## 5. Checklist de remise

- [ ] Fiche avec environnement, role, warehouse, noms, propriétaires et liens testés.
- [ ] Tables natives chargées et cardinalités validées sous identité prévue.
- [ ] Cortex natif répond avec les bonnes unités et le bon SQL.
- [ ] Iceberg OneLake validé indépendamment, ou explicitement « non testé/bloqué ».
- [ ] Data Agent MCP Fabric validé indépendamment ; connecteur Cortex→Fabric n’est pas supposé.
- [ ] Captures et IDs de requêtes dépourvus de credentials ; coûts et suspension traités.

Références : [guide de préparation Retail](https://marc-hadjeje.github.io/lab-snowflake/preparation-snowflake.html) · [Snowflake → OneLake](https://learn.microsoft.com/en-us/fabric/onelake/onelake-iceberg-snowflake) · [Data Agent MCP](https://learn.microsoft.com/en-us/fabric/data-science/data-agent-mcp-server).
