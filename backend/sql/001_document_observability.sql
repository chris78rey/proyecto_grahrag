-- Observabilidad de la ingesta documental. Idempotente para instalaciones existentes.
ALTER TABLE documents ADD COLUMN IF NOT EXISTS processing_stage VARCHAR(60);
ALTER TABLE documents ADD COLUMN IF NOT EXISTS error_type VARCHAR(120);
ALTER TABLE documents ADD COLUMN IF NOT EXISTS error_message TEXT;
ALTER TABLE documents ADD COLUMN IF NOT EXISTS timings JSONB;
