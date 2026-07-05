CREATE EXTENSION IF NOT EXISTS pgcrypto;

CREATE TYPE organization_role AS ENUM (
    'OWNER',
    'ADMIN',
    'MEMBER',
    'VIEWER'
);

CREATE TYPE retry_strategy AS ENUM (
    'FIXED',
    'LINEAR',
    'EXPONENTIAL'
);

CREATE TYPE queue_status AS ENUM (
    'ACTIVE',
    'PAUSED'
);

CREATE TYPE schedule_type AS ENUM (
    'ONE_TIME',
    'RECURRING'
);

CREATE TYPE worker_status AS ENUM (
    'ACTIVE',
    'DRAINING',
    'OFFLINE'
);

CREATE TYPE heartbeat_status AS ENUM (
    'HEALTHY',
    'UNHEALTHY'
);

CREATE TYPE job_status AS ENUM (
    'SCHEDULED',
    'QUEUED',
    'CLAIMED',
    'RUNNING',
    'COMPLETED',
    'FAILED',
    'RETRYING',
    'ORPHANED',
    'DEAD_LETTERED',
    'CANCELLED'
);

CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    full_name VARCHAR(150) NOT NULL,
    email VARCHAR(255) NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    last_login_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE organizations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(200) NOT NULL UNIQUE,
    description TEXT,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE organization_members (
    organization_id UUID NOT NULL,
    user_id UUID NOT NULL,
    role organization_role NOT NULL DEFAULT 'MEMBER',
    joined_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,

    PRIMARY KEY (organization_id, user_id),

    FOREIGN KEY (organization_id)
        REFERENCES organizations(id)
        ON DELETE CASCADE,

    FOREIGN KEY (user_id)
        REFERENCES users(id)
        ON DELETE CASCADE
);

CREATE TABLE projects (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    organization_id UUID NOT NULL,

    name VARCHAR(200) NOT NULL,

    description TEXT,

    is_active BOOLEAN NOT NULL DEFAULT TRUE,

    created_by UUID NOT NULL,

    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,

    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_project_organization
        FOREIGN KEY (organization_id)
        REFERENCES organizations(id)
        ON DELETE CASCADE,

    CONSTRAINT fk_project_creator
        FOREIGN KEY (created_by)
        REFERENCES users(id)
        ON DELETE RESTRICT,

    CONSTRAINT uq_project_name_per_org
        UNIQUE (organization_id, name)
);

CREATE TABLE retry_policies (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    name VARCHAR(100) NOT NULL UNIQUE,

    strategy retry_strategy NOT NULL,

    base_delay_seconds INTEGER NOT NULL,

    max_delay_seconds INTEGER NOT NULL,

    multiplier NUMERIC(6,2) NOT NULL DEFAULT 2.00,

    max_attempts INTEGER NOT NULL,

    is_active BOOLEAN NOT NULL DEFAULT TRUE,

    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,

    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT ck_retry_base_delay
        CHECK (base_delay_seconds >= 0),

    CONSTRAINT ck_retry_max_delay
        CHECK (max_delay_seconds >= base_delay_seconds),

    CONSTRAINT ck_retry_multiplier
        CHECK (multiplier >= 1),

    CONSTRAINT ck_retry_attempts
        CHECK (max_attempts > 0)
);

CREATE TABLE queues (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    project_id UUID NOT NULL,

    retry_policy_id UUID NOT NULL,

    name VARCHAR(200) NOT NULL,

    description TEXT,

    priority INTEGER NOT NULL DEFAULT 0,

    max_concurrency INTEGER NOT NULL DEFAULT 5,

    status queue_status NOT NULL DEFAULT 'ACTIVE',

    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,

    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_queue_project
        FOREIGN KEY (project_id)
        REFERENCES projects(id)
        ON DELETE CASCADE,

    CONSTRAINT fk_queue_retry_policy
        FOREIGN KEY (retry_policy_id)
        REFERENCES retry_policies(id)
        ON DELETE RESTRICT,

    CONSTRAINT uq_queue_name_per_project
        UNIQUE(project_id, name),

    CONSTRAINT ck_queue_priority
        CHECK(priority >= 0),

    CONSTRAINT ck_queue_concurrency
        CHECK(max_concurrency > 0)
);

