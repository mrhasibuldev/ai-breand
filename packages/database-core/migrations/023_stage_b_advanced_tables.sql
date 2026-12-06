-- NEXUSAI STAGE B - ADVANCED TABLES MIGRATION
-- Migration 023: Add Model Registry, Skills, Agents, Advanced Memory, Evaluation, Audit, Provenance, Multimodal tables
-- This migration adds 20 new tables to complete the 28-table database architecture

SET search_path = nexus, public;

-- ============================================
-- PART 1: MODEL REGISTRY TABLES (3 tables)
-- ============================================

CREATE TABLE IF NOT EXISTS nexus.model_registry (
    id                  uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    model_id            varchar(255) NOT NULL UNIQUE,
    model_name          varchar(255) NOT NULL,
    model_type          varchar(100) NOT NULL,
    architecture        varchar(100),
    parameter_count     bigint,
    checkpoint_path     varchar(500) NOT NULL,
    tokenizer_path      varchar(500),
    vocab_size          integer,
    context_length      integer,
    status              text NOT NULL DEFAULT 'active',
    registered_at       timestamptz NOT NULL DEFAULT clock_timestamp(),
    updated_at          timestamptz NOT NULL DEFAULT clock_timestamp(),
    metadata            jsonb,
    CONSTRAINT model_registry_status_ck CHECK (status IN ('active', 'deprecated', 'experimental', 'retired'))
);

CREATE INDEX IF NOT EXISTS model_registry_model_id_idx ON nexus.model_registry(model_id);
CREATE INDEX IF NOT EXISTS model_registry_status_idx ON nexus.model_registry(status);
CREATE INDEX IF NOT EXISTS model_registry_type_idx ON nexus.model_registry(model_type);

DROP TRIGGER IF EXISTS model_registry_set_updated_at ON nexus.model_registry;
CREATE TRIGGER model_registry_set_updated_at
BEFORE UPDATE ON nexus.model_registry
FOR EACH ROW EXECUTE FUNCTION nexus.set_updated_at();

CREATE TABLE IF NOT EXISTS nexus.model_capabilities (
    id                  uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    model_id            uuid NOT NULL,
    capability_type     varchar(100) NOT NULL,
    capability_name     varchar(255) NOT NULL,
    proficiency_level   varchar(50),
    evidence            text,
    benchmark_score     numeric,
    benchmark_name      varchar(255),
    evaluated_at        timestamptz,
    created_at          timestamptz NOT NULL DEFAULT clock_timestamp(),
    CONSTRAINT model_capabilities_model_fk FOREIGN KEY (model_id)
        REFERENCES nexus.model_registry(id) ON DELETE CASCADE,
    CONSTRAINT model_capabilities_proficiency_ck CHECK (proficiency_level IN ('none', 'basic', 'intermediate', 'advanced', 'expert'))
);

CREATE UNIQUE INDEX IF NOT EXISTS model_capabilities_model_capability_uk
    ON nexus.model_capabilities(model_id, capability_type, capability_name);
CREATE INDEX IF NOT EXISTS model_capabilities_type_idx ON nexus.model_capabilities(capability_type);
CREATE INDEX IF NOT EXISTS model_capabilities_level_idx ON nexus.model_capabilities(proficiency_level);

CREATE TABLE IF NOT EXISTS nexus.model_versions (
    id                  uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    model_id            uuid NOT NULL,
    version             varchar(50) NOT NULL,
    version_number      integer NOT NULL,
    checkpoint_path     varchar(500) NOT NULL,
    checkpoint_hash     varchar(255),
    training_config     jsonb,
    training_dataset    varchar(255),
    training_start      timestamptz,
    training_end        timestamptz,
    is_primary          boolean DEFAULT false,
    status              text NOT NULL DEFAULT 'candidate',
    created_at          timestamptz NOT NULL DEFAULT clock_timestamp(),
    promoted_at         timestamptz,
    retired_at          timestamptz,
    metadata            jsonb,
    CONSTRAINT model_versions_model_fk FOREIGN KEY (model_id)
        REFERENCES nexus.model_registry(id) ON DELETE CASCADE,
    CONSTRAINT model_versions_status_ck CHECK (status IN ('candidate', 'primary', 'deprecated', 'retired'))
);

