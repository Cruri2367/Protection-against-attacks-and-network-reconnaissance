import sqlite3

# Временная учебная база данных
conn = sqlite3.connect(":memory:")
cursor = conn.cursor()

cursor.execute("""
    CREATE TABLE users (
        id INTEGER PRIMARY KEY,
        name TEXT NOT NULL
    )
""")

cursor.executemany(
    "INSERT INTO users (name) VALUES (?)",
    [
        ("admin",),
        ("student",),
        ("O'Connor",)
    ]
)

conn.commit()


# Небезопасная версия
def unsafe_search(name):
    query = f"SELECT * FROM users WHERE name = '{name}'"

    print("SQL query:", query)

    try:
        cursor.execute(query)
        print("Result:", cursor.fetchall())

    except sqlite3.Error:
        print("SQL error")


# Безопасная версия
def safe_search(name):
    cursor.execute(
        "SELECT * FROM users WHERE name = ?",
        (name,)
    )

    print("Result:", cursor.fetchall())


print("--- UNSAFE VERSION ---")

unsafe_search("student")
unsafe_search("O'Connor")

print("\n--- SAFE VERSION ---")

safe_search("student")
safe_search("O'Connor")
safe_search("unknown")

conn.close()