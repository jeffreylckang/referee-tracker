-- EPL tables. Source of truth: .claude/schemas/epl/*.schema.json
-- Fixed lists use CHECK constraints (not Postgres ENUM types) so they are easy to change later.

BEGIN;

CREATE SCHEMA epl;

CREATE TABLE epl.teams (
    team_id       text PRIMARY KEY,                -- Premier League site ID
    name          text NOT NULL,
    short_name    text NOT NULL,
    abbreviation  text NOT NULL CHECK (abbreviation ~ '^[A-Z]{3}$'),
    search_key    text NOT NULL
);

CREATE TABLE epl.players (
    player_id      text PRIMARY KEY,               -- Premier League site ID
    first_name     text,                           -- null for single-name players
    last_name      text,
    full_name      text NOT NULL,
    search_key     text NOT NULL,
    main_position  text CHECK (main_position IN ('Goalkeeper','Defender','Midfielder','Forward'))
);

CREATE TABLE epl.officials (
    official_id  integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,   -- our own ID
    first_name   text NOT NULL,
    last_name    text NOT NULL,
    full_name    text NOT NULL,
    search_key   text NOT NULL
);

CREATE TABLE epl.matches (
    match_id       text PRIMARY KEY,               -- Premier League site ID
    season         text NOT NULL CHECK (season ~ '^\d{4}-\d{2}$'),
    matchweek      smallint NOT NULL CHECK (matchweek BETWEEN 1 AND 38),
    kickoff_utc    timestamptz NOT NULL,
    match_date_uk  date NOT NULL,
    home_team_id   text NOT NULL REFERENCES epl.teams,
    away_team_id   text NOT NULL REFERENCES epl.teams,
    home_score     smallint,
    away_score     smallint,
    home_ht_score  smallint,
    away_ht_score  smallint,
    status         text NOT NULL CHECK (status IN ('scheduled','finished','postponed','abandoned'))
);

CREATE TABLE epl.match_officials (
    match_id     text NOT NULL REFERENCES epl.matches,
    official_id  integer NOT NULL REFERENCES epl.officials,
    role         text NOT NULL CHECK (role IN ('Referee','Assistant Referee 1','Assistant Referee 2',
                                               'Fourth Official','VAR','Assistant VAR')),
    role_raw     text NOT NULL,
    PRIMARY KEY (match_id, role),                  -- one person per role per match
    UNIQUE (match_id, official_id)                 -- one role per person per match
);

CREATE TABLE epl.appearances (
    match_id         text NOT NULL REFERENCES epl.matches,
    player_id        text NOT NULL REFERENCES epl.players,
    team_id          text NOT NULL REFERENCES epl.teams,
    position         text,
    shirt_number     smallint,
    started          boolean NOT NULL,
    minutes_played   smallint NOT NULL CHECK (minutes_played >= 0),
    fouls_committed  smallint CHECK (fouls_committed >= 0),   -- null if ESPN player unmatched
    fouls_suffered   smallint CHECK (fouls_suffered >= 0),
    yellow_cards     smallint NOT NULL CHECK (yellow_cards BETWEEN 0 AND 2),
    red_cards        smallint NOT NULL CHECK (red_cards BETWEEN 0 AND 1),
    PRIMARY KEY (match_id, player_id)
);

CREATE TABLE epl.incidents (
    incident_id          integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    match_id             text NOT NULL REFERENCES epl.matches,
    period               text NOT NULL CHECK (period IN ('first_half','second_half')),
    minute               smallint NOT NULL CHECK (minute >= 0),
    added_minute         smallint,
    type                 text NOT NULL CHECK (type IN ('foul','handball','card','penalty','var_decision',
                                                       'offside','dive','dangerous_play')),
    offender_player_id   text REFERENCES epl.players,
    offender_team_id     text REFERENCES epl.teams,
    fouled_player_id     text REFERENCES epl.players,
    fouled_team_id       text REFERENCES epl.teams,
    pitch_zone           text,
    card_type            text CHECK (card_type IN ('yellow','second_yellow','red')),
    card_reason          text,
    cause                text CHECK (cause IN ('foul','handball')),
    penalty_outcome      text CHECK (penalty_outcome IN ('scored','saved','missed')),
    var_outcome          text,                     -- free text until more variants are sampled
    related_incident_id  integer REFERENCES epl.incidents,
    raw_text             text NOT NULL
);

CREATE TABLE epl.source_ids (
    id           integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    entity_type  text NOT NULL CHECK (entity_type IN ('match','team','player','official')),
    our_id       text NOT NULL,
    source       text NOT NULL CHECK (source IN ('pl_site','espn','football_data')),
    source_id    text,                             -- null when the source has no IDs
    source_name  text,                             -- alias only, never decides identity
    CHECK (source_id IS NOT NULL OR source_name IS NOT NULL)
);
-- each source record links to exactly one of ours
CREATE UNIQUE INDEX source_ids_by_id   ON epl.source_ids (entity_type, source, source_id)   WHERE source_id IS NOT NULL;
CREATE UNIQUE INDEX source_ids_by_name ON epl.source_ids (entity_type, source, source_name) WHERE source_id IS NULL;

CREATE TABLE epl.merges (
    entity_type   text NOT NULL CHECK (entity_type IN ('team','player','official')),
    duplicate_id  text NOT NULL,
    canonical_id  text NOT NULL,
    approved_at   timestamptz NOT NULL,
    note          text,
    PRIMARY KEY (entity_type, duplicate_id)
);

CREATE TABLE epl.needs_review (
    review_id    integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    entity_type  text NOT NULL CHECK (entity_type IN ('match','team','player','official','incident_counts')),
    source       text NOT NULL CHECK (source IN ('pl_site','espn','football_data')),
    source_id    text,
    source_name  text,
    match_id     text REFERENCES epl.matches,
    reason       text NOT NULL,
    created_at   timestamptz NOT NULL DEFAULT now(),
    resolved     boolean NOT NULL DEFAULT false,
    resolution   text
);

-- Indexes for the lookups the site will do most (by player, official, season)
CREATE INDEX ON epl.matches (season);
CREATE INDEX ON epl.match_officials (official_id);
CREATE INDEX ON epl.appearances (player_id);
CREATE INDEX ON epl.incidents (match_id);
CREATE INDEX ON epl.incidents (offender_player_id);
CREATE INDEX ON epl.incidents (fouled_player_id);

COMMIT;
