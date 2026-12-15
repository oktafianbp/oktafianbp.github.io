-- Cloudflare D1 Schema for POST /api/contact (REV 19.1)
-- Stores only hashed IP (SHA-256 non-PII) for stateless sliding-window rate limiting.

CREATE TABLE IF NOT EXISTS inquiries (
  id TEXT PRIMARY KEY,
  created_at TEXT NOT NULL,
  name TEXT NOT NULL,
  email TEXT NOT NULL,
  track TEXT NOT NULL,
  message TEXT NOT NULL,
  ip_hash TEXT NOT NULL DEFAULT ''
);

CREATE INDEX IF NOT EXISTS idx_inquiries_created_at
  ON inquiries (created_at DESC);

CREATE INDEX IF NOT EXISTS idx_inquiries_ip_hash_created_at
  ON inquiries (ip_hash, created_at DESC);
