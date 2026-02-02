-- LMCC v4.1 migration: create apply decision + idempotency schema foundations.
-- All *_utc columns store UTC timestamps.

CREATE TABLE IF NOT EXISTS snapshot_batches (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  created_at_utc DATETIME NOT NULL,
  status ENUM('IN_PROGRESS', 'COMPLETE', 'FAILED') NOT NULL,
  chosen_count INT NOT NULL,
  catalog_size INT NOT NULL,
  rotation_hours INT NOT NULL,
  notes TEXT NULL,
  PRIMARY KEY (id),
  KEY idx_snapshot_batches_created_status (created_at_utc, status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS variant_state (
  variant_id BIGINT UNSIGNED NOT NULL,
  sku VARCHAR(128) NOT NULL,
  current_price_cents INT NOT NULL,
  current_qty INT NOT NULL,
  last_known_strict_break_even_cents INT NULL,
  last_known_strict_calc_at_utc DATETIME NULL,
  status VARCHAR(64) NOT NULL,
  status_reason VARCHAR(255) NULL,
  sell_stop_at_utc DATETIME NULL,
  updated_at_utc DATETIME NOT NULL,
  PRIMARY KEY (variant_id),
  KEY idx_variant_state_sku (sku),
  KEY idx_variant_state_status (status),
  KEY idx_variant_state_updated (updated_at_utc)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS apply_decisions (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  run_id VARCHAR(64) NOT NULL,
  variant_id BIGINT UNSIGNED NOT NULL,
  snapshot_batch_id BIGINT UNSIGNED NOT NULL,
  proposed_price_cents INT NOT NULL,
  proposed_qty INT NOT NULL,
  strict_break_even_cents INT NOT NULL,
  strict_buffer_cents INT NOT NULL,
  decision_status VARCHAR(64) NOT NULL,
  decision_reason VARCHAR(255) NOT NULL,
  fee_basis_cents INT NOT NULL,
  intl_fee_cents INT NOT NULL,
  fvf_cents INT NOT NULL,
  ad_cents INT NOT NULL,
  ship_cents INT NOT NULL,
  reserves_cents INT NOT NULL,
  created_at_utc DATETIME NOT NULL,
  PRIMARY KEY (id),
  KEY idx_apply_decisions_run (run_id),
  KEY idx_apply_decisions_variant_created (variant_id, created_at_utc),
  CONSTRAINT fk_apply_decisions_snapshot_batch
    FOREIGN KEY (snapshot_batch_id) REFERENCES snapshot_batches(id),
  CONSTRAINT fk_apply_decisions_variant
    FOREIGN KEY (variant_id) REFERENCES variant_state(variant_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS apply_idempotency_logs (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  run_id VARCHAR(64) NOT NULL,
  variant_id BIGINT UNSIGNED NOT NULL,
  idempotency_key VARCHAR(128) NOT NULL,
  applied_at_utc DATETIME NOT NULL,
  created_at_utc DATETIME NOT NULL,
  PRIMARY KEY (id),
  UNIQUE KEY uq_apply_idempotency_run_variant (run_id, variant_id),
  UNIQUE KEY uq_apply_idempotency_key (idempotency_key),
  KEY idx_apply_idempotency_created (created_at_utc),
  CONSTRAINT fk_apply_idempotency_variant
    FOREIGN KEY (variant_id) REFERENCES variant_state(variant_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
