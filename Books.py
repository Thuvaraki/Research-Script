import csv
import mysql.connector
from itertools import islice

conn = mysql.connector.connect(
    host='research.cz2kawc88ryp.ap-south-1.rds.amazonaws.com',
    user='Thuvaraki',
    password='Thuva#1208',
    database='BookDB'
)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS Books (
  ISBN VARCHAR(20) PRIMARY KEY,
  BookTitle VARCHAR(255),
  BookAuthor VARCHAR(255),
  YearOfPublication INT,
  Publisher VARCHAR(255),
  ImageURL_S VARCHAR(255),
  ImageURL_M VARCHAR(255),
  ImageURL_L VARCHAR(255)
)
""")

def batched(iterable, size):
    """Helper function to yield lists of size 'size'"""
    it = iter(iterable)
    while True:
        batch = list(islice(it, size))
        if not batch:
            break
        yield batch

with open('Books.csv', mode='r', encoding='utf-8') as file:
    reader = csv.DictReader(file, delimiter=';', quotechar='"')
    data = [
        (
            row['ISBN'], row['BookTitle'], row['BookAuthor'],
            int(row['YearOfPublication']) if row['YearOfPublication'].isdigit() else None,
            row['Publisher'], row['ImageURL_S'], row['ImageURL_M'], row['ImageURL_L']
        )
        for row in reader
    ]

sql = """
INSERT IGNORE INTO books
(ISBN, BookTitle, BookAuthor, YearOfPublication, Publisher, ImageURL_S, ImageURL_M, ImageURL_L)
VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
"""

batch_size = 5000
for batch in batched(data, batch_size):
    cursor.executemany(sql, batch)
    conn.commit()

cursor.close()
conn.close()
