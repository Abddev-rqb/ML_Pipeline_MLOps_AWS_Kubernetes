# WHAT: Uses official Airflow image as base.
# WHY: Avoids installing Airflow directly on your plain laptop.
# WHERE: Used only by docker compose for local orchestration.
# HOW: Adds our project dependencies inside the Airflow container.
FROM apache/airflow:2.10.3

COPY requirements-airflow.txt /requirements-airflow.txt

RUN pip install --no-cache-dir -r /requirements-airflow.txt