CREATE INDEX IF NOT EXISTS model_versions_model_idx ON nexus.model_versions(model_id);
CREATE INDEX IF NOT EXISTS model_versions_version_idx ON nexus.model_versions(version_number);
CREATE INDEX IF NOT EXISTS model_versions_status_idx ON nexus.model_versions(status);

-- ============================================
-- PART 2: SKILL REGISTRY TABLES (2 tables)
-- ============================================

CREATE TABLE IF NOT EXISTS nexus.skill_registry (
    id                  uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    skill_id            varchar(255) NOT NULL UNIQUE,
    skill_name          varchar(255) NOT NULL,
    skill_category      varchar(100) NOT NULL,
    description         text,
    input_schema        jsonb,
    output_schema       jsonb,
    model_requirements  jsonb,
    dependencies        jsonb,
    permissions         jsonb,
    execution_handler   varchar(500),
    timeout_ms          integer,
    status              text NOT NULL DEFAULT 'active',
    created_at          timestamptz NOT NULL DEFAULT clock_timestamp(),
    updated_at          timestamptz NOT NULL DEFAULT clock_timestamp(),
    version             varchar(50) DEFAULT '1.0',
    CONSTRAINT skill_registry_status_ck CHECK (status IN ('active', 'deprecated', 'experimental', 'disabled'))
);

CREATE INDEX IF NOT EXISTS skill_registry_category_idx ON nexus.skill_registry(skill_category);
CREATE INDEX IF NOT EXISTS skill_registry_status_idx ON nexus.skill_registry(status);

DROP TRIGGER IF EXISTS skill_registry_set_updated_at ON nexus.skill_registry;
CREATE TRIGGER skill_registry_set_updated_at
BEFORE UPDATE ON nexus.skill_registry
FOR EACH ROW EXECUTE FUNCTION nexus.set_updated_at();

CREATE TABLE IF NOT EXISTS nexus.skill_executions (
    id                  uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    skill_id            varchar(255) NOT NULL,
    account_id          uuid,
    execution_id        varchar(255) NOT NULL,
    input_data          jsonb,
    output_data         jsonb,
    status              text NOT NULL DEFAULT 'pending',
    started_at          timestamptz,
    completed_at        timestamptz,
    error_message       text,
    execution_time_ms   integer,
    retry_count         integer DEFAULT 0,
    created_at          timestamptz NOT NULL DEFAULT clock_timestamp(),
    CONSTRAINT skill_executions_account_fk FOREIGN KEY (account_id)
        REFERENCES nexus.accounts(id) ON DELETE SET NULL,
    CONSTRAINT skill_executions_status_ck CHECK (status IN ('pending', 'running', 'completed', 'failed', 'cancelled'))
);

CREATE INDEX IF NOT EXISTS skill_executions_skill_idx ON nexus.skill_executions(skill_id);
CREATE INDEX IF NOT EXISTS skill_executions_account_idx ON nexus.skill_executions(account_id);
CREATE INDEX IF NOT EXISTS skill_executions_status_idx ON nexus.skill_executions(status);
CREATE INDEX IF NOT EXISTS skill_executions_execution_idx ON nexus.skill_executions(execution_id);

-- ============================================
-- PART 3: AGENT REGISTRY TABLES (3 tables)
-- ============================================

CREATE TABLE IF NOT EXISTS nexus.agent_registry (
    id                  uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    agent_id            varchar(255) NOT NULL UNIQUE,
    agent_name          varchar(255) NOT NULL,
    agent_type          varchar(100) NOT NULL,
    description         text,
    capabilities        jsonb,
    model_dependencies  jsonb,
    tool_dependencies   jsonb,
    requires_permission boolean DEFAULT false,
    status              text NOT NULL DEFAULT 'active',
    created_at          timestamptz NOT NULL DEFAULT clock_timestamp(),
    updated_at          timestamptz NOT NULL DEFAULT clock_timestamp(),
    metadata            jsonb,
    CONSTRAINT agent_registry_status_ck CHECK (status IN ('active', 'disabled', 'experimental'))
);

