# Energy BI — Analyse de la consommation énergétique et des énergies renouvelables

## 1. Présentation du projet

Ce projet consiste à développer une solution de Business Intelligence permettant d'analyser la demande d'électricité, la production énergétique par source et la contribution des énergies renouvelables dans le système électrique de Californie (CISO).

La solution met en place une chaîne de traitement de données allant de l'extraction depuis l'API de l'Energy Information Administration (EIA) jusqu'à la visualisation des indicateurs dans un tableau de bord Power BI.

L'étude couvre **l'ensemble de l'année 2024**, avec des données à fréquence horaire.

## 2. Objectifs

- Collecter des données énergétiques depuis l'API officielle EIA.
- Étudier la demande réelle et la comparer aux prévisions.
- Analyser la production électrique selon les différentes sources d'énergie.
- Stocker les données brutes au format Parquet.
- Charger et organiser les données dans Snowflake.
- Transformer les données avec dbt et vérifier leur qualité.
- Orchestrer les différentes étapes avec Apache Airflow.
- Présenter les indicateurs dans un tableau de bord Power BI interactif.

## 3. Architecture technique

Le pipeline suit les étapes suivantes :

1. **Extraction :** Python récupère les données énergétiques depuis l'API EIA.
2. **Stockage intermédiaire :** les données sont enregistrées au format Parquet.
3. **Chargement :** les fichiers sont chargés dans le schéma RAW de Snowflake.
4. **Transformation :** dbt construit les modèles staging et les tables métier.
5. **Orchestration :** Apache Airflow organise les différentes tâches du pipeline.
6. **Visualisation :** Power BI exploite les tables métier pour produire un tableau de bord interactif.

### Technologies utilisées

| Technologie | Utilisation |
|---|---|
| Python | Extraction et chargement des données |
| EIA Open Data API | Source des données énergétiques |
| Pandas | Manipulation des données |
| Parquet | Stockage des données brutes |
| Snowflake | Entrepôt de données |
| dbt | Transformation et tests de qualité |
| Apache Airflow | Orchestration du pipeline |
| Docker | Environnement d'exécution |
| Power BI | Visualisation et analyse |
| Git / GitHub | Gestion du code source |

## 4. Structure du projet

```text
projet-bi-energie/
│
├── data/
│   ├── raw/
│   └── ref/
│
├── src/
│   ├── exploration_eia.py
│   ├── exploration_carburant.py
│   ├── load_snowflake.py
│   ├── diagnostic_qualite.py
│   └── test_rapide.py
│
├── energy_bi_dbt/
│   ├── models/
│   │   ├── staging/
│   │   └── business_ready/
│   ├── macros/
│   ├── dbt_project.yml
│   └── profiles.yml
│
├── airflow/
│   ├── dags/
│   │   └── energy_pipeline.py
│   ├── Dockerfile
│   ├── requirements.txt
│   └── docker-compose.yaml
│
├── powerbi/
│   └── energy_bi_dashboard.pbix
│
├── docker-compose.yaml
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## 5. Période et données utilisées

### Périmètre de l'étude

- **Région :** California Independent System Operator (CISO).
- **Période :** du 1er janvier au 31 décembre 2024.
- **Fréquence :** horaire.
- **Unité énergétique :** mégawattheure (MWh).
- **Source :** U.S. Energy Information Administration (EIA).

### Jeux de données extraits

Deux ensembles de données sont utilisés :

| Fichier | Description | Nombre de lignes |
|---|---|---:|
| `echantillon_region.parquet` | Demande réelle et prévisionnelle | 17 519 |
| `echantillon_carburant.parquet` | Production par type de combustible | 70 067 |
| **Total** | | **87 586** |

La demande régionale contient deux types de données :
- `D` : demande réelle.
- `DF` : prévision de la demande.

Les données de production couvrent huit catégories énergétiques :
- COL : charbon.
- NG : gaz naturel.
- NUC : nucléaire.
- OIL : pétrole.
- OTH : autres sources.
- SUN : solaire.
- WAT : hydraulique.
- WND : éolien.

### Remarque sur la disponibilité des données

Certaines observations horaires sont absentes des réponses fournies par l'API EIA.

Les contrôles effectués ont notamment identifié :
- 49 observations horaires de prévision de demande absentes.
- Une période commune de 24 heures sans observations de production, du 2 novembre 2024 à 08 h au 3 novembre 2024 à 07 h.
- Quelques observations supplémentaires absentes pour certaines catégories de production.

Ces absences ont été conservées telles quelles. Aucune valeur artificielle n'a été créée pour compléter les données manquantes.

## 6. Installation et configuration

### Prérequis

- Python 3.12 ou version compatible avec les dépendances du projet.
- Git.
- Docker Desktop.
- Un compte Snowflake.
- Une clé API EIA.
- Power BI Desktop pour consulter le tableau de bord.

### 6.1 Cloner le dépôt

```bash
git clone https://github.com/Touaiti-Ahmed-Yassine/energy-bi-project.git
cd projet-bi-energie
```

### 6.2 Installer les dépendances Python

Créer un environnement virtuel :

```bash
python -m venv venv
```

Sous Windows avec Git Bash :

```bash
source venv/Scripts/activate
```

Installer les dépendances :

```bash
pip install -r requirements.txt
```

### 6.3 Configurer les variables d'environnement

Créer un fichier `.env` à la racine du projet à partir du modèle `.env.example`.

Variables nécessaires :

```dotenv
EIA_API_KEY=

