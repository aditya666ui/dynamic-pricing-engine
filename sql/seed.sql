-- Minimal seed data for local testing
INSERT INTO products (id, title, status) VALUES
  ('00000000-0000-0000-0000-000000000001','Vinyl Window - Standard','published')
ON CONFLICT DO NOTHING;

INSERT INTO variants (id, product_id, sku, options_json) VALUES
  ('00000000-0000-0000-0000-000000000101','00000000-0000-0000-0000-000000000001','W-001','{"size":"standard","color":"white"}')
ON CONFLICT DO NOTHING;

INSERT INTO price_lists (market, channel, currency, sku, base, min, max) VALUES
  ('US','Retail','USD','W-001',250.00,200.00,400.00)
ON CONFLICT DO NOTHING;

INSERT INTO inventory_cache (sku, on_hand, lead_days) VALUES
  ('W-001', 12, 7)
ON CONFLICT DO NOTHING;
