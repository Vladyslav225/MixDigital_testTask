from google.cloud import bigquery
from google.api_core.exceptions import NotFound

def load(
    client: bigquery.Client,
    project_id: str,
    dataset_id: str,
    table_id: str,
    rows: list[dict],
    start_date: str,
    end_date: str,
) -> int:
    table_ref = f"{project_id}.{dataset_id}.{table_id}"

    if not rows:
        print("No rows to load, skipping.")
        return 0

    table_exists = _delete_period(client, table_ref, start_date, end_date)

    job_config = bigquery.LoadJobConfig(
        write_disposition=bigquery.WriteDisposition.WRITE_APPEND,
        autodetect=not table_exists,  # autodetect тільки при створенні таблиці
    )
    load_job = client.load_table_from_json(rows, table_ref, job_config=job_config)
    load_job.result()

    return len(rows)


def _delete_period(
    client: bigquery.Client,
    table_ref: str,
    start_date: str,
    end_date: str,
) -> bool:
    """Видаляє рядки за період. Повертає True якщо таблиця існує, False якщо ні."""
    try:
        client.get_table(table_ref)
    except NotFound:
        return False

    start = start_date.replace("-", "")
    end = end_date.replace("-", "")

    query = f"""
        DELETE FROM `{table_ref}`
        WHERE date BETWEEN {start} AND {end}
    """
    client.query(query).result()
    return True