

--   Exploratory Analysis Queries


USE startup_analytics;


--  Section A : Basic Data Overview


-- Q1: How many companies do we have?
SELECT COUNT(*) AS total_companies FROM companies;

-- Q2: What statuses exist and how many companies per status?
SELECT
    status,
    COUNT(*) AS company_count,
    ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM companies), 2) AS percentage
FROM companies
GROUP BY status
ORDER BY company_count DESC;

-- Q3: How many companies per country (top 15)?
SELECT
    country_code,
    COUNT(*) AS total_startups
FROM companies
WHERE country_code IS NOT NULL
GROUP BY country_code
ORDER BY total_startups DESC
LIMIT 15;


-- SECTION B: Funding Analysis


-- Q4: Average and total funding by industry/market
SELECT
    market,
    COUNT(*)                                        AS companies,
    FORMAT(AVG(funding_total_usd), 0)               AS avg_funding_usd,
    FORMAT(SUM(funding_total_usd), 0)               AS total_funding_usd,
    FORMAT(MAX(funding_total_usd), 0)               AS max_funding_usd
FROM companies
WHERE market IS NOT NULL
  AND funding_total_usd IS NOT NULL
  AND funding_total_usd > 0
GROUP BY market
HAVING companies >= 10
ORDER BY AVG(funding_total_usd) DESC
LIMIT 20;

-- Q5: Funding trends by year (how has investment changed over time?)
SELECT
    YEAR(first_funding_at)          AS funding_year,
    COUNT(*)                        AS startups_funded,
    FORMAT(SUM(funding_total_usd), 0) AS total_usd_raised,
    FORMAT(AVG(funding_total_usd), 0) AS avg_usd_raised
FROM companies
WHERE first_funding_at IS NOT NULL
  AND YEAR(first_funding_at) BETWEEN 1990 AND 2015
GROUP BY funding_year
ORDER BY funding_year;

-- Q6: Top 20 most funded startups
SELECT
    name,
    market,
    country_code,
    status,
    FORMAT(funding_total_usd, 0) AS total_funding_usd
FROM companies
WHERE funding_total_usd IS NOT NULL
ORDER BY funding_total_usd DESC
LIMIT 20;


-- SECTION C: Success Analysis (Key for investment intelligence)


-- Q7: Success rate by industry
-- 'Success' = status is 'acquired' or 'ipo'
SELECT
    market,
    COUNT(*)                                        AS total,
    SUM(CASE WHEN status IN ('acquired', 'ipo') THEN 1 ELSE 0 END) AS successful,
    SUM(CASE WHEN status = 'closed' THEN 1 ELSE 0 END)             AS failed,
    ROUND(
        SUM(CASE WHEN status IN ('acquired', 'ipo') THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 1
    )                                               AS success_rate_pct
FROM companies
WHERE market IS NOT NULL
  AND status IN ('operating', 'acquired', 'ipo', 'closed')
GROUP BY market
HAVING total >= 20
ORDER BY success_rate_pct DESC
LIMIT 20;

-- Q8: Does more funding = higher success rate?
SELECT
    CASE
        WHEN funding_total_usd < 500000          THEN '< $500K'
        WHEN funding_total_usd < 1000000         THEN '$500K - $1M'
        WHEN funding_total_usd < 5000000         THEN '$1M - $5M'
        WHEN funding_total_usd < 10000000        THEN '$5M - $10M'
        WHEN funding_total_usd < 50000000        THEN '$10M - $50M'
        WHEN funding_total_usd < 100000000       THEN '$50M - $100M'
        ELSE '> $100M'
    END                                             AS funding_bracket,
    COUNT(*)                                        AS total_companies,
    ROUND(
        SUM(CASE WHEN status IN ('acquired', 'ipo') THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 1
    )                                               AS success_rate_pct,
    ROUND(
        SUM(CASE WHEN status = 'closed' THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 1
    )                                               AS failure_rate_pct
FROM companies
WHERE funding_total_usd IS NOT NULL
  AND status IN ('operating', 'acquired', 'ipo', 'closed')
GROUP BY funding_bracket
ORDER BY MIN(funding_total_usd);

-- Q9: Success rate by country (top countries)
SELECT
    country_code,
    COUNT(*)                                        AS total,
    ROUND(
        SUM(CASE WHEN status IN ('acquired', 'ipo') THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 1
    )                                               AS success_rate_pct
FROM companies
WHERE country_code IS NOT NULL
  AND status IN ('operating', 'acquired', 'ipo', 'closed')
GROUP BY country_code
HAVING total >= 30
ORDER BY success_rate_pct DESC
LIMIT 15;

-- Q10: How long does it take from founding to first funding?
SELECT
    market,
    ROUND(AVG(DATEDIFF(first_funding_at, founded_at) / 365.0), 1) AS avg_years_to_first_funding,
    COUNT(*) AS companies
FROM companies
WHERE founded_at IS NOT NULL
  AND first_funding_at IS NOT NULL
  AND first_funding_at > founded_at
  AND market IS NOT NULL
GROUP BY market
HAVING companies >= 15
ORDER BY avg_years_to_first_funding
LIMIT 15;


-- SECTION D: Build the Summary Table (for Power BI)

-- Populate analysis_summary for fast Power BI queries
TRUNCATE TABLE analysis_summary;

INSERT INTO analysis_summary (
    market, country_code, status,
    total_companies, avg_funding_usd, total_funding_usd,
    success_rate, avg_rounds
)
SELECT
    COALESCE(market, 'Unknown')         AS market,
    COALESCE(country_code, 'Unknown')   AS country_code,
    COALESCE(status, 'Unknown')         AS status,
    COUNT(*)                            AS total_companies,
    AVG(funding_total_usd)              AS avg_funding_usd,
    SUM(funding_total_usd)              AS total_funding_usd,
    ROUND(
        SUM(CASE WHEN status IN ('acquired', 'ipo') THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2
    )                                   AS success_rate,
    1                                   AS avg_rounds      -- update once funding_rounds table is filled
FROM companies
GROUP BY market, country_code, status;

SELECT 'Analysis summary table populated!' AS message;
SELECT COUNT(*) AS summary_rows FROM analysis_summary;
