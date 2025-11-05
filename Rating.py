import csv
import mysql.connector
from itertools import islice

# Connect to RDS MySQL
conn = mysql.connector.connect(
    host='research.cz2kawc88ryp.ap-south-1.rds.amazonaws.com',
    user='Thuvaraki',
    password='Thuva#1208',
    database='BookDB'
)
cursor = conn.cursor()

# Create the Book_Ratings table if not exists
cursor.execute("""
CREATE TABLE IF NOT EXISTS book_ratings (
  UserID VARCHAR(50),
  ISBN VARCHAR(20),
  BookRating INT,
  FOREIGN KEY (ISBN) REFERENCES Books(ISBN)
)
""")

# Helper function for batching
def batched(iterable, size):
    """Yield successive batches of 'size' from iterable."""
    it = iter(iterable)
    while True:
        batch = list(islice(it, size))
        if not batch:
            break
        yield batch

# Preload all ISBNs from Books table
cursor.execute("SELECT ISBN FROM Books")
existing_isbns = {isbn[0] for isbn in cursor.fetchall()}

# Read Book-Ratings CSV and filter by valid ISBNs
valid_rows = []

with open('Book-Ratings.csv', mode='r', encoding='utf-8') as file:
    reader = csv.DictReader(file, delimiter=';', quotechar='"')
    for row in reader:
        isbn = row.get('ISBN', '').strip()
        if isbn in existing_isbns:
            try:
                rating = int(row.get('BookRating', 0))
                valid_rows.append((row['UserID'], isbn, rating))
            except ValueError:
                continue  # Skip invalid numeric values
       

# Prepare SQL for batch insert
sql = """
INSERT INTO Book_Ratings (UserID, ISBN, BookRating)
VALUES (%s, %s, %s)
"""

# Insert data in batches
batch_size = 5000
for i, batch in enumerate(batched(valid_rows, batch_size), start=1):
    cursor.executemany(sql, batch)
    conn.commit()

print("All data inserted successfully into Book_Ratings table!")

cursor.close()
conn.close()
