-- LMCC v4.1 migration: upgrade existing snapshot_batches installs with rotation fields.
-- Uses IF NOT EXISTS guards where supported by current MySQL/MariaDB runtime.

ALTER TABLE snapshot_batches
  ADD COLUMN IF NOT EXISTS catalog_size INT NOT NULL DEFAULT 0,
  ADD COLUMN IF NOT EXISTS rotation_hours INT NOT NULL DEFAULT 0;

ALTER TABLE snapshot_batches
  ADD COLUMN IF NOT EXISTS notes TEXT NULL;

-- For installations that predate the combined index:
SET @idx_exists := (
  SELECT COUNT(*)
  FROM information_schema.statistics
  WHERE table_schema = DATABASE()
    AND table_name = 'snapshot_batches'
    AND index_name = 'idx_snapshot_batches_created_status'
);
SET @ddl := IF(
  @idx_exists = 0,
  'CREATE INDEX idx_snapshot_batches_created_status ON snapshot_batches (created_at_utc, status)',
  'SELECT 1'
);
PREPARE stmt FROM @ddl;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;
