-- AIYO Property Core Schema (v1)
-- Maps 1:1 to the standard 4-layer local project workspace described in ARCH-001
-- (docs/03_architecture/system_architecture.md).

CREATE EXTENSION IF NOT EXISTS pgcrypto;

-- 1. Projects (maps to 01_User_Input/intake.json)
CREATE TABLE projects (
    project_id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    project_code        TEXT NOT NULL UNIQUE,
    address             TEXT NOT NULL,
    jurisdiction        TEXT NOT NULL,
    lot_dp              TEXT[] NOT NULL DEFAULT '{}',
    purpose             TEXT NOT NULL,
    current_gate        TEXT NOT NULL DEFAULT 'G0'
        CHECK (current_gate IN ('G0', 'G1', 'G2', 'G3', 'G4', 'G5')),
    owner_id            UUID,
    intake_payload      JSONB NOT NULL DEFAULT '{}'::jsonb,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at          TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- 2. Uploaded Assets (maps to 01_User_Input/01..05/* — immutable user uploads)
CREATE TABLE uploaded_assets (
    asset_id            UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    project_id          UUID NOT NULL REFERENCES projects(project_id) ON DELETE CASCADE,
    category            TEXT NOT NULL
        CHECK (category IN (
            'legal_and_title',
            'survey_and_pointcloud',
            'site_photos',
            'existing_designs',
            'market_and_finance',
            'other'
        )),
    original_filename   TEXT NOT NULL,
    mime_type           TEXT,
    byte_size           BIGINT NOT NULL CHECK (byte_size >= 0),
    storage_uri         TEXT NOT NULL,
    sha256              CHAR(64) NOT NULL,
    uploaded_by         UUID,
    uploaded_at         TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE (project_id, category, sha256)
);

CREATE INDEX idx_uploaded_assets_project ON uploaded_assets(project_id);
CREATE INDEX idx_uploaded_assets_category ON uploaded_assets(project_id, category);

-- 3. Site Facts (maps to 02_Site_Intelligence/* — shared across options)
CREATE TABLE site_facts (
    fact_id             UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    project_id          UUID NOT NULL REFERENCES projects(project_id) ON DELETE CASCADE,
    fact_key            TEXT NOT NULL,
    source_type         TEXT NOT NULL
        CHECK (source_type IN ('nsw_portal', 'point_cloud', 'survey', 'dbyd', 'manual')),
    confidence          TEXT NOT NULL
        CHECK (confidence IN ('confirmed', 'point_cloud', 'provisional')),
    payload_json        JSONB NOT NULL DEFAULT '{}'::jsonb,
    source_uri          TEXT,
    source_asset_id     UUID REFERENCES uploaded_assets(asset_id) ON DELETE SET NULL,
    retrieved_at        TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE (project_id, fact_key, source_type)
);

CREATE INDEX idx_site_facts_project ON site_facts(project_id);
CREATE INDEX idx_site_facts_confidence ON site_facts(project_id, confidence);

-- 4. Design Scenarios (maps to 03_Development_Options/<Option>/01_Parameters/*)
CREATE TABLE design_scenarios (
    scenario_id         UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    project_id          UUID NOT NULL REFERENCES projects(project_id) ON DELETE CASCADE,
    option_code         TEXT NOT NULL,
    name                TEXT NOT NULL,
    revision            TEXT NOT NULL CHECK (revision ~ '^R[0-9]{2}$'),
    gate                TEXT NOT NULL DEFAULT 'G2'
        CHECK (gate IN ('G0', 'G1', 'G2', 'G3', 'G4', 'G5')),
    input_hash          CHAR(64) NOT NULL,
    parameters_json     JSONB NOT NULL DEFAULT '{}'::jsonb,
    owner_go            BOOLEAN NOT NULL DEFAULT FALSE,
    reviewer_name       TEXT,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE (project_id, option_code, revision)
);

CREATE INDEX idx_design_scenarios_project ON design_scenarios(project_id);
CREATE INDEX idx_design_scenarios_gate ON design_scenarios(project_id, gate);

-- 5. Compute Jobs (orchestrates cloud_llm / cloud_api / local_* workers)
CREATE TABLE compute_jobs (
    job_id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    project_id          UUID NOT NULL REFERENCES projects(project_id) ON DELETE CASCADE,
    scenario_id         UUID REFERENCES design_scenarios(scenario_id) ON DELETE SET NULL,
    worker_type         TEXT NOT NULL
        CHECK (worker_type IN (
            'cloud_llm',
            'cloud_api',
            'local_pointcloud',
            'local_3d',
            'local_cad'
        )),
    job_kind            TEXT NOT NULL,
    status              TEXT NOT NULL DEFAULT 'queued'
        CHECK (status IN ('queued', 'running', 'succeeded', 'failed', 'cancelled')),
    input_hash          CHAR(64),
    engine_version      TEXT,
    error_message       TEXT,
    queued_at           TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    started_at          TIMESTAMPTZ,
    finished_at         TIMESTAMPTZ
);

CREATE INDEX idx_compute_jobs_project_status ON compute_jobs(project_id, status);
CREATE INDEX idx_compute_jobs_scenario ON compute_jobs(scenario_id);

-- 6. Artifacts (maps to 02_Local_3D_Models/, 03_Local_CAD_Drawings/, 04_Cloud_AI_Reports/, Issued_Packages/)
CREATE TABLE artifacts (
    artifact_id         UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    project_id          UUID NOT NULL REFERENCES projects(project_id) ON DELETE CASCADE,
    scenario_id         UUID REFERENCES design_scenarios(scenario_id) ON DELETE SET NULL,
    job_id              UUID REFERENCES compute_jobs(job_id) ON DELETE SET NULL,
    artifact_kind       TEXT NOT NULL
        CHECK (artifact_kind IN (
            'svg_sheet',
            'pdf_bundle',
            'dxf_envelope',
            'qa_report',
            'preview_png',
            'model_glb',
            'model_blend',
            'cloud_report',
            'issued_package'
        )),
    sheet_code          TEXT,
    revision            TEXT CHECK (revision IS NULL OR revision ~ '^R[0-9]{2}$'),
    display_name_en     TEXT NOT NULL,
    display_name_zh     TEXT NOT NULL,
    storage_uri         TEXT NOT NULL,
    sha256              CHAR(64) NOT NULL,
    byte_size           BIGINT CHECK (byte_size IS NULL OR byte_size >= 0),
    qa_status           TEXT NOT NULL DEFAULT 'concept_review'
        CHECK (qa_status IN (
            'concept_review',
            'warnings',
            'passed',
            'blocked',
            'superseded',
            'issued'
        )),
    qa_summary_json     JSONB NOT NULL DEFAULT '{}'::jsonb,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_artifacts_project ON artifacts(project_id);
CREATE INDEX idx_artifacts_scenario_rev ON artifacts(scenario_id, revision);
CREATE INDEX idx_artifacts_sheet_code ON artifacts(scenario_id, sheet_code);
