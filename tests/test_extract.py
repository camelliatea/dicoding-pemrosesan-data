import unittest
import requests
from bs4 import BeautifulSoup
from unittest.mock import patch, Mock
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from utils.extract import extract_product_data, extract_data, fetching_content

class TestExtract(unittest.TestCase):

    def setUp(self):
        self.sample_html = """
        <div class="collection-card">
            <h3 class="product-title">Jacket 66</h3>
            <span class="price">$29.99</span>
            <p>Rating: 4.5</p>
            <p>3 Colors</p>
            <p>Size: M</p>
            <p>Gender: Unisex</p>
        </div>
        """
        self.soup = BeautifulSoup(self.sample_html, 'html.parser')
        self.card = self.soup.find('div', class_='collection-card')

    def test_extract_data_valid(self):
        """
        Pengujian untuk data produk yang valid.
        """
        result = extract_product_data(self.card)

        self.assertIsInstance(result, dict)
        self.assertEqual(result['Title'], 'Jacket 66')
        self.assertEqual(result['Price'], '$29.99')
        self.assertEqual(result['Rating'], '4.5')
        self.assertEqual(result['Colors'], '3')
        self.assertEqual(result['Size'], 'M')
        self.assertEqual(result['Gender'], 'Unisex')
        self.assertIn('Timestamp', result)

    def test_extract_data_incomplete(self):
        """
        Pengujian untuk data yang tidak lengkap (title dan price tidak tersedia).
        """
        incomplete_html = """
        <div class="collection-card">
            <p>Rating: 4.0</p>
            <p>2 Colors</p>
            <p>Size: L</p>
            <p>Gender: Female</p>
        </div>
        """
        soup = BeautifulSoup(incomplete_html, 'html.parser')
        card = soup.find('div', class_='collection-card')
        result = extract_product_data(card)

        self.assertEqual(result['Title'], 'Unknown Product')
        self.assertEqual(result['Price'], 'Price Unavailable')
        self.assertEqual(result['Rating'], '4.0')
        self.assertEqual(result['Colors'], '2')
        self.assertEqual(result['Size'], 'L')
        self.assertEqual(result['Gender'], 'Female')

    def test_extract_data_empty(self):
        """
        Pengujian untuk data yang kosong.
        """
        empty_html = '<div class="collection-card"></div>'
        soup = BeautifulSoup(empty_html, 'html.parser')
        card = soup.find('div', class_='collection-card')
        result = extract_product_data(card)

        self.assertEqual(result['Title'], 'Unknown Product')
        self.assertEqual(result['Price'], 'Price Unavailable') 


    @patch('utils.extract.requests.Session')
    def test_fetching_content_success(self, mock_session):
        mock_response = Mock()
        mock_response.content = b"<html>Mock Page</html>"
        mock_response.raise_for_status = Mock()
        mock_session.return_value.get.return_value = mock_response

        result = fetching_content("http://fakeurl.com")
        self.assertEqual(result, b"<html>Mock Page</html>")

    @patch('utils.extract.requests.Session')
    def test_fetching_content_failure(self, mock_session_class):
        mock_session = Mock()
        mock_session.get.side_effect = requests.exceptions.RequestException("error")
        mock_session_class.return_value = mock_session

        result = fetching_content("http://fakeurl.com")
        self.assertIsNone(result)

    @patch('utils.extract.fetching_content')
    @patch('utils.extract.time.sleep', return_value=None)  # Bypass sleep
    def test_extract_data_multiple_pages(self, mock_sleep, mock_fetch):
        # Mock page 1 with next button
        html_page1 = '''
        <div class="collection-card">
            <h3 class="product-title">Jacket 239</h3>
            <span class="price">$10</span>
            <p>Rating: 4.0</p>
            <p>3 Colors</p>
            <p>Size: L</p>
            <p>Gender: Male</p>
        </div>
        <li class="page-item next"><a>Next</a></li>
        '''
        # Mock page 2 without next button
        html_page2 = '''
        <div class="collection-card">
            <h3 class="product-title">Hoodie 392</h3>
            <span class="price">$20</span>
            <p>Rating: 3.5</p>
            <p>2 Colors</p>
            <p>Size: S</p>
            <p>Gender: Female</p>
        </div>
        '''
        mock_fetch.side_effect = [html_page1.encode(), html_page2.encode()]

        base_url = "http://mocksite.com"
        data = extract_data(base_url)
        self.assertEqual(len(data), 2)
        self.assertEqual(data[0]['Title'], 'Jacket 239')
        self.assertEqual(data[1]['Title'], 'Hoodie 392')


if __name__ == '__main__':
    unittest.main()