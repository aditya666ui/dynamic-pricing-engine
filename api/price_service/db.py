"""Database helper for prototype.

Provides a small abstraction so code can call `get_price_rows(skus)` and
`persist_quote(quote)` without needing Supabase ready. When SUPABASE_* env vars
are configured, this module will use psycopg2 to query Postgres. Otherwise it
falls back to in-memory or local file-backed storage for development.
"""
import os
import json
from typing import Dict, List, Any

# Environment config: supports SUPABASE or direct Postgres via PGHOST/PGUSER
SUPABASE_URL = os.getenv('SUPABASE_URL')
SUPABASE_SERVICE_KEY = os.getenv('SUPABASE_SERVICE_KEY')
PGHOST = os.getenv('PGHOST')
PGUSER = os.getenv('PGUSER')
PGPASSWORD = os.getenv('PGPASSWORD')
PGDATABASE = os.getenv('PGDATABASE')
PGPORT = os.getenv('PGPORT')

LOCAL_DATA_DIR = os.path.join(os.path.dirname(__file__), '..', 'data')
os.makedirs(LOCAL_DATA_DIR, exist_ok=True)
LOCAL_QUOTES_FILE = os.path.join(LOCAL_DATA_DIR, 'quotes.json')


def _load_local_quotes() -> Dict[str, Any]:
    try:
        with open(LOCAL_QUOTES_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception:
        return {}


def _save_local_quotes(qs: Dict[str, Any]):
    with open(LOCAL_QUOTES_FILE, 'w', encoding='utf-8') as f:
        json.dump(qs, f, indent=2)


_POOL = None


def _init_pool():
    """Initialize a psycopg2 connection pool if env vars are present."""
    global _POOL
    if _POOL:
        return _POOL
    try:
        from psycopg2.pool import SimpleConnectionPool
    except Exception:
        return None

    if PGHOST and PGUSER and PGPASSWORD and PGDATABASE:
        try:
            _POOL = SimpleConnectionPool(
                1,
                10,
                host=PGHOST,
                user=PGUSER,
                password=PGPASSWORD,
                dbname=PGDATABASE,
                port=int(PGPORT or 5432),
            )
            return _POOL
        except Exception:
            _POOL = None
            return None
    return None


def _get_conn():
    pool = _init_pool()
    if pool:
        try:
            return pool.getconn()
        except Exception:
            return None
    return None


def _put_conn(conn):
    pool = _POOL
    if pool and conn:
        try:
            pool.putconn(conn)
        except Exception:
            try:
                conn.close()
            except Exception:
                pass


def get_price_rows(skus: List[str]) -> Dict[str, Dict[str, Any]]:
    """Return price rows for given SKUs.

    If database connection is configured (PGHOST etc.), query the price_lists
    table. Otherwise return a local sample for development.
    """
    # Attempt real DB connection
    conn = _get_conn()
    if conn:
        try:
            with conn.cursor() as cur:
                # Use parameterized query, array of SKUs
                cur.execute("SELECT sku, base, min, max FROM price_lists WHERE sku = ANY(%s)", (skus,))
                rows = cur.fetchall()
                result = {r[0]: {'base': float(r[1]), 'min': float(r[2]), 'max': float(r[3])} for r in rows}
                return result
        except Exception:
            # fall back to local if any DB error
            pass
        finally:
            _put_conn(conn)

    # Local fallback sample
    sample = {
        'W-001': {'base': 250.0, 'min': 200.0, 'max': 400.0},
        'D-001': {'base': 150.0, 'min': 120.0, 'max': 300.0},
    }
    return {sku: sample.get(sku, sample[next(iter(sample))]) for sku in skus}


# MDM helpers (local JSON fallback; switch to Postgres when configured)

PRODUCTS_FILE = os.path.join(LOCAL_DATA_DIR, 'products.json')
PRICELISTS_FILE = os.path.join(LOCAL_DATA_DIR, 'pricelists.json')
AUDIT_FILE = os.path.join(LOCAL_DATA_DIR, 'audit.json')


def _load_json(path: str) -> Dict[str, Any]:
    try:
        with open(path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception:
        return {}


def _save_json(path: str, data: Dict[str, Any]):
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2)


def upsert_product(product: Dict[str, Any]) -> str:
    """Create or update a product record. Returns product id."""
    pid = product.get('id')
    if not pid:
        import uuid
        pid = str(uuid.uuid4())
        product['id'] = pid

    # Try DB insert/update if pool available
    conn = _get_conn()
    if conn:
        try:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO products (id, title, status, attributes_json, owner_user_id)
                    VALUES (%s, %s, %s, %s, %s)
                    ON CONFLICT (id) DO UPDATE SET
                      title = EXCLUDED.title,
                      status = EXCLUDED.status,
                      attributes_json = EXCLUDED.attributes_json
                    """,
                    (
                        pid,
                        product.get('title'),
                        product.get('status'),
                        json.dumps(product.get('attributes_json') or {}),
                        product.get('owner_user_id'),
                    ),
                )
                conn.commit()
            return pid
        except Exception:
            pass
        finally:
            _put_conn(conn)

    products = _load_json(PRODUCTS_FILE)
    products[pid] = product
    _save_json(PRODUCTS_FILE, products)
    return pid


def get_product(pid: str) -> Dict[str, Any] | None:
    conn = _get_conn()
    if conn:
        try:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT id, title, status, attributes_json, owner_user_id"
                    " FROM products WHERE id = %s",
                    (pid,),
                )
                row = cur.fetchone()
                if row:
                    return {
                        'id': row[0],
                        'title': row[1],
                        'status': row[2],
                        'attributes_json': row[3],
                        'owner_user_id': row[4],
                    }
        except Exception:
            pass
        finally:
            _put_conn(conn)

    products = _load_json(PRODUCTS_FILE)
    return products.get(pid)


def search_products(search: str | None = None, status: str | None = None) -> List[Dict[str, Any]]:
    conn = _get_conn()
    if conn:
        try:
            with conn.cursor() as cur:
                query = "SELECT id, title, status, attributes_json, owner_user_id FROM products WHERE 1=1"
                params = []
                if status:
                    query += " AND status = %s"
                    params.append(status)
                if search:
                    query += " AND LOWER(title) LIKE %s"
                    params.append(f"%{search.lower()}%")
                cur.execute(query, params)
                rows = cur.fetchall()
                results = []
                for r in rows:
                    results.append(
                        {
                            'id': r[0],
                            'title': r[1],
                            'status': r[2],
                            'attributes_json': r[3],
                            'owner_user_id': r[4],
                        }
                    )
                return results
        except Exception:
            pass
        finally:
            _put_conn(conn)

    products = _load_json(PRODUCTS_FILE)
    results = []
    for p in products.values():
        if status and p.get('status') != status:
            continue
        if search and search.lower() not in p.get('title', '').lower():
            continue
        results.append(p)
    return results


def upsert_pricelist(market: str, channel: str, currency: str, sku: str, data: Dict[str, Any]):
    key = f"{market}|{channel}|{currency}|{sku}"
    conn = _get_conn()
    if conn:
        try:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO price_lists (
                      market, channel, currency, sku, base, min, max, rules_json
                    ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (market, channel, currency, sku) DO UPDATE SET
                      base = EXCLUDED.base,
                      min = EXCLUDED.min,
                      max = EXCLUDED.max,
                      rules_json = EXCLUDED.rules_json
                    """,
                    (
                        market,
                        channel,
                        currency,
                        sku,
                        data.get('base'),
                        data.get('min'),
                        data.get('max'),
                        json.dumps(data.get('rules_json') or {}),
                    ),
                )
                conn.commit()
            return key
        except Exception:
            pass
        finally:
            _put_conn(conn)

    pl = _load_json(PRICELISTS_FILE)
    pl[key] = data
    _save_json(PRICELISTS_FILE, pl)
    return key