CREATE INDEX IF NOT EXISTS agent_registry_type_idx ON nexus.agent_registry(agent_type);
CREATE INDEX IF NOT EXISTS agent_registry_status_idx ON nexus.agent_registry(status);

DROP TRIGGER IF EXISTS agent_registry_set_updated_at ON nexus.agent_registry;
CREATE TRIGGER agent_registry_set_updated_at
BEFORE UPDATE ON nexus.agent_registry
FOR EACH ROW EXECUTE FUNCTION nexus.set_updated_at();

CREATE TABLE IF NOT EXISTS nexus.agent_executions (
    id                  uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    agent_id            varchar(255) NOT NULL,
    account_id          uuid NOT NULL,
    execution_id        varchar(255) NOT NULL UNIQUE,
    task_description    text NOT NULL,
    input_data          jsonb,
    output_data         jsonb,
    status              text NOT NULL DEFAULT 'pending',
    started_at          timestamptz,
    completed_at        timestamptz,
    error_message       text,
    execution_time_ms   integer,
    step_count          integer DEFAULT 0,
    steps_completed     integer DEFAULT 0,
    created_at          timestamptz NOT NULL DEFAULT clock_timestamp(),
    CONSTRAINT agent_executions_account_fk FOREIGN KEY (account_id)
        REFERENCES nexus.accounts(id) ON DELETE CASCADE,
    CONSTRAINT agent_executions_status_ck CHECK (status IN ('pending', 'planning', 'executing', 'waiting', 'completed', 'failed', 'cancelled'))
);

CREATE INDEX IF NOT EXISTS agent_executions_agent_idx ON nexus.agent_executions(agent_id);
CREATE INDEX IF NOT EXISTS agent_executions_account_idx ON nexus.agent_executions(account_id);
CREATE INDEX IF NOT EXISTS agent_executions_status_idx ON nexus.agent_executions(status);
CREATE INDEX IF NOT EXISTS agent_executions_execution_idx ON nexus.agent_executions(execution_id);

CREATE TABLE IF NOT EXISTS nexus.agent_tasks (
    id                  uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    agent_execution_id  uuid NOT NULL,
    step_number         integer NOT NULL,
    description         text NOT NULL,
    capability_required varchar(100),
    model_id            varchar(255),
    tool_id             varchar(255),
    input_data          jsonb,
    output_data         jsonb,
    status              text NOT NULL DEFAULT 'pending',
    started_at          timestamptz,
    completed_at        timestamptz,
    error_message       text,
    depends_on          integer[],
    created_at          timestamptz NOT NULL DEFAULT clock_timestamp(),
    CONSTRAINT agent_tasks_execution_fk FOREIGN KEY (agent_execution_id)
        REFERENCES nexus.agent_executions(id) ON DELETE CASCADE,
    CONSTRAINT agent_tasks_status_ck CHECK (status IN ('pending', 'running', 'completed', 'failed', 'skipped'))
);

CREATE INDEX IF NOT EXISTS agent_tasks_execution_idx ON nexus.agent_tasks(agent_execution_id);
CREATE INDEX IF NOT EXISTS agent_tasks_status_idx ON nexus.agent_tasks(status);

-- ============================================
-- PART 4: TOOL PERMISSION TABLES (2 tables)
-- ============================================