CREATE TABLE job_batches (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    queue_id UUID NOT NULL,

    created_by UUID NOT NULL,

    name VARCHAR(200),

    total_jobs INTEGER NOT NULL DEFAULT 0,

    completed_jobs INTEGER NOT NULL DEFAULT 0,

    failed_jobs INTEGER NOT NULL DEFAULT 0,

    cancelled_jobs INTEGER NOT NULL DEFAULT 0,

    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,

    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_batch_queue
        FOREIGN KEY(queue_id)
        REFERENCES queues(id)
        ON DELETE CASCADE,

    CONSTRAINT fk_batch_creator
        FOREIGN KEY(created_by)
        REFERENCES users(id)
        ON DELETE RESTRICT,

    CONSTRAINT ck_batch_total
        CHECK(total_jobs >= 0),

    CONSTRAINT ck_batch_completed
        CHECK(completed_jobs >= 0),

    CONSTRAINT ck_batch_failed
        CHECK(failed_jobs >= 0),

    CONSTRAINT ck_batch_cancelled
        CHECK(cancelled_jobs >= 0)
);

CREATE TABLE scheduled_jobs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    queue_id UUID NOT NULL,

    created_by UUID NOT NULL,

    name VARCHAR(200) NOT NULL,

    schedule_type schedule_type NOT NULL,

    cron_expression VARCHAR(255),

    execute_at TIMESTAMPTZ,

    timezone VARCHAR(100) NOT NULL DEFAULT 'UTC',

    payload JSONB NOT NULL,

    priority INTEGER NOT NULL DEFAULT 0,

    is_active BOOLEAN NOT NULL DEFAULT TRUE,

    last_run_at TIMESTAMPTZ,

    next_run_at TIMESTAMPTZ,

    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,

    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_schedule_queue
        FOREIGN KEY(queue_id)
        REFERENCES queues(id)
        ON DELETE CASCADE,

    CONSTRAINT fk_schedule_creator
        FOREIGN KEY(created_by)
        REFERENCES users(id)
        ON DELETE RESTRICT,

    CONSTRAINT ck_schedule_priority
        CHECK(priority >= 0),

    CONSTRAINT ck_schedule_definition
        CHECK(
            (schedule_type = 'ONE_TIME' AND execute_at IS NOT NULL)
            OR
            (schedule_type = 'RECURRING' AND cron_expression IS NOT NULL)
        )
);

CREATE TABLE workers (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    hostname VARCHAR(255) NOT NULL,

    worker_identifier VARCHAR(255) NOT NULL UNIQUE,

    software_version VARCHAR(100),

    status worker_status NOT NULL DEFAULT 'ACTIVE',

    current_load INTEGER NOT NULL DEFAULT 0,

    max_concurrency INTEGER NOT NULL DEFAULT 5,

    graceful_shutdown BOOLEAN NOT NULL DEFAULT FALSE,

    last_heartbeat_at TIMESTAMPTZ,

    started_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,

    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,

    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT ck_worker_load
        CHECK (current_load >= 0),

    CONSTRAINT ck_worker_concurrency
        CHECK (max_concurrency > 0)
);

CREATE TABLE worker_heartbeats (
    id BIGSERIAL PRIMARY KEY,

    worker_id UUID NOT NULL,

    heartbeat_time TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,

    status heartbeat_status NOT NULL DEFAULT 'HEALTHY',

    cpu_usage NUMERIC(5,2),

    memory_usage NUMERIC(5,2),

    active_jobs INTEGER NOT NULL DEFAULT 0,

    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_heartbeat_worker
        FOREIGN KEY(worker_id)
        REFERENCES workers(id)
        ON DELETE CASCADE,

    CONSTRAINT ck_cpu_usage
        CHECK(cpu_usage IS NULL OR (cpu_usage >= 0 AND cpu_usage <= 100)),

    CONSTRAINT ck_memory_usage
        CHECK(memory_usage IS NULL OR (memory_usage >= 0 AND memory_usage <= 100)),

    CONSTRAINT ck_active_jobs
        CHECK(active_jobs >= 0)
);

