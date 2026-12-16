import psycopg2

conn = psycopg2.connect(
    host="localhost",        # or 127.0.0.1
    port=5432,               # the HOST port from `docker ps`
    dbname="mydb",
    user="myuser",
    password="mysecretpassword",
)

cur = conn.cursor()
cur.execute("SELECT version();")
print(cur.fetchone())

cur.close()
conn.close()