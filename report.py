import sqlite3

DB_FILE = "crack_history.db"

def print_header(title):
    print("\n" + "=" * 50)
    print(title)
    print("=" * 50)

def total_runs(conn):
    cur = conn.execute("SELECT COUNT(*) FROM cracked_hashes")
    count = cur.fetchone()[0]
    print_header("TOTAL CRACKING ATTEMPTS RUN")
    print(f"Total runs logged: {count}")

def success_rate(conn):
    print_header("SUCCESS RATE")
    cur = conn.execute("SELECT COUNT(*) FROM cracked_hashes WHERE password_found IS NOT NULL")
    success = cur.fetchone()[0]
    cur = conn.execute("SELECT COUNT(*) FROM cracked_hashes")
    total = cur.fetchone()[0]
    if total == 0:
        print("No data yet.")
        return
    rate = (success / total) * 100
    print(f"Cracked: {success}/{total} ({rate:.1f}%)")

def attempts_per_algorithm(conn):
    print_header("RUNS PER ALGORITHM")
    cur = conn.execute("""
        SELECT algorithm, COUNT(*) as cnt
        FROM cracked_hashes
        GROUP BY algorithm
        ORDER BY cnt DESC
    """)
    for row in cur.fetchall():
        print(f"{row[0]:<10} -> {row[1]} runs")

def fastest_cracks(conn, limit=5):
    print_header(f"TOP {limit} FASTEST CRACKS")
    cur = conn.execute("""
        SELECT password_found, algorithm, time_taken, attempts
        FROM cracked_hashes
        WHERE password_found IS NOT NULL
        ORDER BY time_taken ASC
        LIMIT ?
    """, (limit,))
    for row in cur.fetchall():
        print(f"'{row[0]}' ({row[1]}) -> {row[2]:.4f}s | {row[3]} attempts")

def slowest_cracks(conn, limit=5):
    print_header(f"TOP {limit} SLOWEST CRACKS")
    cur = conn.execute("""
        SELECT password_found, algorithm, time_taken, attempts
        FROM cracked_hashes
        WHERE password_found IS NOT NULL
        ORDER BY time_taken DESC
        LIMIT ?
    """, (limit,))
    for row in cur.fetchall():
        print(f"'{row[0]}' ({row[1]}) -> {row[2]:.4f}s | {row[3]} attempts")

def failed_attempts(conn, limit=5):
    print_header(f"RECENT FAILED ATTEMPTS")
    cur = conn.execute("""
        SELECT timestamp, target_hash, algorithm, wordlist_used
        FROM cracked_hashes
        WHERE password_found IS NULL
        ORDER BY id DESC
        LIMIT ?
    """, (limit,))
    rows = cur.fetchall()
    if not rows:
        print("None — every attempt so far succeeded.")
    for row in rows:
        print(f"{row[0]} | {row[1][:16]}... | {row[2]} | wordlist={row[3]}")

def recent_history(conn, limit=5):
    print_header(f"MOST RECENT {limit} RUNS")
    cur = conn.execute("""
        SELECT timestamp, algorithm, password_found, attempts, time_taken
        FROM cracked_hashes
        ORDER BY id DESC
        LIMIT ?
    """, (limit,))
    for row in cur.fetchall():
        status = row[2] if row[2] else "NOT FOUND"
        print(f"{row[0]} | {row[1]:<8} | result={status:<12} | {row[3]} attempts | {row[4]:.4f}s")

def generate_report():
    conn = sqlite3.connect(DB_FILE)
    total_runs(conn)
    success_rate(conn)
    attempts_per_algorithm(conn)
    fastest_cracks(conn)
    slowest_cracks(conn)
    failed_attempts(conn)
    recent_history(conn)
    conn.close()
    print("\n" + "=" * 50)
    print("END OF REPORT")
    print("=" * 50)

if __name__ == "__main__":
    generate_report()
