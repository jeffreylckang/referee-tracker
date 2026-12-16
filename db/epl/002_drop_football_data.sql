-- football-data.co.uk dropped as a source (Dec 2026). Only pl_site and espn remain.
BEGIN;
ALTER TABLE epl.source_ids   DROP CONSTRAINT source_ids_source_check,
                             ADD CONSTRAINT source_ids_source_check   CHECK (source IN ('pl_site','espn'));
ALTER TABLE epl.needs_review DROP CONSTRAINT needs_review_source_check,
                             ADD CONSTRAINT needs_review_source_check CHECK (source IN ('pl_site','espn'));
COMMIT;