CREATE TABLE jobs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    queue_id UUID NOT NULL,

    batch_id UUID,

    scheduled_job_id UUID,

    current_worker_id UUID,

    idempotency_key VARCHAR(255),

    name VARCHAR(255) NOT NULL,

    payload JSONB NOT NULL,

    priority INTEGER NOT NULL DEFAULT 0,

    status job_status NOT NULL DEFAULT 'QUEUED',

    attempt_count INTEGER NOT NULL DEFAULT 0,

    max_attempts INTEGER NOT NULL DEFAULT 3,

    scheduled_at TIMESTAMPTZ,

    claimed_at TIMESTAMPTZ,

    started_at TIMESTAMPTZ,

    completed_at TIMESTAMPTZ,

    timeout_seconds INTEGER NOT NULL DEFAULT 300,

    created_by UUID NOT NULL,

    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,

    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_job_queue
        FOREIGN KEY(queue_id)
        REFERENCES queues(id)
        ON DELETE CASCADE,

    CONSTRAINT fk_job_batch
        FOREIGN KEY(batch_id)
        REFERENCES job_batches(id)
        ON DELETE SET NULL,

    CONSTRAINT fk_job_schedule
        FOREIGN KEY(scheduled_job_id)
        REFERENCES scheduled_jobs(id)
        ON DELETE SET NULL,

    CONSTRAINT fk_job_creator
        FOREIGN KEY(created_by)
        REFERENCES users(id)
        ON DELETE RESTRICT,

    CONSTRAINT ck_job_priority
        CHECK(priority >= 0),

    CONSTRAINT ck_job_attempt
        CHECK(attempt_count >= 0),

    CONSTRAINT ck_job_max_attempts
        CHECK(max_attempts > 0),

    CONSTRAINT fk_job_worker
    FOREIGN KEY(current_worker_id)
    REFERENCES workers(id)
    ON DELETE SET NULL,

    CONSTRAINT ck_job_timeout
        CHECK(timeout_seconds > 0)
);


CREATE TABLE job_executions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    job_id UUID NOT NULL,

    worker_id UUID,

    attempt_number INTEGER NOT NULL,

    status job_status NOT NULL,

    started_at TIMESTAMPTZ,

    completed_at TIMESTAMPTZ,

    duration_ms BIGINT,

    error_message TEXT,

    result JSONB,

    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,

    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_execution_job
        FOREIGN KEY(job_id)
        REFERENCES jobs(id)
        ON DELETE CASCADE,

    CONSTRAINT fk_execution_worker
        FOREIGN KEY(worker_id)
        REFERENCES workers(id)
        ON DELETE SET NULL,

    CONSTRAINT ck_execution_attempt
        CHECK(attempt_number > 0),

    CONSTRAINT ck_execution_duration
        CHECK(duration_ms IS NULL OR duration_ms >= 0),

    CONSTRAINT uq_job_attempt
        UNIQUE(job_id, attempt_number)
);

CREATE TABLE job_logs (
    id BIGSERIAL PRIMARY KEY,

    job_execution_id UUID NOT NULL,

    log_level VARCHAR(20) NOT NULL,

    message TEXT NOT NULL,

    logged_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_job_log_execution
        FOREIGN KEY (job_execution_id)
        REFERENCES job_executions(id)
        ON DELETE CASCADE,

    CONSTRAINT ck_log_level
        CHECK (
            log_level IN (
                'TRACE',
                'DEBUG',
                'INFO',
                'WARN',
                'ERROR',
                'FATAL'
            )
        )
);