SNOWFLAKE_ACCOUNT=
SNOWFLAKE_USER=
SNOWFLAKE_PASSWORD=
SNOWFLAKE_ROLE=SYSADMIN
SNOWFLAKE_WAREHOUSE=ENERGY_BI_WH
SNOWFLAKE_DATABASE=ENERGY_BI_DB
SNOWFLAKE_SCHEMA=RAW
```

Renseigner les valeurs correspondant à votre compte EIA et à votre environnement Snowflake.

**Important :** ne jamais publier le fichier `.env`, les mots de passe ou les clés API sur GitHub.

### 6.4 Configurer dbt

Le projet dbt utilise les variables d'environnement Snowflake.

Configurer `DBT_PROFILES_DIR` pour pointer vers le dossier `energy_bi_dbt`, puis vérifier la connexion :

```bash
cd energy_bi_dbt
dbt debug
```

### 6.5 Configurer Apache Airflow

Créer le fichier `airflow/.env` avec les paramètres locaux nécessaires, notamment `AIRFLOW_UID` et une clé Fernet.

Depuis le dossier `airflow` :

```bash
cd airflow
docker compose up airflow-init
docker compose up -d --build
```

L'interface Airflow est accessible à l'adresse :

http://localhost:8080

Configurer un utilisateur local sécurisé pour accéder à l'interface.

## 7. Exécution du pipeline

### Exécution des scripts Python

Depuis la racine du projet :

```bash
python src/exploration_eia.py
python src/exploration_carburant.py
python src/load_snowflake.py
```

Ces scripts permettent respectivement d'extraire les données de demande, les données de production et de charger les fichiers Parquet dans Snowflake.

### Exécution des transformations dbt

Depuis le dossier `energy_bi_dbt` :

```bash
dbt run
```

Pour lancer les tests de qualité :

```bash
dbt test
```

### Orchestration avec Apache Airflow

Le DAG `energy_bi_pipeline` contient six tâches :

1. `extract_region`
2. `extract_fuel`
3. `load_snowflake`
4. `dbt_staging`
5. `dbt_business_ready`
6. `dbt_tests`

Le pipeline est déclenché manuellement depuis l'interface Airflow. Les tâches permettent de suivre l'exécution de chaque étape.

## 8. Modèles de données et résultats dbt

Le projet dbt comprend deux modèles staging :

- `stg_region`
- `stg_carburant`

Il comprend également deux modèles métier :

- `MART_DEMAND_COMPARISON_HOURLY` : comparaison de la demande réelle et prévisionnelle.
- `MART_RENEWABLE_SHARE_HOURLY` : analyse de la production énergétique et de la part des énergies renouvelables.

### Résultats de l'exécution annuelle

| Modèle | Type | Nombre de lignes |
|---|---|---:|
| `stg_region` | Vue | — |
| `stg_carburant` | Vue | — |
| `MART_DEMAND_COMPARISON_HOURLY` | Table | 8 784 |
| `MART_RENEWABLE_SHARE_HOURLY` | Table | 8 760 |

### Tests de qualité

L'exécution de `dbt test` a donné les résultats suivants :

| Indicateur | Résultat |
|---|---:|
| Tests exécutés | 4 |
| Tests réussis | 4 |
| Avertissements | 0 |
| Erreurs | 0 |

**Résultat : 4/4 tests réussis.**

Les tests vérifient notamment la présence de valeurs non nulles dans les colonnes essentielles des tables sources.

## 9. Tableau de bord Power BI

Le fichier `powerbi/energy_bi_dashboard.pbix` contient le tableau de bord interactif du projet.

Les indicateurs et visualisations permettent notamment d'étudier :

- La demande énergétique totale.
- La demande énergétique moyenne.
- La comparaison entre demande réelle et prévisionnelle.
- Les écarts entre demande réelle et prévision.
- La production énergétique renouvelable.
- La part des énergies renouvelables.
- L'évolution horaire des indicateurs sur l'année 2024.

Le tableau de bord est connecté aux tables métier de Snowflake.

Pour le consulter, ouvrir le fichier `.pbix` avec Power BI Desktop et configurer la connexion Snowflake si nécessaire.

## 10. Sécurité et bonnes pratiques

- Les fichiers `.env` ne sont pas versionnés.
- Les identifiants Snowflake et les clés API restent privés.
- Les fichiers temporaires, logs et artefacts générés sont exclus du dépôt.
- Les données manquantes de la source ne sont pas remplacées par des valeurs inventées.
- Les transformations et contrôles de qualité sont réalisés avec dbt.
- Les scripts et configurations nécessaires au projet sont conservés dans GitHub.

## 11. Conclusion et perspectives

Ce projet met en œuvre une chaîne complète de Business Intelligence, combinant extraction de données ouvertes, stockage, entrepôt de données, transformation, orchestration et visualisation.

L'extension à l'ensemble de l'année 2024 permet d'étudier les variations de la demande électrique et de la production renouvelable sur une période plus représentative que celle d'un simple échantillon mensuel.

Les résultats obtenus fournissent une base analytique pour mieux comprendre les tendances énergétiques du système CISO.

Parmi les perspectives possibles :
- Étendre l'analyse à d'autres régions.
- Ajouter des contrôles de qualité plus avancés.
- Améliorer l'automatisation des exécutions.
- Enrichir les indicateurs et les visualisations.
- Étudier les tendances saisonnières et les variations annuelles.

---

**Projet académique — Business Intelligence**  
**Titre :** Energy BI — Electricity Demand & Renewable Energy Analysis  
**Source :** U.S. Energy Information Administration (EIA)  
**Région :** California Independent System Operator (CISO)  
**Période :** Année 2024  
**Dépôt GitHub :** https://github.com/Touaiti-Ahmed-Yassine/energy-bi-project