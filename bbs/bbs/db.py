import psycopg2
from time import sleep

def init_db():
    db = None
    #Retry up to 10 times while Postgres is starting up
    for i in range(10):
        try:
            db = psycopg2.connect(
                dbname="bbs",
                user="postgres",
                password="postgres",
                host="postgres"
            )
            break
        except psycopg2.OperationalError:
            print(f"Waiting for PostgreSQL to be ready (attempt {i + 1}/10)...")
            sleep(1) 
    
    if db is None:
        raise Exception("Could not connect to PostgreSQL after 10 attempts.")

    cur = db.cursor()
    cur.execute("""CREATE TABLE IF NOT EXISTS users 
    (
        id INTEGER PRIMARY KEY GENERATED ALWAYS AS IDENTITY,
        username VARCHAR(255) UNIQUE,
        password VARCHAR(255)
    );""")
    cur.execute("""CREATE TABLE IF NOT EXISTS posts 
    (
        id INTEGER PRIMARY KEY GENERATED ALWAYS AS IDENTITY,
        uid INTEGER,
        content TEXT,
        FOREIGN KEY (uid) REFERENCES users(id)
    );""")
    
    db.commit()
    cur.close()
    return db