CREATE TABLE IF NOT EXISTS nexus.tool_permissions (
    id                  uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    tool_id             varchar(255) NOT NULL UNIQUE,
    tool_name           varchar(255) NOT NULL,
    tool_category       varchar(100) NOT NULL,
    description         text,
    risk_level          varchar(50) NOT NULL DEFAULT 'low',
    approval_required  boolean DEFAULT false,
    allowed_roles       jsonb,
    allowed_agents      jsonb,
    constraints         jsonb,
    status              text NOT NULL DEFAULT 'active',
    created_at          timestamptz NOT NULL DEFAULT clock_timestamp(),
    updated_at          timestamptz NOT NULL DEFAULT clock_timestamp(),
    CONSTRAINT tool_permissions_risk_ck CHECK (risk_level IN ('low', 'medium', 'high', 'critical')),
    CONSTRAINT tool_permissions_status_ck CHECK (status IN ('active', 'disabled'))
);

CREATE INDEX IF NOT EXISTS tool_permissions_category_idx ON nexus.tool_permissions(tool_category);
CREATE INDEX IF NOT EXISTS tool_permissions_risk_idx ON nexus.tool_permissions(risk_level);

DROP TRIGGER IF EXISTS tool_permissions_set_updated_at ON nexus.tool_permissions;
CREATE TRIGGER tool_permissions_set_updated_at
BEFORE UPDATE ON nexus.tool_permissions
FOR EACH ROW EXECUTE FUNCTION nexus.set_updated_at();

CREATE TABLE IF NOT EXISTS nexus.tool_approvals (
    id                  uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    tool_id             varchar(255) NOT NULL,
    account_id          uuid NOT NULL,
    agent_execution_id  uuid,
    request_id          varchar(255) NOT NULL,
    approval_status     text NOT NULL DEFAULT 'pending',
    requested_at       timestamptz NOT NULL DEFAULT clock_timestamp(),
    approved_at         timestamptz,
    approved_by         uuid,
    reason              text,
    CONSTRAINT tool_approvals_account_fk FOREIGN KEY (account_id)
        REFERENCES nexus.accounts(id) ON DELETE CASCADE,
    CONSTRAINT tool_approvals_agent_fk FOREIGN KEY (agent_execution_id)
        REFERENCES nexus.agent_executions(id) ON DELETE SET NULL,
    CONSTRAINT tool_approvals_approver_fk FOREIGN KEY (approved_by)
        REFERENCES nexus.accounts(id) ON DELETE SET NULL,
    CONSTRAINT tool_approvals_status_ck CHECK (approval_status IN ('pending', 'approved', 'denied', 'expired'))
);

CREATE INDEX IF NOT EXISTS tool_approvals_tool_idx ON nexus.tool_approvals(tool_id);
CREATE INDEX IF NOT EXISTS tool_approvals_account_idx ON nexus.tool_approvals(account_id);
CREATE INDEX IF NOT EXISTS tool_approvals_status_idx ON nexus.tool_approvals(approval_status);
CREATE INDEX IF NOT EXISTS tool_approvals_request_idx ON nexus.tool_approvals(request_id);

-- ============================================
-- PART 5: ADVANCED MEMORY TABLES (3 tables)
-- ============================================

