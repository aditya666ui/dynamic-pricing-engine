import os
import psycopg2


def main():
    try:
        conn = psycopg2.connect(
            host=os.getenv('PGHOST'),
            port=int(os.getenv('PGPORT') or 5432),
            user=os.getenv('PGUSER'),
            password=os.getenv('PGPASSWORD'),
            dbname=os.getenv('PGDATABASE'),
            sslmode='require',
        )
        cur = conn.cursor()
        cur.execute('SELECT version();')
        print('Connected OK:', cur.fetchone())
        conn.close()
    except Exception as e:
        print('Connection failed:', e)


if __name__ == '__main__':
    main()
