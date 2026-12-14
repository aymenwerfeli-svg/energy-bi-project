# Diagnostic qualité des données EIA

## Périmètre testé
- Route : electricity/rto/region-data
- Échantillon : CISO, 1er au 7 janvier 2024, types D (demande) et DF (prévision)
- 336 lignes (7 jours x 24 h x 2 types)

## Constats
1. Types : toutes les colonnes arrivent en texte, y compris `value` -> conversion numérique nécessaire.
2. Unité : `megawatthours` (une seule unité dans l'échantillon).
3. Complétude : 336 lignes obtenues sur 336 attendues, aucune heure manquante.
4. Doublons sur (period, respondent, type) : 0.
5. Valeurs négatives ou nulles : 0.
6. Fuseau horaire : `period` est en UTC (format YYYY-MM-DDTHH). Une variante locale existe (`local-hourly`).
7. Colonnes redondantes : `respondent-name`, `type-name` et `value-units` répètent des informations de référence -> à déplacer vers les dimensions.

## Limites
Échantillon d'une région et d'une semaine : contrôles à refaire sur l'extraction complète.

## Règles de nettoyage prévues (couche Cleaned)
- Convertir `value` en nombre décimal
- Convertir `period` en horodatage et définir le fuseau (UTC)
- Renommer : period -> horodatage_utc, respondent -> region, value -> valeur_mwh
- Dédupliquer sur (horodatage, région, type)
- Signaler les valeurs négatives ou manquantes (tests dbt)

## Route fuel-type-data (échantillon CISO, 2 jours)
- 8 codes carburant : COL, NG, NUC, OIL, OTH, SUN, WAT, WND
- 384 lignes = 2 jours x 24 h x 8 carburants, aucune ligne manquante
- Zéros légitimes : charbon (0 en Californie), solaire la nuit
- Valeurs négatives observées (ex. OTH = -131) : conservées et signalées, non supprimées
- Définition retenue : renouvelable = SUN, WND, WAT ; OTH classé non renouvelable (limite)
- Part renouvelable = (SUN + WND + WAT) / somme de tous les carburants
