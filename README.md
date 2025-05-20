# Proyek Pemrosesan Data

A modular ETL pipeline project developed in Python to automate the process of extracting, transforming, and loading product data from [Fashion-Studio Website](https://fashion-studio.dicoding.dev/). The pipeline collects product listings across 50 pages and processes over 1,000 items into a clean, structured dataset suitable for analysis or storage.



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