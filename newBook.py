import csv
import mysql.connector

# Connect to MySQL
conn = mysql.connector.connect(
    host='research.cz2kawc88ryp.ap-south-1.rds.amazonaws.com',
    user='Thuvaraki',
    password='Thuva#1208',
    database='BookDB'
)
cursor = conn.cursor()

# Define default image URLs
DEFAULT_IMAGE_S = "https://picsum.photos/100/150"
DEFAULT_IMAGE_M = "https://picsum.photos/200/300"
DEFAULT_IMAGE_L = "https://picsum.photos/400/600"

# SQL template
insert_sql = """
INSERT IGNORE INTO books 
(ISBN, BookTitle, BookAuthor, YearOfPublication, Publisher, ImageURL_S, ImageURL_M, ImageURL_L)
VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
"""

batch_size = 10000
rows = []

with open('book4000k-5000k.csv', mode='r', encoding='utf-8') as file:
    reader = csv.DictReader(file)
    for row in reader:
        isbn = row.get('ISBN', '').strip()
        if not isbn:
            continue  # Skip invalid rows

        title = row.get('Name', 'Unknown Title')
        author = row.get('Authors', 'Unknown Author')
        year_str = row.get('PublishYear', '')
        publisher = row.get('Publisher', 'Unknown Publisher')

        # Convert year to integer if possible
        try:
            year = int(year_str)
        except ValueError:
            year = None

        rows.append((isbn, title, author, year, publisher,
                     DEFAULT_IMAGE_S, DEFAULT_IMAGE_M, DEFAULT_IMAGE_L))

        if len(rows) >= batch_size:
            cursor.executemany(insert_sql, rows)
            conn.commit()
            rows.clear()

# Insert remaining rows
if rows:
    cursor.executemany(insert_sql, rows)
    conn.commit()

print("All data inserted successfully!")

cursor.close()
conn.close()
