--Most comommon genres in the dataset
SELECT g.genre_name, COUNT(*) AS total_titles
FROM title_genres tg
JOIN genres g ON tg.genre_id = g.genre_id
GROUP BY 1
ORDER BY 2 DESC
LIMIT 15;

--Top 15 actors/actresses with most appearances
SELECT a.actor_name, COUNT(*) AS appearances
FROM title_actors ta
JOIN actors a ON ta.actor_id = a.actor_id
GROUP BY 1
ORDER BY 2 DESC
LIMIT 15;

--Number of releases per year
SELECT release_year, COUNT(*) AS total_releases
FROM titles
GROUP BY release_year
ORDER BY release_year;

--Countries with the most titles
SELECT c.country_name, COUNT(*) AS total_titles
FROM title_countries tc
JOIN countries c ON tc.country_id = c.country_id
GROUP BY c.country_name
ORDER BY total_titles DESC
LIMIT 15;

--Movie vs TV Show counts
SELECT type, COUNT(*) AS count
FROM titles
GROUP BY type;

