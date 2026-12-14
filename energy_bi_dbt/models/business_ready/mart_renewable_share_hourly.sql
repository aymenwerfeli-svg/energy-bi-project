
SELECT
    PERIOD,
    RESPONDENT,

    SUM(VALUE_MWH) AS TOTAL_PRODUCTION_MWH,

    SUM(
        CASE
            WHEN FUELTYPE IN ('SUN', 'WND', 'WAT')
            THEN VALUE_MWH
            ELSE 0
        END
    ) AS RENEWABLE_PRODUCTION_MWH,

    ROUND(
        100.0 * SUM(
            CASE
                WHEN FUELTYPE IN ('SUN', 'WND', 'WAT')
                THEN VALUE_MWH
                ELSE 0
            END
        ) / NULLIF(SUM(VALUE_MWH), 0),
        2
    ) AS RENEWABLE_SHARE_PERCENT

FROM {{ ref('stg_carburant') }}

GROUP BY
    PERIOD,
    RESPONDENT
