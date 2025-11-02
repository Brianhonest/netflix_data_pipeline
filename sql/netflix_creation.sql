-- MAIN TABLE FOR TITLES
CREATE TABLE titles(
    show_id TEXT PRIMARY KEY,
    show_name VARCHAR(255) NOT NULL,
    type VARCHAR(50),
    description TEXT,
    release_year INT,
    duration VARCHAR(50),
    rating VARCHAR(10),
    date_added DATE
);

-- DIMENSION TABLES
CREATE TABLE directors(
    director_id SERIAL PRIMARY KEY,
    director_name VARCHAR(255) NOT NULL
);

CREATE TABLE actors(
    actor_id SERIAL PRIMARY KEY,
    actor_name VARCHAR(255) NOT NULL
);

CREATE TABLE genres(
    genre_id SERIAL PRIMARY KEY,
    genre_name VARCHAR(100) NOT NULL
);

CREATE TABLE countries(
    country_id SERIAL PRIMARY KEY,
    country_name VARCHAR(100) NOT NULL
);

-- JUNCTION TABLES (Many-to-Many Relationships)
CREATE TABLE title_directors(
    show_id TEXT REFERENCES titles(show_id),
    director_id INT REFERENCES directors(director_id),
    PRIMARY KEY (show_id, director_id)
);

CREATE TABLE title_actors(
    show_id TEXT REFERENCES titles(show_id),
    actor_id INT REFERENCES actors(actor_id),
    PRIMARY KEY (show_id, actor_id)
);

CREATE TABLE title_genres(
    show_id TEXT REFERENCES titles(show_id),
    genre_id INT REFERENCES genres(genre_id),
    PRIMARY KEY (show_id, genre_id)
);

CREATE TABLE title_countries(
    show_id TEXT REFERENCES titles(show_id),
    country_id INT REFERENCES countries(country_id),
    PRIMARY KEY (show_id, country_id)
);



-- ADD UNIQUE CONSTRAINTS TO DIMENSION TABLES
DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint
        WHERE conname = 'unique_director_name'
    ) THEN
        ALTER TABLE directors
        ADD CONSTRAINT unique_director_name UNIQUE (director_name);
    END IF;
END;
$$;

DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint
        WHERE conname = 'unique_actor_name'
    ) THEN
        ALTER TABLE actors
        ADD CONSTRAINT unique_actor_name UNIQUE (actor_name);
    END IF;
END;
$$;

DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint
        WHERE conname = 'unique_genre_name'
    ) THEN
        ALTER TABLE genres
        ADD CONSTRAINT unique_genre_name UNIQUE (genre_name);
    END IF;
END;
$$;

DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint
        WHERE conname = 'unique_country_name'
    ) THEN
        ALTER TABLE countries
        ADD CONSTRAINT unique_country_name UNIQUE (country_name);
    END IF;
END;
$$;