CREATE TABLE IF NOT EXISTS nexus.working_memory (
    id                  uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    account_id          uuid NOT NULL,
    session_id          varchar(255) NOT NULL,
    memory_key          varchar(255) NOT NULL,
    memory_value        jsonb NOT NULL,
    ttl_seconds         integer,
    created_at          timestamptz NOT NULL DEFAULT clock_timestamp(),
    expires_at          timestamptz,
    CONSTRAINT working_memory_account_fk FOREIGN KEY (account_id)
        REFERENCES nexus.accounts(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS working_memory_session_idx ON nexus.working_memory(session_id);
CREATE INDEX IF NOT EXISTS working_memory_key_idx ON nexus.working_memory(memory_key);
CREATE INDEX IF NOT EXISTS working_memory_expires_idx ON nexus.working_memory(expires_at) WHERE expires_at IS NOT NULL;

CREATE TABLE IF NOT EXISTS nexus.episodic_memory (
    id                  uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    account_id          uuid NOT NULL,
    episode_id          varchar(255) NOT NULL,
    event_type          varchar(100) NOT NULL,
    event_data          jsonb NOT NULL,
    timestamp           timestamptz NOT NULL DEFAULT clock_timestamp(),
    importance          numeric DEFAULT 0.5,
    associated_conversation_id uuid,
    CONSTRAINT episodic_memory_account_fk FOREIGN KEY (account_id)
        REFERENCES nexus.accounts(id) ON DELETE CASCADE,
    CONSTRAINT episodic_memory_conversation_fk FOREIGN KEY (associated_conversation_id)
        REFERENCES nexus.conversations(id) ON DELETE SET NULL
);

CREATE INDEX IF NOT EXISTS episodic_memory_account_idx ON nexus.episodic_memory(account_id);
CREATE INDEX IF NOT EXISTS episodic_memory_episode_idx ON nexus.episodic_memory(episode_id);
CREATE INDEX IF NOT EXISTS episodic_memory_timestamp_idx ON nexus.episodic_memory(timestamp DESC);
CREATE INDEX IF NOT EXISTS episodic_memory_importance_idx ON nexus.episodic_memory(importance DESC);

CREATE TABLE IF NOT EXISTS nexus.semantic_memory (
    id                  uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    account_id          uuid NOT NULL,
    concept            varchar(255) NOT NULL,
    concept_type       varchar(100) NOT NULL,
    attributes         jsonb,
    relationships      jsonb,
    confidence         numeric DEFAULT 0.5,
    source_type        varchar(100),
    source_id           uuid,
    created_at          timestamptz NOT NULL DEFAULT clock_timestamp(),
    updated_at          timestamptz NOT NULL DEFAULT clock_timestamp(),
    CONSTRAINT semantic_memory_account_fk FOREIGN KEY (account_id)
        REFERENCES nexus.accounts(id) ON DELETE CASCADE,
    CONSTRAINT semantic_memory_confidence_ck CHECK (confidence >= 0 AND confidence <= 1)
);

CREATE INDEX IF NOT EXISTS semantic_memory_account_idx ON nexus.semantic_memory(account_id);
CREATE INDEX IF NOT EXISTS semantic_memory_concept_idx ON nexus.semantic_memory(concept);
CREATE INDEX IF NOT EXISTS semantic_memory_type_idx ON nexus.semantic_memory(concept_type);
CREATE INDEX IF NOT EXISTS semantic_memory_confidence_idx ON nexus.semantic_memory(confidence DESC);

DROP TRIGGER IF EXISTS semantic_memory_set_updated_at ON nexus.semantic_memory;
CREATE TRIGGER semantic_memory_set_updated_at
BEFORE UPDATE ON nexus.semantic_memory
FOR EACH ROW EXECUTE FUNCTION nexus.set_updated_at();

-- ============================================
-- PART 6: EVALUATION TABLES (2 tables)
-- ============================================

CREATE TABLE IF NOT EXISTS nexus.evaluation_benchmarks (
    id                  uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    benchmark_id        varchar(255) NOT NULL UNIQUE,
    benchmark_name      varchar(255) NOT NULL,
    benchmark_category  varchar(100) NOT NULL,
    description         text,
    evaluation_type     varchar(100) NOT NULL,
    test_dataset        varchar(255),
    metrics             jsonb,
    status              text NOT NULL DEFAULT 'active',
    created_at          timestamptz NOT NULL DEFAULT clock_timestamp(),
    updated_at          timestamptz NOT NULL DEFAULT clock_timestamp(),
    CONSTRAINT evaluation_benchmarks_status_ck CHECK (status IN ('active', 'deprecated', 'experimental'))
);

CREATE INDEX IF NOT EXISTS evaluation_benchmarks_category_idx ON nexus.evaluation_benchmarks(benchmark_category);
CREATE INDEX IF NOT EXISTS evaluation_benchmarks_type_idx ON nexus.evaluation_benchmarks(evaluation_type);

DROP TRIGGER IF EXISTS evaluation_benchmarks_set_updated_at ON nexus.evaluation_benchmarks;
CREATE TRIGGER evaluation_benchmarks_set_updated_at
BEFORE UPDATE ON nexus.evaluation_benchmarks
FOR EACH ROW EXECUTE FUNCTION nexus.set_updated_at();

CREATE TABLE IF NOT EXISTS nexus.evaluation_results (
    id                  uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    benchmark_id        varchar(255) NOT NULL,
    model_id            varchar(255) NOT NULL,
    model_version       varchar(50),
    metrics             jsonb NOT NULL,
    overall_score       numeric,
    passed              boolean DEFAULT false,
    evaluation_time_ms  integer,
    evaluated_at        timestamptz NOT NULL DEFAULT clock_timestamp(),
    metadata            jsonb,
    CONSTRAINT evaluation_results_benchmark_fk FOREIGN KEY (benchmark_id)
        REFERENCES nexus.evaluation_benchmarks(benchmark_id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS evaluation_results_benchmark_idx ON nexus.evaluation_results(benchmark_id);
CREATE INDEX IF NOT EXISTS evaluation_results_model_idx ON nexus.evaluation_results(model_id);
CREATE INDEX IF NOT EXISTS evaluation_results_score_idx ON nexus.evaluation_results(overall_score DESC);

-- ============================================
-- PART 7: FEEDBACK AND LEARNING TABLES (2 tables)
-- ============================================

CREATE TABLE IF NOT EXISTS nexus.feedback_records (
    id                  uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    account_id          uuid NOT NULL,
    feedback_type       varchar(100) NOT NULL,
    context_type        varchar(100),
    context_id          uuid,
    rating              integer,
    feedback_text       text,
    metadata            jsonb,
    created_at          timestamptz NOT NULL DEFAULT clock_timestamp(),
    CONSTRAINT feedback_records_account_fk FOREIGN KEY (account_id)
        REFERENCES nexus.accounts(id) ON DELETE CASCADE,
    CONSTRAINT feedback_records_rating_ck CHECK (rating IS NULL OR (rating >= 1 AND rating <= 5))
);

CREATE INDEX IF NOT EXISTS feedback_records_account_idx ON nexus.feedback_records(account_id);
CREATE INDEX IF NOT EXISTS feedback_records_type_idx ON nexus.feedback_records(feedback_type);
CREATE INDEX IF NOT EXISTS feedback_records_context_idx ON nexus.feedback_records(context_type, context_id);

CREATE TABLE IF NOT EXISTS nexus.learning_records (
    id                  uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    account_id          uuid,
    learning_type       varchar(100) NOT NULL,
    source_type         varchar(100),
    source_id           uuid,
    learning_data       jsonb NOT NULL,
    confidence          numeric DEFAULT 0.5,
    applied_at          timestamptz,
    created_at          timestamptz NOT NULL DEFAULT clock_timestamp(),
    CONSTRAINT learning_records_account_fk FOREIGN KEY (account_id)
        REFERENCES nexus.accounts(id) ON DELETE SET NULL,
    CONSTRAINT learning_records_confidence_ck CHECK (confidence >= 0 AND confidence <= 1)
);

CREATE INDEX IF NOT EXISTS learning_records_account_idx ON nexus.learning_records(account_id);
CREATE INDEX IF NOT EXISTS learning_records_type_idx ON nexus.learning_records(learning_type);
CREATE INDEX IF NOT EXISTS learning_records_source_idx ON nexus.learning_records(source_type, source_id);

-- ============================================
-- PART 8: AUDIT AND PROVENANCE TABLES (2 tables)
-- ============================================

CREATE TABLE IF NOT EXISTS nexus.audit_logs (
    id                  uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    account_id          uuid,
    action_type         varchar(100) NOT NULL,
    resource_type       varchar(100) NOT NULL,
    resource_id         uuid,
    changes             jsonb,
    ip_address          varchar(45),
    user_agent          text,
    created_at          timestamptz NOT NULL DEFAULT clock_timestamp(),
    CONSTRAINT audit_logs_account_fk FOREIGN KEY (account_id)
        REFERENCES nexus.accounts(id) ON DELETE SET NULL
);

CREATE INDEX IF NOT EXISTS audit_logs_account_idx ON nexus.audit_logs(account_id);
CREATE INDEX IF NOT EXISTS audit_logs_action_idx ON nexus.audit_logs(action_type);
CREATE INDEX IF NOT EXISTS audit_logs_resource_idx ON nexus.audit_logs(resource_type, resource_id);
CREATE INDEX IF NOT EXISTS audit_logs_created_idx ON nexus.audit_logs(created_at DESC);

CREATE TABLE IF NOT EXISTS nexus.inference_provenance (
    id                  uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    request_id          varchar(255) NOT NULL UNIQUE,
    model_id            varchar(255) NOT NULL,
    checkpoint_sha256   varchar(255),
    tokenizer_id        varchar(255),
    input_text_hash     varchar(255),
    output_text_hash    varchar(255),
    input_tokens        integer,
    output_tokens       integer,
    generation_parameters jsonb,
    timestamp           timestamptz NOT NULL DEFAULT clock_timestamp(),
    latency_ms          numeric,
    device              varchar(50),
    memory_peak_mb      numeric,
    metadata            jsonb
);

CREATE INDEX IF NOT EXISTS inference_provenance_request_idx ON nexus.inference_provenance(request_id);
CREATE INDEX IF NOT EXISTS inference_provenance_model_idx ON nexus.inference_provenance(model_id);
CREATE INDEX IF NOT EXISTS inference_provenance_timestamp_idx ON nexus.inference_provenance(timestamp DESC);

-- ============================================
-- PART 9: MULTIMODAL ASSET TABLES (1 table)
-- ============================================

CREATE TABLE IF NOT EXISTS nexus.multimodal_assets (
    id                  uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    account_id          uuid NOT NULL,
    asset_type          varchar(100) NOT NULL,
    asset_category      varchar(100),
    storage_provider    varchar(50) NOT NULL DEFAULT 's3',
    storage_key         varchar(500) NOT NULL,
    file_size_bytes     bigint,
    mime_type           varchar(100),
    width               integer,
    height              integer,
    duration_seconds    numeric,
    metadata            jsonb,
    status              text NOT NULL DEFAULT 'active',
    created_at          timestamptz NOT NULL DEFAULT clock_timestamp(),
    updated_at          timestamptz NOT NULL DEFAULT clock_timestamp(),
    deleted_at          timestamptz,
    CONSTRAINT multimodal_assets_account_fk FOREIGN KEY (account_id)
        REFERENCES nexus.accounts(id) ON DELETE CASCADE,
    CONSTRAINT multimodal_assets_status_ck CHECK (status IN ('active', 'processing', 'error', 'deleted'))
);

CREATE INDEX IF NOT EXISTS multimodal_assets_account_idx ON nexus.multimodal_assets(account_id);
CREATE INDEX IF NOT EXISTS multimodal_assets_type_idx ON nexus.multimodal_assets(asset_type);
CREATE INDEX IF NOT EXISTS multimodal_assets_status_idx ON nexus.multimodal_assets(status);
CREATE INDEX IF NOT EXISTS multimodal_assets_storage_idx ON nexus.multimodal_assets(storage_key);

DROP TRIGGER IF EXISTS multimodal_assets_set_updated_at ON nexus.multimodal_assets;
CREATE TRIGGER multimodal_assets_set_updated_at
BEFORE UPDATE ON nexus.multimodal_assets
FOR EACH ROW EXECUTE FUNCTION nexus.set_updated_at();

-- ============================================
-- RECORD MIGRATION
-- ============================================

INSERT INTO nexus.schema_migrations (id, applied_at)
VALUES ('023_stage_b_advanced_tables', clock_timestamp())
ON CONFLICT (id) DO NOTHING;
