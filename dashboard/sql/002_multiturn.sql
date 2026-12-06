-- Additive only: singleton tables and existing rows are never rewritten.
CREATE TABLE mt_studies (
  namespace text NOT NULL, study_id text NOT NULL,
  source_digest char(64) NOT NULL, sources jsonb NOT NULL,
  audit jsonb NOT NULL, api_failures integer, review_counts jsonb NOT NULL,
  human_reviewed integer NOT NULL, review_raw jsonb NOT NULL,
  imported_at timestamptz NOT NULL DEFAULT now(),
  PRIMARY KEY(namespace, study_id)
);
CREATE TABLE mt_metrics (
  namespace text NOT NULL, study_id text NOT NULL, domain text NOT NULL,
  condition text NOT NULL CHECK(condition IN ('N','W50','H25','H50','R25','R50','K25','K50','S25','S50')),
  ordinal integer NOT NULL, trials integer, accuracy double precision,
  retention_pct double precision, input_reduction_pct double precision,
  total_reduction_pct double precision, overflow_rate double precision,
  non_inferior boolean, raw_metric jsonb NOT NULL, provenance jsonb NOT NULL,
  PRIMARY KEY(namespace,study_id,domain,condition),
  FOREIGN KEY(namespace,study_id) REFERENCES mt_studies(namespace,study_id)
);
CREATE TABLE mt_question_metrics (
  namespace text NOT NULL, study_id text NOT NULL, domain text NOT NULL,
  condition text NOT NULL, turn_type text NOT NULL, accuracy double precision NOT NULL,
  source_path text NOT NULL, source_pointer text NOT NULL,
  PRIMARY KEY(namespace,study_id,domain,condition,turn_type),
  FOREIGN KEY(namespace,study_id,domain,condition) REFERENCES mt_metrics(namespace,study_id,domain,condition)
);
CREATE TABLE mt_trials (
  namespace text NOT NULL, study_id text NOT NULL, scenario_id text NOT NULL,
  turn integer NOT NULL, condition text NOT NULL, sample_index integer NOT NULL,
  raw_record jsonb NOT NULL,
  PRIMARY KEY(namespace,study_id,scenario_id,turn,condition,sample_index),
  FOREIGN KEY(namespace,study_id) REFERENCES mt_studies(namespace,study_id)
);
CREATE TABLE mt_observations (
  namespace text NOT NULL, study_id text NOT NULL, domain text NOT NULL,
  name text NOT NULL, value double precision NOT NULL, source_path text NOT NULL,
  source_pointer text NOT NULL,
  PRIMARY KEY(namespace,study_id,domain,name),
  FOREIGN KEY(namespace,study_id) REFERENCES mt_studies(namespace,study_id)
);
