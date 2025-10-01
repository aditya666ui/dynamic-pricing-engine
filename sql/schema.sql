-- Minimal schema for the Dynamic Pricing prototype
CREATE TABLE IF NOT EXISTS products (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    title TEXT NOT NULL,
    status TEXT DEFAULT 'draft',
    attributes_json JSONB,
    owner_user_id TEXT,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT now()
);

CREATE TABLE IF NOT EXISTS variants (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    product_id UUID REFERENCES products(id) ON DELETE CASCADE,
    sku TEXT UNIQUE NOT NULL,
    options_json JSONB,
    lifecycle TEXT
);

CREATE TABLE IF NOT EXISTS price_lists (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    market TEXT,
    channel TEXT,
    currency TEXT,
    sku TEXT,
    base NUMERIC,
    min NUMERIC,
    max NUMERIC,
    rules_json JSONB,
    effective_from TIMESTAMP WITH TIME ZONE DEFAULT now()
);

CREATE TABLE IF NOT EXISTS promotions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    code TEXT UNIQUE,
    discount_pct NUMERIC,
    eligibility_json JSONB,
    valid_from TIMESTAMP WITH TIME ZONE,
    valid_to TIMESTAMP WITH TIME ZONE
);

CREATE TABLE IF NOT EXISTS inventory_cache (
    sku TEXT PRIMARY KEY,
    on_hand INTEGER,
    lead_days INTEGER,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT now()
);

CREATE TABLE IF NOT EXISTS quotes (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    rep_id TEXT,
    customer_json JSONB,
    items_json JSONB,
    bands_json JSONB,
    final_price NUMERIC,
    status TEXT,
    rationale_json JSONB,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT now()
);

CREATE TABLE IF NOT EXISTS audit (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    entity_type TEXT,
    entity_id TEXT,
    action TEXT,
    user_id TEXT,
    diff_json JSONB,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT now()
);
