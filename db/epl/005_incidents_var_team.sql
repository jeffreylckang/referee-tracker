-- The team whose goal, penalty or card VAR reviewed. The website uses it for "VAR for / against" (Dec 2026).
ALTER TABLE epl.incidents ADD COLUMN var_team_id text REFERENCES epl.teams;
