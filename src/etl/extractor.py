from google.cloud import bigquery

# Публічний датасет містить дані за 2016-08-01 — 2017-08-01
# Таблиці називаються ga_sessions_YYYYMMDD, тому використовуємо wildcard + _TABLE_SUFFIX
QUERY = """
    SELECT
        fullVisitorId,
        visitId,
        date,
        totals.visits        AS visits,
        totals.hits          AS hits,
        totals.pageviews     AS pageviews,
        totals.timeOnSite    AS time_on_site,
        totals.bounces       AS bounces,
        totals.transactions  AS transactions,
        totals.transactionRevenue AS transaction_revenue,
        channelGrouping,
        device.browser       AS browser,
        device.deviceCategory AS device_category,
        geoNetwork.country   AS country
    FROM `bigquery-public-data.google_analytics_sample.ga_sessions_*`
    WHERE _TABLE_SUFFIX BETWEEN @start_date AND @end_date
"""

def extract(
    client: bigquery.Client,
    start_date: str,
    end_date: str,
) -> list[dict]:
    # Перетворюємо "2017-08-01" → "20170801" (формат суфіксу таблиць)
    start_suffix = start_date.replace("-", "")
    end_suffix = end_date.replace("-", "")

    job_config = bigquery.QueryJobConfig(
        query_parameters=[
            bigquery.ScalarQueryParameter("start_date", "STRING", start_suffix),
            bigquery.ScalarQueryParameter("end_date", "STRING", end_suffix),
        ]
    )

    query_job = client.query(QUERY, job_config=job_config)
    rows = query_job.result()
    return [dict(row) for row in rows]