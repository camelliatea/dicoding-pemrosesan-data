import unittest
import pandas as pd
from unittest.mock import patch, MagicMock
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from utils.load import load_to_postgresql, save_to_csv, save_to_gsheet, setup_gsheet


class TestLoadToPostgreSQL(unittest.TestCase):

    def setUp(self):
        self.df = pd.DataFrame([{
            'Title': 'T-shirt 99',
            'Price': 250000.0,
            'Rating': 4.8,
            'Colors': 5,
            'Size': 'L',
            'Gender': 'Unisex',
            'Timestamp': '2025-03-20T12:00:00'
        }])
        self.db_url = 'postgresql://postgres:admin123@localhost:5432/fashion_studio'
        self.table_name = 'fashion_studio'

    
    @patch('utils.load.Credentials')
    @patch('utils.load.gspread.authorize')
    def test_setup_gsheet_success(self, mock_authorize, mock_credentials):
        """
        Berhasil setup koneksi Google Sheet.
        """
        mock_sheet = MagicMock()
        mock_gc = MagicMock()
        mock_gc.open_by_key.return_value.sheet1 = mock_sheet
        mock_authorize.return_value = mock_gc

        sheet = setup_gsheet()

        self.assertEqual(sheet, mock_sheet)
        mock_credentials.from_service_account_file.assert_called_once()
        mock_authorize.assert_called_once()

    @patch('utils.load.Credentials')
    @patch('utils.load.gspread.authorize')
    def test_setup_gsheet_fail(self, mock_authorize, mock_credentials):
        """
        Gagal setup Google Sheet karena kesalahan autentikasi.
        """
        mock_credentials.from_service_account_file.side_effect = Exception("Auth failed")

        with self.assertRaises(Exception):
            setup_gsheet()
    
    @patch('utils.load.setup_gsheet')
    def test_save_to_gsheet_success(self, mock_setup_gsheet):
        mock_sheet = MagicMock()
        mock_setup_gsheet.return_value = mock_sheet

        try:
            save_to_gsheet(self.df)
        except Exception:
            self.fail("save_to_gsheet raised Exception unexpectedly!")

        mock_sheet.clear.assert_called_once()
        mock_sheet.update.assert_called_once()
    
    @patch("builtins.open", new_callable=MagicMock)
    def test_save_to_csv_success(self, mock_file):
        try:
            save_to_csv(self.df, "dummy.csv")
        except Exception:
            self.fail("save_to_csv raised Exception unexpectedly!")

    @patch('utils.load.create_engine')
    def test_load_to_postgresql_success(self, mock_create_engine):
        """
        Berhasil memuat data ke postgresql
        """

        mock_engine = MagicMock()
        mock_conn = MagicMock()
        mock_cursor = MagicMock()

        # Simulasikan return dari create_engine dan koneksi
        mock_create_engine.return_value = mock_engine
        mock_engine.raw_connection.return_value = mock_conn
        mock_conn.cursor.return_value = mock_cursor

        # Jalankan fungsi yang diuji
        load_to_postgresql(self.df, self.db_url, self.table_name)

        # Pastikan semua metode penting dipanggil sekali
        mock_create_engine.assert_called_once_with(self.db_url)
        mock_engine.raw_connection.assert_called_once()
        mock_conn.cursor.assert_called_once()
        mock_cursor.copy_expert.assert_called_once()
        mock_conn.commit.assert_called_once()
        mock_cursor.close.assert_called_once()
        mock_conn.close.assert_called_once()

    @patch('utils.load.create_engine')
    def test_load_to_postgresql_fail_copy(self, mock_create_engine):
        """
        Gagal memuat data ke postgresql
        """

        mock_engine = MagicMock()
        mock_conn = MagicMock()
        mock_cursor = MagicMock()

        # Simulasikan error ketika copy_expert dipanggil
        mock_cursor.copy_expert.side_effect = Exception('COPY error')
        mock_create_engine.return_value = mock_engine
        mock_engine.raw_connection.return_value = mock_conn
        mock_conn.cursor.return_value = mock_cursor

        # Pastikan fungsi melempar exception yang sesuai
        with self.assertRaises(Exception) as context:
            load_to_postgresql(self.df, self.db_url, self.table_name)

        self.assertIn('COPY error', str(context.exception))

        # Pastikan rollback dan cleanup tetap dijalankan
        mock_conn.rollback.assert_called_once()
        mock_cursor.close.assert_called_once()
        mock_conn.close.assert_called_once()


if __name__ == '__main__':
    unittest.main()