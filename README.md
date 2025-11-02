# Netflix Data Pipeline Project

A production-ready ETL pipeline for Netflix titles data with comprehensive analytics using Python, Polars, PostgreSQL, and Jupyter notebooks.

## 📋 Project Overview

This project implements a robust, scalable data pipeline that:
- **Extracts** Netflix titles data from CSV files (8,811 titles)
- **Transforms** and cleans data using high-performance Polars
- **Loads** data into a fully normalized PostgreSQL database
- **Analyzes** content through interactive Jupyter notebooks
- **Optimizes** queries with materialized views and strategic indexing
- **Visualizes** insights with matplotlib charts

## 🏗️ Architecture

```
Raw CSV Data (8,811 titles) 
        ↓
    Polars ETL (Clean, Parse, Normalize)
        ↓                    ↓
PostgreSQL Database    Parquet Files
(Normalized Schema)    (Fast Analysis)
        ↓
Materialized Views → Analytics & Visualizations
```

## 📁 Project Structure

```
netflix_data_pipeline/
├── 📊 data/
│   ├── raw/                    # Source Netflix CSV (8,811 titles)
│   │   └── netflix_titles.csv
│   ├── processed/              # Optimized Parquet files
│   │   └── netflix_titles.parquet
│   └── netflix_cleaned.csv     # Cleaned CSV export
├── 🔧 src/
│   └── etl_polars_to_postgress.py  # Main ETL pipeline
├── 🗄️ sql/
│   ├── netflix_creation.sql        # Database schema & constraints
│   ├── create_materialized_views.sql  # Analytics views & indexes
│   ├── anaylsis_queries.sql         # Sample analytical queries
│   └── refresh_mv.sql              # View refresh scripts
├── 📓 notebooks/
│   ├── exploratory_analysis.ipynb  # Data cleaning & exploration
│   └── anaysis.ipynb              # Database analytics & visualization
├── 📈 diagrams/
│   ├── netfli_er.drawio           # ER diagram source
│   └── netfli_er.png             # Database schema visualization
├── 🐍 netflix_venv/              # Python virtual environment
├── requirements.txt              # Python dependencies
├── .env                         # Database credentials (not tracked)
└── README.md                    # This documentation
```

## 🗄️ Database Schema

### Fully Normalized Design (3NF) with Performance Optimization

**📊 Main Fact Table:**
- `titles` - Core Netflix content (show_id, title, type, description, release_year, duration, rating, date_added)

**🏷️ Dimension Tables:**
- `directors` - Unique directors (director_id, director_name) 
- `actors` - Unique cast members (actor_id, actor_name)
- `genres` - Content categories (genre_id, genre_name)
- `countries` - Production countries (country_id, country_name)

**🔗 Junction Tables (Many-to-Many relationships):**
- `title_directors` - Links titles → directors
- `title_actors` - Links titles → cast members  
- `title_genres` - Links titles → genres
- `title_countries` - Links titles → countries

**⚡ Performance Features:**
- Strategic B-tree indexes on all junction tables
- Unique constraints preventing duplicate dimensions
- Materialized views for complex analytics
- Optimized for both OLTP and OLAP workloads

## 🚀 Getting Started

### Prerequisites
- Python 3.8+
- PostgreSQL 12+
- Git

### Installation

1. **Clone the repository:**
```bash
git clone <your-repo-url>
cd netflix_data_pipeline
```

2. **Create virtual environment:**
```bash
python -m venv netflix_venv
source netflix_venv/bin/activate  # On Mac/Linux
# or
netflix_venv\Scripts\activate     # On Windows
```

3. **Install dependencies:**
```bash
pip install -r requirements.txt
```

4. **Set up PostgreSQL database:**
```bash
# Create database (replace 'netflix_tables' with your preferred name)
createdb netflix_tables

# Run schema creation
psql -d netflix_tables -f sql/netflix_creation.sql

# Create materialized views and indexes
psql -d netflix_tables -f sql/create_materialized_views.sql
```

5. **Configure environment variables:**
```bash
# Update .env file with your database credentials
cat << EOF > .env
PGHOST=localhost
PGPORT=5432
PGUSER=postgres
PGPASSWORD=your_password
PGDATABASE=netflix_tables
EOF
```

6. **Verify data source:**
```bash
# Ensure Netflix CSV is in the correct location
ls -la data/raw/netflix_titles.csv
# Should show: 8,811 Netflix titles with columns: show_id, type, title, director, cast, country, date_added, release_year, rating, duration, listed_in, description
```

## 📊 Usage

### 1. 🚀 Run Complete ETL Pipeline
```bash
cd src
python etl_polars_to_postgress.py
```

**Pipeline Process:**
- ✅ Reads 8,811 Netflix titles from CSV
- ✅ Cleans data (handles nulls, parses dates, normalizes text)
- ✅ Exports cleaned data to Parquet format
- ✅ Creates normalized database tables
- ✅ Bulk inserts with conflict resolution
- ✅ Establishes foreign key relationships

### 2. 📈 Interactive Data Analysis
```bash
# Start Jupyter for data exploration
jupyter notebook notebooks/exploratory_analysis.ipynb

# Database-connected analytics
jupyter notebook notebooks/anaysis.ipynb
```

