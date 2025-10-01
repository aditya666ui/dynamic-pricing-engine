import os
import psycopg2


def query_one(cur, sql, params=None):
    cur.execute(sql, params or ())
    return cur.fetchone()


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

        # Check tables exist and row counts
        tables = ['products', 'price_lists', 'quotes']
        print('Seed verification report:')
        for t in tables:
            try:
                cur.execute(f"SELECT COUNT(*) FROM {t};")
                cnt = cur.fetchone()[0]
                print(f"  {t}: {cnt} rows")
            except Exception as e:
                print(f"  {t}: error or missing (", e, ")")

        # Print a few sample rows if present
        try:
            cur.execute("SELECT id, title, status FROM products LIMIT 5;")
            rows = cur.fetchall()
            print('\nSample products:')
            for r in rows:
                print(' ', r)
        except Exception:
            pass

        try:
            cur.execute("SELECT market, sku, base, min, max FROM price_lists LIMIT 5;")
            rows = cur.fetchall()
            print('\nSample price_lists:')
            for r in rows:
                print(' ', r)
        except Exception:
            pass

        try:
            cur.execute("SELECT id, status, final_price FROM quotes LIMIT 5;")
            rows = cur.fetchall()
            print('\nSample quotes:')
            for r in rows:
                print(' ', r)
        except Exception:
            pass

        cur.close()
        conn.close()
    except Exception as e:
        print('Connection failed or error:', e)


if __name__ == '__main__':
    main()
