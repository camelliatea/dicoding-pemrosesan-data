from utils.extract import extract_data
from utils.transform import transform_data
from utils.load import save_to_csv, save_to_gsheet, load_to_postgresql

# Fungsi untuk seluruh proses scraping
def main():
    
    base_url = 'https://fashion-studio.dicoding.dev/'
    db_url = 'postgresql+psycopg2://postgres:admin123@localhost:5432/fashion_studio'
    table_name ='fashion_studio'
    filename = 'products.csv'

    # Extract Data
    data = extract_data(base_url)
    
    # Transform Data
    df = transform_data(data)
    
    # Load data ke PostgreSQL
    save_to_csv(df, filename)
    save_to_gsheet(df)
    load_to_postgresql(df, db_url, table_name)

if __name__ == '__main__':
    main()
