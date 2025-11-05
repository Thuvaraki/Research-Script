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

# Create the Users table if it doesn't exist
cursor.execute("""
CREATE TABLE IF NOT EXISTS Users (
  UserID VARCHAR(50) PRIMARY KEY,
  Location VARCHAR(255),
  Age INT
)
""")

# Helper function to yield batches
def batched(iterable, size):
    """Yield successive lists of given size from iterable"""
    it = iter(iterable)
    while True:
        batch = list(islice(it, size))
        if not batch:
            break
        yield batch

# Read CSV and prepare data
with open('Users.csv', mode='r', encoding='utf-8') as file:
    reader = csv.DictReader(file, delimiter=';', quotechar='"')
    data = [
        (
            row['UserID'],
            row['Location'],
            int(row['Age']) if row['Age'].isdigit() else None
        )
        for row in reader
    ]

# Insert data in batches
sql = """
INSERT IGNORE INTO users (UserID, Location, Age)
VALUES (%s, %s, %s)
"""

batch_size = 10000
for i, batch in enumerate(batched(data, batch_size), start=1):
    cursor.executemany(sql, batch)
    conn.commit()

# Close connections
cursor.close()
conn.close()

print("All users inserted successfully!")
