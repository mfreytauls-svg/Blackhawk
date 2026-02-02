-- LMCC v4.1 migration: category mapping and variant snapshots.
-- All *_utc columns store UTC timestamps.

CREATE TABLE IF NOT EXISTS sku_category_map (
  sku VARCHAR(128) NOT NULL,
  category_key VARCHAR(128) NOT NULL,
  verified_at_utc DATETIME NOT NULL,
  source VARCHAR(64) NOT NULL,
  PRIMARY KEY (sku),
  KEY idx_sku_category_map_verified (verified_at_utc),
  KEY idx_sku_category_map_category (category_key)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS variant_snapshots (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  snapshot_batch_id BIGINT UNSIGNED NOT NULL,
  variant_id BIGINT UNSIGNED NOT NULL,
  replacement_cost_cents INT NOT NULL,
  replacement_ship_cents INT NOT NULL DEFAULT 0,
  dims_json JSON NOT NULL,
  weight_oz INT NOT NULL,
  listing_ad_pct DECIMAL(7,4) NOT NULL,
  category_key VARCHAR(128) NOT NULL,
  currency CHAR(3) NOT NULL DEFAULT 'USD',
  created_at_utc DATETIME NOT NULL,
  PRIMARY KEY (id),
  KEY idx_variant_snapshots_batch_variant (snapshot_batch_id, variant_id),
  KEY idx_variant_snapshots_variant_created (variant_id, created_at_utc),
  KEY idx_variant_snapshots_category (category_key),
  CONSTRAINT fk_variant_snapshots_snapshot_batch
    FOREIGN KEY (snapshot_batch_id) REFERENCES snapshot_batches(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
