

-- Create the database
CREATE DATABASE IF NOT EXISTS startup_analytics;
USE startup_analytics;


-- TABLE 1: companies
-- Core info about each startup

CREATE TABLE IF NOT EXISTS companies (
    id                  INT AUTO_INCREMENT PRIMARY KEY,
    permalink           VARCHAR(255),
    name                VARCHAR(255) NOT NULL,
    homepage_url        VARCHAR(500),
    category_list       VARCHAR(500),       -- e.g. "Software,SaaS,FinTech"
    market              VARCHAR(255),        -- main market/industry
    funding_total_usd   BIGINT,             -- total funding raised (USD)
    status              VARCHAR(50),         -- 'operating', 'acquired', 'closed', 'ipo'
    country_code        CHAR(3),             -- e.g. 'USA', 'IND', 'GBR'
    state_code          VARCHAR(10),
    region              VARCHAR(255),
    city                VARCHAR(255),
    founded_at          DATE,
    first_funding_at    DATE,
    last_funding_at     DATE,
    created_at          DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- TABLE 2: funding_rounds
-- Each funding event for a company

CREATE TABLE IF NOT EXISTS funding_rounds (
    id                  INT AUTO_INCREMENT PRIMARY KEY,
    company_id          INT,
    company_name        VARCHAR(255),
    funding_round_type  VARCHAR(100),       -- 'seed', 'series-a', 'venture', 'angel', 'ipo'
    raised_amount_usd   BIGINT,
    funded_at           DATE,
    FOREIGN KEY (company_id) REFERENCES companies(id) ON DELETE SET NULL
);


-- TABLE 3: investors
-- People/firms that invested

CREATE TABLE IF NOT EXISTS investors (
    id                  INT AUTO_INCREMENT PRIMARY KEY,
    name                VARCHAR(255) NOT NULL,
    investor_type       VARCHAR(100)        -- 'individual', 'vc_firm', 'angel'
);


-- TABLE 4: investments (links companies ↔ investors)

CREATE TABLE IF NOT EXISTS investments (
    id                  INT AUTO_INCREMENT PRIMARY KEY,
    funding_round_id    INT,
    investor_id         INT,
    company_name        VARCHAR(255),
    investor_name       VARCHAR(255),
    FOREIGN KEY (funding_round_id) REFERENCES funding_rounds(id) ON DELETE CASCADE,
    FOREIGN KEY (investor_id) REFERENCES investors(id) ON DELETE SET NULL
);


-- TABLE 5: analysis_summary (we will populate this later)
-- Pre-computed KPIs for Power BI performance

CREATE TABLE IF NOT EXISTS analysis_summary (
    id                  INT AUTO_INCREMENT PRIMARY KEY,
    market              VARCHAR(255),
    country_code        CHAR(3),
    status              VARCHAR(50),
    total_companies     INT,
    avg_funding_usd     BIGINT,
    total_funding_usd   BIGINT,
    success_rate        DECIMAL(5,2),       -- % that are 'acquired' or 'ipo'
    avg_rounds          DECIMAL(5,2)
);

SELECT 'Database and tables created successfully!' AS message;