CREATE TABLE dead_letter_jobs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

    job_id UUID NOT NULL,

    job_execution_id UUID,

    failure_reason TEXT NOT NULL,

    payload_snapshot JSONB NOT NULL,

    moved_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,

    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_dlq_job
        FOREIGN KEY(job_id)
        REFERENCES jobs(id)
        ON DELETE CASCADE,

    CONSTRAINT fk_dlq_execution
        FOREIGN KEY(job_execution_id)
        REFERENCES job_executions(id)
        ON DELETE SET NULL,

    CONSTRAINT uq_dlq_execution
        UNIQUE(job_execution_id)
);

CREATE UNIQUE INDEX uq_job_idempotency
ON jobs(queue_id, idempotency_key)
WHERE idempotency_key IS NOT NULL;

CREATE INDEX idx_queue_project
ON queues(project_id);

CREATE INDEX idx_queue_status
ON queues(status);

CREATE INDEX idx_queue_priority
ON queues(priority DESC);

CREATE INDEX idx_job_queue_status_priority
ON jobs(queue_id, status, priority DESC, created_at);

CREATE INDEX idx_job_status_scheduled
ON jobs(status, scheduled_at);

CREATE INDEX idx_job_worker
ON jobs(current_worker_id);

CREATE INDEX idx_job_worker_status
ON jobs(current_worker_id, status);

CREATE INDEX idx_job_batch
ON jobs(batch_id);

CREATE INDEX idx_job_schedule
ON jobs(scheduled_job_id);

CREATE INDEX idx_job_created_at
ON jobs(created_at);

CREATE INDEX idx_execution_job
ON job_executions(job_id);

CREATE INDEX idx_execution_worker
ON job_executions(worker_id);

CREATE INDEX idx_execution_status
ON job_executions(status);

CREATE INDEX idx_execution_started
ON job_executions(started_at);

CREATE INDEX idx_worker_status
ON workers(status);

CREATE INDEX idx_worker_last_heartbeat
ON workers(last_heartbeat_at);

CREATE INDEX idx_heartbeat_worker
ON worker_heartbeats(worker_id, heartbeat_time DESC);

CREATE INDEX idx_schedule_due
ON scheduled_jobs(next_run_at, queue_id)
WHERE is_active = TRUE;

CREATE INDEX idx_schedule_queue
ON scheduled_jobs(queue_id);

CREATE INDEX idx_dlq_job
ON dead_letter_jobs(job_id);

CREATE INDEX idx_dlq_moved
ON dead_letter_jobs(moved_at);

CREATE INDEX idx_logs_execution
ON job_logs(job_execution_id);

CREATE INDEX idx_logs_time
ON job_logs(logged_at);

CREATE OR REPLACE FUNCTION update_updated_at()
RETURNS TRIGGER AS
$$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$
LANGUAGE plpgsql;

CREATE OR REPLACE FUNCTION validate_batch_queue()
RETURNS TRIGGER AS
$$
DECLARE
    batch_queue UUID;
BEGIN
    IF NEW.batch_id IS NULL THEN
        RETURN NEW;
    END IF;

    SELECT queue_id
    INTO batch_queue
    FROM job_batches
    WHERE id = NEW.batch_id;

    IF batch_queue IS NULL THEN
        RAISE EXCEPTION 'Batch % does not exist.', NEW.batch_id;
    END IF;

    IF batch_queue <> NEW.queue_id THEN
        RAISE EXCEPTION
            'Job queue (%) must match batch queue (%).',
            NEW.queue_id,
            batch_queue;
    END IF;

    RETURN NEW;
END;
$$
LANGUAGE plpgsql;

CREATE OR REPLACE FUNCTION prevent_batch_queue_change()
RETURNS TRIGGER AS
$$
BEGIN
    IF OLD.queue_id <> NEW.queue_id THEN
        RAISE EXCEPTION
        'Cannot change queue of an existing batch.';
    END IF;

    RETURN NEW;
END;
$$
LANGUAGE plpgsql;

CREATE OR REPLACE FUNCTION update_worker_last_heartbeat()
RETURNS TRIGGER AS
$$
BEGIN
    UPDATE workers
    SET last_heartbeat_at = NEW.heartbeat_time
    WHERE id = NEW.worker_id;

    RETURN NEW;
END;
$$
LANGUAGE plpgsql;

