#!/usr/bin/env python3
"""
ETL script using Polars to load netflix_titles.csv into normalized Postgres schema.

Pre-req:
- Run the SQL schema you created earlier (titles, directors, actors, genres, countries, junctions)
- Run the UNIQUE constraints SQL (see instructions)
- Set DB connection env vars or create a .env file:
    PGHOST, PGPORT, PGUSER, PGPASSWORD, PGDATABASE
"""

import os
import polars as pl
import psycopg2
from psycopg2.extras import execute_values
from dotenv import load_dotenv
from tqdm import tqdm
from io import StringIO

load_dotenv()  # load .env if present

# DB connection params via env
PGHOST = os.getenv("PGHOST", "localhost")
PGPORT = os.getenv("PGPORT", "5432")
PGUSER = os.getenv("PGUSER", "postgres")
PGPASSWORD = os.getenv("PGPASSWORD", "")
PGDATABASE = os.getenv("PGDATABASE", "postgres")

CSV_PATH = "../data/raw/netflix_titles.csv"
PARQUET_OUT = "../data/processed/netflix_titles.parquet"


def connect():
    conn = psycopg2.connect(
        host=PGHOST,
        port=PGPORT,
        user=PGUSER,
        password=PGPASSWORD,
        dbname=PGDATABASE,
    )
    conn.autocommit = False
    return conn


def clean_polars_df(df: pl.DataFrame) -> pl.DataFrame:
    # Trim whitespace for string columns
    for col in df.select(pl.col(pl.Utf8)).columns:
        df = df.with_columns(pl.col(col).str.strip_chars().alias(col))

    # Parse date_added to date
    if "date_added" in df.columns:
        df = df.with_columns(
            pl.col("date_added")
            .str.strptime(pl.Date, format="%B %d, %Y", strict=False)
            .alias("date_added")
        )

    # Fill nulls in list columns with empty string for safe splitting later
    for c in ["director", "cast", "country", "listed_in"]:
        if c in df.columns:
            df = df.with_columns(pl.col(c).fill_null("").alias(c))

    # Drop duplicates on show_id if present
    if "show_id" in df.columns:
        df = df.unique(subset=["show_id"])

    return df


def explode_and_get_unique(df: pl.DataFrame, col: str, sep: str = ",") -> list:
    """Return list of unique trimmed values from a column that contains comma-separated lists."""
    if col not in df.columns:
        return []

    # split, explode, strip, filter empty
    s = (
        df.lazy()
        .select(pl.col(col))
        .with_columns(pl.col(col).str.split(sep).alias(col))
        .explode(col)
        .with_columns(pl.col(col).str.strip_chars().alias(col))
        .filter(pl.col(col) != "")
    )
    # Collect unique
    uniq = s.select(pl.col(col)).unique().collect()
    return [x[0] for x in uniq.to_numpy().tolist()]


def bulk_insert_titles(conn, titles_tuples):
    cur = conn.cursor()
    sql = """
    INSERT INTO titles (show_id, show_name, type, description, release_year, duration, rating, date_added)
    VALUES %s
    ON CONFLICT (show_id) DO UPDATE SET
      show_name = EXCLUDED.show_name,
      type = EXCLUDED.type,
      description = EXCLUDED.description,
      release_year = EXCLUDED.release_year,
      duration = EXCLUDED.duration,
      rating = EXCLUDED.rating,
      date_added = EXCLUDED.date_added
    ;
    """
    execute_values(cur, sql, titles_tuples, page_size=1000)
    cur.close()


def bulk_insert_dimension(conn, table_name, col_name, values):
    """Insert unique names into a dimension table using ON CONFLICT DO NOTHING.
       Assumes the table has a SERIAL id primary key and a UNIQUE constraint on the name column.
    """
    if not values:
        return
    cur = conn.cursor()
    records = [(v,) for v in values]
    sql = f"INSERT INTO {table_name} ({col_name}) VALUES %s ON CONFLICT ({col_name}) DO NOTHING;"
    execute_values(cur, sql, records, page_size=1000)
    cur.close()


def get_id_map(conn, table_name, id_col, name_col):
    cur = conn.cursor()
    cur.execute(f"SELECT {id_col}, {name_col} FROM {table_name};")
    rows = cur.fetchall()
    cur.close()
    return {name: id for (id, name) in rows}


def bulk_insert_junction(conn, table_name, col1, col2, tuples):
    """Insert (col1_value, col2_value) pairs into junction table. Use ON CONFLICT DO NOTHING."""
    if not tuples:
        return
    cur = conn.cursor()
    sql = f"INSERT INTO {table_name} ({col1}, {col2}) VALUES %s ON CONFLICT DO NOTHING;"
    execute_values(cur, sql, tuples, page_size=1000)
    cur.close()