### 3. 📊 Pre-built Analytics Queries
```bash
# Run sample analytical queries
psql -d netflix_tables -f sql/anaylsis_queries.sql

# Expected outputs:
# - Top 15 genres by title count
# - Top 15 actors by appearances  
# - Release distribution by year
# - Geographic content distribution
# - Movie vs TV Show breakdown
```

### 4. ⚡ Refresh Performance Views
```bash
# Update materialized views after data changes
psql -d netflix_tables -f sql/refresh_mv.sql
```

## 🔧 Key Features

- **⚡ High Performance**: Polars processes 8,811 titles in seconds
- **🔒 Data Integrity**: ACID transactions with foreign key constraints
- **📈 Analytics Ready**: 4 materialized views with strategic indexing
- **🔄 Idempotent**: Safe to re-run ETL pipeline multiple times
- **📊 Comprehensive**: Handles complex many-to-many relationships
- **🎯 Production Grade**: Error handling, conflict resolution, progress tracking

## 📈 Analytics Capabilities & Insights

### Available Materialized Views:
1. **`mv_top_actors`** - Actor appearance rankings
2. **`mv_titles_by_country`** - Geographic content distribution  
3. **`mv_titles_by_year`** - Historical release trends
4. **`fact_titles_summary`** - Denormalized fact table for BI tools

### Key Insights Discovered:
- **Content Split**: Movies vs TV Shows distribution
- **Top Genres**: International content dominates
- **Peak Years**: Content production trends over time
- **Global Reach**: 100+ countries represented
- **Star Power**: Most prolific actors and directors

## 🛠️ Technology Stack

- **ETL**: Python, Polars (high-performance DataFrame library)
- **Database**: PostgreSQL with normalized schema
- **Analysis**: Jupyter, Pandas, Matplotlib
- **Environment**: Python virtual environments
- **Configuration**: python-dotenv for environment management

## 📝 Data Pipeline Steps

1. **Extract**: 
   - Read Netflix CSV data using Polars
   - Handle various file formats and encodings

2. **Transform**: 
   - Clean and standardize data
   - Parse dates and handle null values
   - Split comma-separated values (directors, cast, genres, countries)
   - Remove duplicates and normalize text

3. **Load**: 
   - Bulk insert into PostgreSQL using optimized queries
   - Maintain referential integrity with foreign keys
   - Create analytical views and indexes

4. **Analyze**:
   - Interactive exploration with Jupyter notebooks
   - Pre-built queries for common analytics
   - Materialized views for performance

## 🔄 Maintenance & Operations

### Regular Maintenance Tasks:
```bash
# 1. Refresh materialized views (weekly recommended)
psql -d netflix_tables -f sql/refresh_mv.sql

# 2. Check data freshness
psql -d netflix_tables -c "SELECT MAX(date_added) FROM titles;"

# 3. Monitor database size
psql -d netflix_tables -c "\dt+"
```

### Data Pipeline Updates:
```bash
# Update with new Netflix data
# 1. Replace data/raw/netflix_titles.csv with new file
# 2. Re-run ETL pipeline (idempotent design)
cd src && python etl_polars_to_postgress.py
```

### Performance Monitoring:
- **Query Performance**: Use `EXPLAIN ANALYZE` on slow queries
- **Index Usage**: Monitor index hit ratios
- **View Freshness**: Check materialized view timestamps

## 📊 Sample Queries & Results

```sql
-- Top 5 Most Common Genres
SELECT g.genre_name, COUNT(*) AS total_titles
FROM title_genres tg
JOIN genres g ON tg.genre_id = g.genre_id
GROUP BY g.genre_name
ORDER BY total_titles DESC
LIMIT 5;

-- Results: International Movies, Dramas, Comedies, International TV Shows, Documentaries
```

```sql
-- Content Growth by Year (Recent Trends)
SELECT release_year, COUNT(*) AS total_releases
FROM titles
WHERE release_year >= 2015
GROUP BY release_year
ORDER BY release_year DESC;

-- Shows Netflix's content acceleration in recent years
```

```sql
-- Top Countries by Content Volume  
SELECT c.country_name, COUNT(*) AS total_titles
FROM title_countries tc
JOIN countries c ON tc.country_id = c.country_id
GROUP BY c.country_name
ORDER BY total_titles DESC
LIMIT 5;

-- Results: United States, India, United Kingdom, Canada, France
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Make your changes
4. Add tests if applicable
5. Commit your changes (`git commit -m 'Add amazing feature'`)
6. Push to the branch (`git push origin feature/amazing-feature`)
7. Open a Pull Request

## 📄 License & Contact

**License:** MIT License - see LICENSE file for details

**Support & Questions:**
- 🐛 **Issues**: Open a GitHub issue for bugs or feature requests
- 📖 **Documentation**: Review Jupyter notebooks for implementation examples  
- 💡 **Discussions**: Use GitHub Discussions for questions and ideas

**Built with ❤️ for the data engineering community**

---

## 📊 Project Stats
- **Data Volume**: 8,811 Netflix titles processed
- **Database Tables**: 9 tables (1 fact, 4 dimensions, 4 junctions)  
- **Performance**: Sub-second query response times
- **Code Quality**: Type hints, error handling, progress tracking
- **Documentation**: Comprehensive README, inline comments, ER diagram
