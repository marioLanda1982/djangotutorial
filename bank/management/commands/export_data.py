import os
import pandas as pd
from sqlalchemy import create_engine
from django.core.management.base import BaseCommand

class Command(BaseCommand):
    help = 'Export bank_client table to CSV/Parquet in chunks'

    def handle(self, *args, **kwargs):
        # --- Database connection ---
        db_user = 'admin'
        db_password = 'MarLan*10'
        db_host = 'localhost'
        db_name = 'testdb'

        engine = create_engine(f'mysql+mysqlconnector://{db_user}:{db_password}@{db_host}/{db_name}')

        # --- Table name ---
        table_name = 'bank_client'

        # --- Export folder ---
        export_folder = '/home/mariolanda/django/djangotutorial/data_exports/'
        os.makedirs(export_folder, exist_ok=True)

        # --- File paths ---
        output_csv = os.path.join(export_folder, 'bank_client.csv')
        output_parquet_prefix = os.path.join(export_folder, 'bank_client_part')

        # --- Chunk size ---
        chunksize = 100000

        # --- Export CSV in chunks ---
        # first_chunk = True
        # for chunk in pd.read_sql_query(f"SELECT * FROM `{table_name}`", con=engine, chunksize=chunksize):
        #     chunk.to_csv(output_csv, mode='w' if first_chunk else 'a', index=False, header=first_chunk)
        #     first_chunk = False
        #     self.stdout.write(f"Exported {len(chunk)} rows to CSV...")

        # self.stdout.write(f"CSV export completed! File saved at: {output_csv}")

        # --- Export Parquet in chunks ---
        chunk_index = 0
        for chunk in pd.read_sql_query(f"SELECT * FROM `{table_name}`", con=engine, chunksize=chunksize):
            chunk.to_parquet(f'{output_parquet_prefix}{chunk_index}.parquet', index=False)
            self.stdout.write(f"Exported chunk {chunk_index} to Parquet")
            chunk_index += 1

        self.stdout.write(f"Parquet export completed! Files saved in folder: {export_folder}")
