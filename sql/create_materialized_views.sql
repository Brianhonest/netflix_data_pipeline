-- 1. Top actors
CREATE MATERIALIZED VIEW mv_top_actors AS
SELECT a.actor_name,
       COUNT(*) AS appearances
FROM title_actors ta
JOIN actors a ON ta.actor_id = a.actor_id
GROUP BY a.actor_name
ORDER BY appearances DESC;

-- 2. Titles by country
CREATE MATERIALIZED VIEW mv_titles_by_country AS
SELECT c.country_name,
       COUNT(*) AS total_titles
FROM title_countries tc
JOIN countries c ON tc.country_id = c.country_id
GROUP BY c.country_name
ORDER BY total_titles DESC;

-- 3. Titles by year
CREATE MATERIALIZED VIEW mv_titles_by_year AS
SELECT COALESCE(release_year, 0) AS release_year,
       COUNT(*) AS total_releases
FROM titles
GROUP BY COALESCE(release_year, 0)
ORDER BY release_year;

-- 4. Denormalized fact table for BI (title summary)
CREATE MATERIALIZED VIEW fact_titles_summary AS
SELECT
    t.show_id,
    t.show_name,
    t.type,
    t.release_year,
    t.rating,
    t.date_added,
    array_agg(DISTINCT g.genre_name)   FILTER (WHERE g.genre_name IS NOT NULL) AS genres,
    array_agg(DISTINCT a.actor_name)   FILTER (WHERE a.actor_name IS NOT NULL) AS cast,
    array_agg(DISTINCT d.director_name) FILTER (WHERE d.director_name IS NOT NULL) AS directors,
    array_agg(DISTINCT c.country_name) FILTER (WHERE c.country_name IS NOT NULL) AS countries
FROM titles t
LEFT JOIN title_genres tg ON t.show_id = tg.show_id
LEFT JOIN genres g ON tg.genre_id = g.genre_id
LEFT JOIN title_actors ta ON t.show_id = ta.show_id
LEFT JOIN actors a ON ta.actor_id = a.actor_id
LEFT JOIN title_directors td ON t.show_id = td.show_id
LEFT JOIN directors d ON td.director_id = d.director_id
LEFT JOIN title_countries tc ON t.show_id = tc.show_id
LEFT JOIN countries c ON tc.country_id = c.country_id
GROUP BY t.show_id, t.show_name, t.type, t.release_year, t.rating, t.date_added;


-- Indexes for junction tables (fast joins)
CREATE INDEX IF NOT EXISTS idx_title_actors_actor ON title_actors(actor_id);
CREATE INDEX IF NOT EXISTS idx_title_actors_show ON title_actors(show_id);

CREATE INDEX IF NOT EXISTS idx_title_genres_genre ON title_genres(genre_id);
CREATE INDEX IF NOT EXISTS idx_title_genres_show ON title_genres(show_id);

CREATE INDEX IF NOT EXISTS idx_title_directors_director ON title_directors(director_id);
CREATE INDEX IF NOT EXISTS idx_title_directors_show ON title_directors(show_id);

CREATE INDEX IF NOT EXISTS idx_title_countries_country ON title_countries(country_id);
CREATE INDEX IF NOT EXISTS idx_title_countries_show ON title_countries(show_id);

-- Useful indexes on titles
CREATE INDEX IF NOT EXISTS idx_titles_release_year ON titles(release_year);
CREATE INDEX IF NOT EXISTS idx_titles_type ON titles(type);

-- For materialized view CONCURRENTLY refresh you must create a unique index on the mat view:
CREATE UNIQUE INDEX IF NOT EXISTS uniq_fact_titles_summary_show_id ON fact_titles_summary(show_id);

-- For mv_titles_by_year concurrency if needed (unique index on release_year)
CREATE UNIQUE INDEX IF NOT EXISTS uniq_mv_titles_by_year_release_year ON mv_titles_by_year(release_year);