def main():
    print("Reading CSV with Polars...")
    df = pl.read_csv(CSV_PATH, try_parse_dates=False)
    df = clean_polars_df(df)

    # Save Parquet for later analysis
    print("Writing Parquet file...")
    df.write_parquet(PARQUET_OUT)

    # Prepare titles tuples (we use DataFrame columns renames)
    titles_cols = [
        "show_id",
        "title",
        "type",
        "description",
        "release_year",
        "duration",
        "rating",
        "date_added",
    ]

    titles_df = df.select(titles_cols).with_columns(pl.col("title").alias("show_name"))
    # Polars keep date column as date; convert to python objects when building tuples
    titles_records = []
    for row in titles_df.iter_rows(named=True):
        titles_records.append(
            (
                row["show_id"],
                row["show_name"],
                row.get("type"),
                row.get("description"),
                int(row["release_year"]) if row.get("release_year") not in (None, "") else None,
                row.get("duration"),
                row.get("rating"),
                row.get("date_added").isoformat() if row.get("date_added") is not None else None,
            )
        )

    print(f"Prepared {len(titles_records)} title rows for DB insert.")

    conn = connect()
    try:
        # Insert titles
        print("Inserting titles...")
        bulk_insert_titles(conn, titles_records)
        conn.commit()

        # Extract unique dims
        print("Extracting unique directors, actors, genres, countries...")
        directors = explode_and_get_unique(df, "director", sep=",")
        actors = explode_and_get_unique(df, "cast", sep=",")
        genres = explode_and_get_unique(df, "listed_in", sep=",")
        countries = explode_and_get_unique(df, "country", sep=",")

        print(f"Found {len(directors)} directors, {len(actors)} actors, {len(genres)} genres, {len(countries)} countries.")

        # Insert dimension values
        print("Inserting dimension values...")
        bulk_insert_dimension(conn, "directors", "director_name", directors)
        bulk_insert_dimension(conn, "actors", "actor_name", actors)
        bulk_insert_dimension(conn, "genres", "genre_name", genres)
        bulk_insert_dimension(conn, "countries", "country_name", countries)
        conn.commit()

        # Build maps for name -> id
        print("Fetching id maps...")
        director_map = get_id_map(conn, "directors", "director_id", "director_name")
        actor_map = get_id_map(conn, "actors", "actor_id", "actor_name")
        genre_map = get_id_map(conn, "genres", "genre_id", "genre_name")
        country_map = get_id_map(conn, "countries", "country_id", "country_name")

        # Build and insert junction rows
        print("Building junction rows and inserting...")
        td_pairs = []
        ta_pairs = []
        tg_pairs = []
        tc_pairs = []

        # iterate original df rows to maintain show_id relationships
        for row in tqdm(df.iter_rows(named=True), desc="Processing rows"):
            sid = row.get("show_id")
            # directors
            dir_field = row.get("director") or ""
            for d in [x.strip() for x in dir_field.split(",") if x.strip()]:
                did = director_map.get(d)
                if did:
                    td_pairs.append((sid, did))

            # actors
            cast_field = row.get("cast") or ""
            for a in [x.strip() for x in cast_field.split(",") if x.strip()]:
                aid = actor_map.get(a)
                if aid:
                    ta_pairs.append((sid, aid))

            # genres
            gen_field = row.get("listed_in") or ""
            for g in [x.strip() for x in gen_field.split(",") if x.strip()]:
                gid = genre_map.get(g)
                if gid:
                    tg_pairs.append((sid, gid))

            # countries
            country_field = row.get("country") or ""
            for c in [x.strip() for x in country_field.split(",") if x.strip()]:
                cid = country_map.get(c)
                if cid:
                    tc_pairs.append((sid, cid))

        # bulk insert junctions (ON CONFLICT DO NOTHING)
        bulk_insert_junction(conn, "title_directors", "show_id", "director_id", td_pairs)
        bulk_insert_junction(conn, "title_actors", "show_id", "actor_id", ta_pairs)
        bulk_insert_junction(conn, "title_genres", "show_id", "genre_id", tg_pairs)
        bulk_insert_junction(conn, "title_countries", "show_id", "country_id", tc_pairs)
        conn.commit()

        print("ETL finished successfully!")

    except Exception as e:
        conn.rollback()
        raise
    finally:
        conn.close()


if __name__ == "__main__":
    main()
