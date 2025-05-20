import time
from datetime import datetime
import requests
from bs4 import BeautifulSoup

def fetching_content(url):
    """
    Mengambil konten HTML dari URL
    """

    try:
        session = requests.Session()
        response = session.get(url, headers={
            'User-Agent': (
                'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
                '(KHTML, like Gecko) Chrome/96.0.4664.110 Safari/537.36'
            )
        })
        response.raise_for_status()
        return response.content
    except requests.exceptions.RequestException as e:
        print(f'Error fetching {url}: {e}')
        return None

def extract_product_data(product):
    """
    Mengekstrak data produk dari elemen HTML produk
    """

    try: 
        # Title
        title_tag = product.find('h3', class_='product-title')
        title = title_tag.text.strip() if title_tag else 'Unknown Product'

        # Price
        price_tag = product.find('span', class_='price')
        price = price_tag.text.strip() if price_tag else 'Price Unavailable'

        # Rating, Colors, Size, Gender
        p_tags = product.find_all('p')
        
        # Default Value
        rating = '0.0'
        colors = '0'
        size = ''
        gender = ''

        for p in p_tags:
            text = p.get_text(strip=True)
            if text.startswith('Rating:'):
                rating = text.split('Rating:')[-1].strip()
            elif 'Colors' in text:
                colors = text.split('Colors')[0].strip()
            elif 'Size:' in text:
                size = text.split('Size:')[-1].strip()
            elif 'Gender:' in text:
                gender = text.split('Gender:')[-1].strip()
        
        product = {
            'Title': title,
            'Price': price,
            'Rating': rating,
            'Colors': colors,
            'Size': size,
            'Gender': gender,
            'Timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }

        return product

    except Exception as e:
        print(f'Error extracting product data: {e}')
        return None
    
def extract_data(base_url):
    """
    Mengekstrak seluruh data dari 1 - 50 halaman
    """
    data = []
    page_number = 1

    while True:
        if page_number == 1:
            url = base_url
        else:
            url = f'{base_url}/page{page_number}'
        print(f'Scraping page: {url}')

        content = fetching_content(url)

        if content:
            soup = BeautifulSoup(content, 'html.parser')
            card_elements = soup.find_all('div', class_='collection-card')  # Pastikan menggunakan elemen yang benar
            
            for card in card_elements:
                products = extract_product_data(card)
                if products:
                    data.append(products)
            
            next_button = soup.find('li', class_='page-item next')
            if next_button:
                page_number += 1
                time.sleep(2)  # Delay setiap halaman
            else:
                print("No 'Next' button, scraping complete.")
                break
        else:
            print(f'Failed to retrieve data from page {page_number}')
            break  # Berhenti jika gagal mengambil data dari halaman

    return data