-- Which source named each official. ESPN fills in the referee only when the PL site lists none (Dec 2026).
ALTER TABLE epl.match_officials
    ADD COLUMN source text NOT NULL DEFAULT 'pl_site' CHECK (source IN ('pl_site','espn'));
