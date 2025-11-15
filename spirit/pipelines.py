# Define your item pipelines here
#
# Don't forget to add your pipeline to the ITEM_PIPELINES setting
# See: https://docs.scrapy.org/en/latest/topics/item-pipeline.html


# useful for handling different item types with a single interface
import os
import logging
from dotenv import load_dotenv
import psycopg2
from itemadapter import ItemAdapter
from scrapy.exceptions import DropItem

# Auto-detect .env in project root
load_dotenv()

PG_HOST = os.getenv("PG_HOST")
PG_PORT = os.getenv("PG_PORT")
PG_USER = os.getenv("PG_USER")
PG_PASSWORD = os.getenv("PG_PASSWORD")
PG_DB = os.getenv("PG_DB")


class SpiritPipeline:
    def process_item(self, item, spider):
        return item



class SavingToPostgresPipeline:
    """Save scraped items to PostgreSQL database"""

    def __init__(self):
        self.connection = None
        self.cursor = None

    def open_spider(self, spider):
        self.create_connection()
        self.create_table()

    def close_spider(self, spider):
        if self.cursor:
            self.cursor.close()
        if self.connection:
            self.connection.close()

    def create_connection(self):
        try:
            self.connection = psycopg2.connect(
                host=PG_HOST,
                user=PG_USER,
                password=PG_PASSWORD,
                database=PG_DB,
                port=PG_PORT,
            )
            self.cursor = self.connection.cursor()
            logging.info("PostgreSQL connected")
        except psycopg2.Error as e:
            logging.error(f"PostgreSQL connection failed: {e}")
            raise

    def create_table(self):
        try:
            self.cursor.execute("""
                CREATE TABLE IF NOT EXISTS products (
                    id SERIAL PRIMARY KEY,
                    name VARCHAR(255) NOT NULL,
                    price VARCHAR(50),
                    image TEXT,
                    link TEXT,
                    page INTEGER,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            self.connection.commit()
        except psycopg2.Error as e:
            logging.error(f"Error creating table: {e}")

    def process_item(self, item, spider):
        adapter = ItemAdapter(item)
        self.store_db(adapter)
        return item

    def store_db(self, adapter):
        try:
            self.cursor.execute(
                """INSERT INTO products (name, price, image, link, page) 
                   VALUES (%s, %s, %s, %s, %s)""",
                (
                    adapter.get('name'),
                    adapter.get('price'),
                    adapter.get('image'),
                    adapter.get('link'),
                    adapter.get('page')
                )
            )
            self.connection.commit()
        except psycopg2.Error as e:
            logging.error(f"Insert error: {e}")
            self.connection.rollback()
