-- =============================================================================
-- Migration 012: AI provider + model configuration tables
-- =============================================================================

BEGIN;

CREATE SCHEMA IF NOT EXISTS ai;

-- ---------------------------------------------------------------------------
-- 1. ai.providers — which LLM provider is active
-- ---------------------------------------------------------------------------

CREATE TABLE IF NOT EXISTS ai.providers (
    id              uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    name            text NOT NULL UNIQUE,            -- anthropic | deepseek | mistral
    api_key_env     text NOT NULL,                   -- env var holding the API key
    base_url        text,                            -- for OpenAI-compatible endpoints
    is_active       boolean NOT NULL DEFAULT false,
    created_at      timestamptz NOT NULL DEFAULT now(),
    updated_at      timestamptz NOT NULL DEFAULT now()
);

-- ---------------------------------------------------------------------------
-- 2. ai.models — primary / fallback model per provider
-- ---------------------------------------------------------------------------

CREATE TABLE IF NOT EXISTS ai.models (
    id              uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    provider_id     uuid NOT NULL REFERENCES ai.providers(id) ON DELETE CASCADE,
    model_type      text NOT NULL CHECK (model_type IN ('primary', 'fallback')),
    model_id        text NOT NULL,                   -- e.g. claude-sonnet-4-6-20250514
    is_active       boolean NOT NULL DEFAULT true,
    created_at      timestamptz NOT NULL DEFAULT now(),
    updated_at      timestamptz NOT NULL DEFAULT now(),

    UNIQUE (provider_id, model_type, is_active)
);

CREATE INDEX idx_ai_providers_active ON ai.providers (is_active)
    WHERE is_active = true;

CREATE INDEX idx_ai_models_active ON ai.models (provider_id, model_type, is_active)
    WHERE is_active = true;

-- ---------------------------------------------------------------------------
-- 3. Seed defaults
-- ---------------------------------------------------------------------------

INSERT INTO ai.providers (name, api_key_env, base_url, is_active) VALUES
    ('anthropic', 'API_KEY_ANTH',     NULL,                          true),
    ('deepseek',  'DEEPSEEK_API_KEY', 'https://api.deepseek.com',    false),
    ('mistral',   'MISTRAL_API_KEY',  'https://api.mistral.ai/v1',   false)
ON CONFLICT (name) DO NOTHING;

-- Anthropic models (active provider)
WITH anthro AS (SELECT id FROM ai.providers WHERE name = 'anthropic')
INSERT INTO ai.models (provider_id, model_type, model_id) VALUES
    ((SELECT id FROM anthro), 'primary',  'claude-sonnet-4-5'),
    ((SELECT id FROM anthro), 'fallback', 'claude-haiku-4-5')
ON CONFLICT (provider_id, model_type, is_active) DO NOTHING;

-- DeepSeek models
WITH ds AS (SELECT id FROM ai.providers WHERE name = 'deepseek')
INSERT INTO ai.models (provider_id, model_type, model_id) VALUES
    ((SELECT id FROM ds), 'primary',  'deepseek-chat'),
    ((SELECT id FROM ds), 'fallback', 'deepseek-chat')
ON CONFLICT (provider_id, model_type, is_active) DO NOTHING;

-- Mistral models
WITH ms AS (SELECT id FROM ai.providers WHERE name = 'mistral')
INSERT INTO ai.models (provider_id, model_type, model_id) VALUES
    ((SELECT id FROM ms), 'primary',  'mistral-large-latest'),
    ((SELECT id FROM ms), 'fallback', 'mistral-small-latest')
ON CONFLICT (provider_id, model_type, is_active) DO NOTHING;

COMMIT;