CREATE TRIGGER trg_users_updated_at
BEFORE UPDATE ON users
FOR EACH ROW
EXECUTE FUNCTION update_updated_at();

CREATE TRIGGER trg_organizations_updated_at
BEFORE UPDATE ON organizations
FOR EACH ROW
EXECUTE FUNCTION update_updated_at();

CREATE TRIGGER trg_projects_updated_at
BEFORE UPDATE ON projects
FOR EACH ROW
EXECUTE FUNCTION update_updated_at();

CREATE TRIGGER trg_retry_policies_updated_at
BEFORE UPDATE ON retry_policies
FOR EACH ROW
EXECUTE FUNCTION update_updated_at();

CREATE TRIGGER trg_queues_updated_at
BEFORE UPDATE ON queues
FOR EACH ROW
EXECUTE FUNCTION update_updated_at();

CREATE TRIGGER trg_job_batches_updated_at
BEFORE UPDATE ON job_batches
FOR EACH ROW
EXECUTE FUNCTION update_updated_at();

CREATE TRIGGER trg_scheduled_jobs_updated_at
BEFORE UPDATE ON scheduled_jobs
FOR EACH ROW
EXECUTE FUNCTION update_updated_at();

CREATE TRIGGER trg_jobs_updated_at
BEFORE UPDATE ON jobs
FOR EACH ROW
EXECUTE FUNCTION update_updated_at();

CREATE TRIGGER trg_workers_updated_at
BEFORE UPDATE ON workers
FOR EACH ROW
EXECUTE FUNCTION update_updated_at();

CREATE TRIGGER trg_job_executions_updated_at
BEFORE UPDATE ON job_executions
FOR EACH ROW
EXECUTE FUNCTION update_updated_at();

CREATE TRIGGER trg_validate_batch_queue
BEFORE INSERT OR UPDATE
ON jobs
FOR EACH ROW
EXECUTE FUNCTION validate_batch_queue();

CREATE TRIGGER trg_prevent_batch_queue_change
BEFORE UPDATE OF queue_id
ON job_batches
FOR EACH ROW
EXECUTE FUNCTION prevent_batch_queue_change();

CREATE TRIGGER trg_update_worker_last_heartbeat
AFTER INSERT
ON worker_heartbeats
FOR EACH ROW
EXECUTE FUNCTION update_worker_last_heartbeat();

CREATE OR REPLACE VIEW queue_statistics AS
SELECT
    q.id AS queue_id,
    q.project_id,
    q.name AS queue_name,
    q.status,
    q.priority,
    q.max_concurrency,

    COUNT(j.id) AS total_jobs,

    COUNT(*) FILTER (
        WHERE j.status='QUEUED'
    ) AS queued_jobs,

    COUNT(*) FILTER (
        WHERE j.status='CLAIMED'
    ) AS claimed_jobs,

    COUNT(*) FILTER (
    WHERE j.status = 'ORPHANED'
) AS orphaned_jobs,

    COUNT(*) FILTER (
        WHERE j.status='RUNNING'
    ) AS running_jobs,

    COUNT(*) FILTER (
        WHERE j.status='RETRYING'
    ) AS retrying_jobs,

    COUNT(*) FILTER (
        WHERE j.status='COMPLETED'
    ) AS completed_jobs,

    COUNT(*) FILTER (
        WHERE j.status='FAILED'
    ) AS failed_jobs,

    COUNT(*) FILTER (
        WHERE j.status='DEAD_LETTERED'
    ) AS dead_letter_jobs,

    COUNT(*) FILTER (
        WHERE j.status='CANCELLED'
    ) AS cancelled_jobs,

    AVG(je.duration_ms)
        FILTER (
            WHERE je.duration_ms IS NOT NULL
        ) AS average_execution_ms,

    MAX(je.completed_at) AS last_completed_job

FROM queues q

LEFT JOIN jobs j
ON q.id = j.queue_id

LEFT JOIN job_executions je
ON je.job_id = j.id

GROUP BY
    q.id,
    q.project_id,
    q.name,
    q.status,
    q.priority,
    q.max_concurrency;

