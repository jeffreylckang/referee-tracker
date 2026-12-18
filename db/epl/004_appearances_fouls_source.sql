-- Where a player's foul counts came from. 'incidents' = counted from ESPN commentary (normal).
-- 'espn_stat' = ESPN's own player stat, only for matches with no play-by-play commentary; the website notes it (Dec 2026).
ALTER TABLE epl.appearances
    ADD COLUMN fouls_source text CHECK (fouls_source IN ('incidents','espn_stat'));
UPDATE epl.appearances SET fouls_source = 'incidents' WHERE fouls_committed IS NOT NULL;
