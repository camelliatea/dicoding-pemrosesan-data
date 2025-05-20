import pandas as pd

def transform_to_df(data):
    """
    Mengonversi data menjadi DataFrame
    """
    try:
        df = pd.DataFrame(data)
        return df
    except Exception as e:
        raise ValueError(f'Failed to convert data to DataFrame: {e}')
    

def transform_data(data):
    """
    Membersihkan dan mentransformasi data produk
    """
    try:
        df = transform_to_df(data)

        # Hapus baris produk dengan duplikasi
        df = df.drop_duplicates()

        # Hapus baris produk dengan nilai tidak valid (Unknown Product atau Price Unavailable)
        df = df[~(df['Title'].isin(['Unknown Product']) | (df['Price'].isin(['Price Unavailable'])))]

        # Transformasi Rating
        df['Rating'] = df['Rating'].str.extract(r'(\d+\.\d+|\d+)')[0]
        df['Rating'] = df['Rating'].astype(float, errors='ignore').fillna(0.0)

        # Transformasi Price
        df['Price'] = df['Price'].str.extract(r'(\d+\.\d+|\d+)')[0]
        df['Price'] = (df['Price'].astype(float, errors='ignore') * 16000)

        # Konversi tipe data sesuai skema PostgreSQL
        df['Title'] = df['Title'].astype(str, errors='ignore')
        df['Size'] = df['Size'].astype(str, errors='ignore').fillna('')
        df['Colors'] = df['Colors'].astype(int, errors='ignore').fillna(0)
        df['Gender'] = df['Gender'].astype(str, errors='ignore').fillna('')
        df['Timestamp'] = pd.to_datetime(df['Timestamp'], errors='coerce')

        # Hapus baris produk dengan nilai NaN
        df = df.dropna()

    except Exception as e:
        raise RuntimeError(f'Error during Data Transformation: {e}')

    return df