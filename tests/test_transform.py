import unittest
import pandas as pd
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from utils.transform import transform_data, transform_to_df

class TestTransform(unittest.TestCase):

    def setUp(self):
        self.sample_data = [
            {
                'Title': 'T-shirt 01',
                'Price': '$20.00',
                'Rating': 'Rating: 4.5',
                'Colors': '3',
                'Size': 'M',
                'Gender': 'Unisex',
                'Timestamp': '2025-03-20T12:00:00'
            },
            {
                'Title': 'Unknown Product',
                'Price': 'Price Unavailable',
                'Rating': '0.0',
                'Colors': None,
                'Size': 'L',
                'Gender': 'Male',
                'Timestamp': 'Invalid Date'
            },
            {
                'Title': 'T-shirt 01',  # Duplicate of first
                'Price': '$20.00',
                'Rating': 'Rating: 4.5',
                'Colors': '3',
                'Size': 'M',
                'Gender': 'Unisex',
                'Timestamp': '2025-03-20T12:00:00'
            }
        ]

    def test_transform_to_df_success(self):
        """
        Menguji konversi data valid menjadi DataFrame.
        """
        data = [{'Title': 'Product A', 'Price': '$100', 'Rating': '4.5'}]
        df = transform_to_df(data)
        self.assertIsInstance(df, pd.DataFrame)
        self.assertEqual(len(df), 1)
        self.assertIn('Title', df.columns)

    def test_transform_to_df_failure(self):
        """
        Menguji kegagalan konversi data tidak valid menjadi DataFrame.
        """
        with self.assertRaises(ValueError):
            transform_to_df('Invalid data')

    def test_transform_data_valid(self):
        """
        Menguji kesesuaian data setelah transformasi.
        """
        df = transform_data(self.sample_data)
        self.assertIsInstance(df, pd.DataFrame)
        self.assertEqual(len(df), 1)
        self.assertEqual(df.iloc[0]['Title'], 'T-shirt 01')
        self.assertAlmostEqual(df.iloc[0]['Price'], 320000.0, delta=0.1)
        self.assertEqual(df.iloc[0]['Colors'], 3)
        self.assertEqual(df.iloc[0]['Size'], 'M')
        self.assertEqual(df.iloc[0]['Gender'], 'Unisex')
        self.assertIsInstance(df.iloc[0]['Timestamp'], pd.Timestamp)

    def test_transform_data_invalid_removed(self):
        """
        Menguji apakah data tidak valid berhasil dihapus.
        """
        df = transform_data(self.sample_data)
        self.assertNotIn('Unknown Product', df['Title'].values)
        self.assertNotIn('Price Unavailable', df['Price'].values)

    def test_transform_data_types(self):
        """
        Menguji tipe data kolom setelah transformasi.
        """
        df = transform_data(self.sample_data)
        self.assertTrue(pd.api.types.is_float_dtype(df['Price']))
        self.assertTrue(pd.api.types.is_float_dtype(df['Rating']))
        self.assertTrue(pd.api.types.is_integer_dtype(df['Colors']))
        self.assertTrue(pd.api.types.is_string_dtype(df['Title']))
        self.assertTrue(pd.api.types.is_string_dtype(df['Size']))
        self.assertTrue(pd.api.types.is_string_dtype(df['Gender']))
        self.assertTrue(pd.api.types.is_datetime64_any_dtype(df['Timestamp']))

if __name__ == '__main__':
    unittest.main()