def get_pricelist(market: str, channel: str, currency: str, sku: str) -> Dict[str, Any] | None:
    conn = _get_conn()
    if conn:
        try:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT market, channel, currency, sku, base, min, max, rules_json"
                    " FROM price_lists WHERE market=%s AND channel=%s AND currency=%s AND sku=%s",
                    (market, channel, currency, sku),
                )
                row = cur.fetchone()
                if row:
                    return {
                        'market': row[0],
                        'channel': row[1],
                        'currency': row[2],
                        'sku': row[3],
                        'base': float(row[4]),
                        'min': float(row[5]),
                        'max': float(row[6]),
                        'rules_json': row[7],
                    }
        except Exception:
            pass
        finally:
            _put_conn(conn)

    pl = _load_json(PRICELISTS_FILE)
    return pl.get(f"{market}|{channel}|{currency}|{sku}")


def write_audit(entity_type: str, entity_id: str, action: str, user_id: str | None, diff: Any):
    a = _load_json(AUDIT_FILE)
    import datetime
    aid = str(len(a) + 1)
    a[aid] = {
        'id': aid,
        'entity_type': entity_type,
        'entity_id': entity_id,
        'action': action,
        'user_id': user_id,
        'diff': diff,
        'created_at': datetime.datetime.utcnow().isoformat() + 'Z'
    }
    _save_json(AUDIT_FILE, a)
    return aid


def persist_quote(quote: Dict[str, Any]) -> str:
    """Persist the quote record.

    If Postgres is configured this will insert into the quotes table, otherwise
    it stores to a local JSON file. Returns the quote id.
    """
    # Local fallback id generation
    quote_id = quote.get('id')
    if not quote_id:
        import uuid
        quote_id = str(uuid.uuid4())
        quote['id'] = quote_id

    conn = _get_conn()
    if conn:
        try:
            from psycopg2.extras import Json
            with conn.cursor() as cur:
                sql = (
                    "INSERT INTO quotes (id, rep_id, customer_json, items_json, "
                    "bands_json, final_price, status, rationale_json) "
                    "VALUES (%s, %s, %s, %s, %s, %s, %s, %s) "
                    "ON CONFLICT (id) DO UPDATE SET status = EXCLUDED.status"
                )
                params = (
                    quote_id,
                    quote.get('created_by'),
                    Json(quote.get('payload', {}).get('customer') or {}),
                    Json(quote.get('payload', {}).get('items') or []),
                    Json(quote.get('total') or {}),
                    quote.get('final_price'),
                    quote.get('status'),
                    Json(quote.get('rationale') or []),
                )
                cur.execute(sql, params)
                conn.commit()
            return quote_id
        except Exception:
            # On any DB error, fall back to local file storage
            pass
        finally:
            _put_conn(conn)

    # Local file fallback
    quotes = _load_local_quotes()
    quotes[quote_id] = quote
    _save_local_quotes(quotes)
    return quote_id
