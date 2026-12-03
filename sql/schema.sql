CREATE TABLE IF NOT EXISTS traces (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id TEXT NOT NULL,
    operation TEXT NOT NULL,
    status TEXT NOT NULL CHECK (status IN ('ok', 'error')),
    latency_ms INT NOT NULL CHECK (latency_ms >= 0),
    error_message TEXT,
    metadata JSONB NOT NULL DEFAULT '{}'::jsonb,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- Serves: WHERE tenant_id = %s ORDER BY created_at DESC LIMIT N
CREATE INDEX IF NOT EXISTS idx_traces_tenant_created_at
    ON traces (tenant_id, created_at DESC);

CREATE TABLE IF NOT EXISTS documents (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id TEXT NOT NULL,
    title TEXT NOT NULL CHECK (char_length(title) BETWEEN 1 AND 255),
    document_type TEXT NOT NULL CHECK (
        document_type IN ('policy_wording', 'irdai_circular', 'claim_form', 'claim_email')
    ),
    content TEXT NOT NULL CHECK (char_length(content) > 0),
    metadata JSONB NOT NULL DEFAULT '{}'::jsonb,
    status TEXT NOT NULL DEFAULT 'ACTIVE' CHECK (status IN ('ACTIVE', 'ARCHIVED')),
    is_deleted BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- Prevents duplicate active titles within the same tenant (allows reuse after soft-delete)
CREATE UNIQUE INDEX IF NOT EXISTS idx_documents_tenant_title_active
    ON documents (tenant_id, title)
    WHERE is_deleted = FALSE;

-- Serves: WHERE tenant_id = %s AND is_deleted = FALSE ORDER BY created_at DESC
CREATE INDEX IF NOT EXISTS idx_documents_tenant_created_active
    ON documents (tenant_id, created_at DESC)
    WHERE is_deleted = FALSE;