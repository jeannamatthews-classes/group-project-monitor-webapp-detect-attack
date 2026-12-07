import psycopg2

def get_posts(db: psycopg2.connection):
    cur = db.cursor()
    # Parameterized / JOIN query: removes f-string formatting completely
    cur.execute("""
        SELECT users.username, posts.content
        FROM posts
        JOIN users ON posts.uid = users.id
        ORDER BY posts.id;
    """)
    raw_posts = cur.fetchall()
    posts = [{"user": row[0], "body": row[1]} for row in raw_posts]
    db.commit()
    cur.close()
    return posts

def create_post(user: str, body: str, db: psycopg2.connection):
    cur = db.cursor()
    cur.execute(f"SELECT (id) FROM users WHERE username = '{user}';")
    uid = cur.fetchone()[0]
    cur.execute(f"INSERT INTO posts (uid, content) VALUES ({uid},'{body}');")
    db.commit()
    cur.close()

#Security Vulnerability Fix: Prevention of SQL injection by using %s parameterized queries
def create_post_safe(user: str, body: str, db: psycopg2.connection):
    cur = db.cursor()
    try:
        # Parameterizing username prevents second-order SQL injection
        cur.execute("SELECT id FROM users WHERE username = %s;", (user,))
        row = cur.fetchone()
        if row is None:
            return
        uid = row[0]

        # Parameterizing uid and body prevents stacked queries, data dumps, and DROP TABLE
        cur.execute(
            "INSERT INTO posts (uid, content) VALUES (%s, %s);",
            (uid, body)
        )
        db.commit()
    except Exception as e:
        db.rollback()
        print(f"Database error in create_post_safe: {e}")
    finally:
        cur.close()