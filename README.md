# Product Data Processing

A Python-based ETL pipeline project that automates product data collection from the [Fashion-Studio Website](https://fashion-studio.dicoding.dev/). The pipeline retrieves product listings across 50 pages, processes over 1,000 records, and stores the structured dataset in CSV, Google Sheets, and PostgreSQL.

The project also implements modular ETL components and automated testing using Pytest to support maintainability and code reliability.

## Cara Menjalankan Script ETL pipeline.
1. Buat Virtual Environment

    `python -m venv .env`

2. Aktifkan Virtual Environment

    PowerShell `PS C:\> .env\Scripts\Activate.ps1`

3. Instal Dependensi

    `pip install -r requirements.txt`

4. Jalankan ETL Pipeline 

    `python main.py`


## Cara Menjalankan Pengujian dan Coverage
### Cara 1
1. Jalankan Pengujian Coverage per Script
    a. Pengujian untuk script Extract menggunakan pytest

        `python -m pytest tests/test_extract.py -v --cov --cov-report=html`

    b. Pengujian untuk script Transform menggunakan pytest

        `python -m pytest tests/test_transform.py -v --cov --cov-report=html`

    c. Pengujian untuk script Load menggunakan pytest

        `python -m pytest tests/test_load.py -v --cov --cov-report=html`

2. Lihat Laporan HTML Coverage

    `start htmlcov\index.html` — untuk Windows

### Cara 2
1. Jalankan Pengujian Coverage Pada Folder tests

    `coverage run -m pytest tests`

2. Lihat Laporan dalam Terminal

    `coverage report -m`
