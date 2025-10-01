"""Seed script to load SQL files into a Postgres database.

Usage: set PGHOST/PGUSER/PGPASSWORD/PGDATABASE env vars and run:
  python scripts/seed_supabase.py
"""
import os
import psycopg2

SQL_DIR = os.path.join(os.path.dirname(__file__), '..', 'sql')

def main():
    conn = psycopg2.connect(host=os.environ['PGHOST'], user=os.environ['PGUSER'], password=os.environ['PGPASSWORD'], dbname=os.environ['PGDATABASE'])
    cur = conn.cursor()
    with open(os.path.join(SQL_DIR, 'schema.sql'), 'r', encoding='utf-8') as f:
        cur.execute(f.read())
    with open(os.path.join(SQL_DIR, 'seed.sql'), 'r', encoding='utf-8') as f:
        cur.execute(f.read())
    conn.commit()
    cur.close()
    conn.close()

if __name__ == '__main__':
    main()
