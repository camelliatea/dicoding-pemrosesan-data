from sqlalchemy import create_engine, text
import pandas as pd
import io
import gspread
from google.oauth2.service_account import Credentials

SCOPES = ['https://www.googleapis.com/auth/spreadsheets']
SERVICE_ACCOUNT_FILE = 'dicoding-data-processing-8347e4f2713e.json'
SHEET_KEY = '1Y6KXtnPcSexAl_puv-aV7s3vOfLA8yygj966vFE7tdg'

def setup_gsheet():
    """
    Menyiapkan koneksi ke Google Sheets
    """
    credentials = Credentials.from_service_account_file(SERVICE_ACCOUNT_FILE, scopes=SCOPES)
    gc = gspread.authorize(credentials)
    worksheet = gc.open_by_key(SHEET_KEY).sheet1

    return worksheet

def save_to_csv(df, filename):
    """
    Menyimpan hasil transformasi ke dalam csv.
    """
    try:
        df.to_csv(filename, index=False)
        print('Data successfully saved to CSV.')
    except Exception as e:
            print(f'Error saving to CSV: {e}')

def save_to_gsheet(df):
    
    sheet = setup_gsheet()
    sheet.clear()

    # Konversi Timestamp menjadi string
    df = df.copy()
    for col in df.columns:
        if pd.api.types.is_datetime64_any_dtype(df[col]):
            df[col] = df[col].astype(str)

    try:
        sheet.update(
            [df.columns.values.tolist()] + df.values.tolist()
        )           
        print('Data successfully saved to Google Sheets.')
    except Exception as e:
        print(f'Error saving to Google Sheets: {e}')


def create_table_postgresql(engine):
    """
    Membuat tabel 'fashion_studio'.
    """
    with engine.begin() as conn:
        create_table_query = text("""
            CREATE TABLE fashion_studio (
                id SERIAL PRIMARY KEY,
                "Title" TEXT NOT NULL,
                "Price" NUMERIC(10, 2) NOT NULL,
                "Rating" NUMERIC(3, 2) NOT NULL,
                "Colors" INTEGER NOT NULL,
                "Size" TEXT NOT NULL,
                "Gender" TEXT NOT NULL,
                "Timestamp" TIMESTAMP NOT NULL
            );
        """)
        conn.execute(create_table_query)
    print('Successfully created table.')

def copy_df_to_postgresql(df, table_name, engine):
    """
    Menyalin data dari DataFrame ke PostgreSQL.
    """

    buffer = io.StringIO()
    df.to_csv(buffer, index=False, header=False)
    buffer.seek(0)

    raw_conn = engine.raw_connection()
    raw_cursor = raw_conn.cursor()

    try:
        columns = ','.join(f'"{col}"' for col in df.columns)
        copy_sql = f"COPY {table_name} ({columns}) FROM STDIN WITH CSV"
        raw_cursor.copy_expert(copy_sql, buffer)
        raw_conn.commit()
    except Exception as e:
        raw_conn.rollback()
        print(f'Error during copy: {e}')
        raise
    finally:
        raw_cursor.close()
        raw_conn.close()

def load_to_postgresql(df, db_url, table_name):
    """
    Memuat data dari DataFrame ke tabel PostgreSQL.
    """
    try:
        # Membuat koneksi ke database
        engine = create_engine(db_url)
        print(f'Connected to Database.')

        create_table_postgresql(engine)
        copy_df_to_postgresql(df, table_name, engine)
        print(f'Succesfully load data.')
        
    except Exception as e:
        print(f'Failed to load data: {e}')
        raise
