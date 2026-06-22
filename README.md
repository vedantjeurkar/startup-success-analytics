#   Startup Success Analytics Platform
### End-to-end Data Analytics Project | Python • MySQL • Power BI

# Overview
Analyzed 200,000+ real startup records from Crunchbase data 
to identify what makes startups succeed and provide 
data-driven investment recommendations.

# Key Findings
- Semiconductor startups have the highest success rate at 29.7%
- Startups raising $100M+ are 8x more likely to succeed
- USA leads with 51,637 startups at 11.4% success rate
- Startup launches peaked in 2008 before the financial crisis

# Tech Stack
| Tool | Purpose |
|------|---------
| Python + Pandas | Data cleaning and analysis |
| MySQL | Database storage and SQL queries |
| Power BI | Interactive dashboard |
| Matplotlib | Data visualizations |

# Project Structure
- sql/ — Database schema and analysis queries
- python/ — Data import and analysis scripts
- outputs/ — Charts and visualizations

## Dashboard Preview
<img width="1911" height="1022" alt="Dashboard" src="https://github.com/user-attachments/assets/c2a9b486-f342-407e-b5bc-270aad1446b9" />

## How to Run
1. Clone this repository
2. Set up MySQL and run sql/01_create_database.sql
3. Download dataset from Kaggle Crunchbase
4. Update MySQL password in python/import_to_mysql.py
5. Run python/import_to_mysql.py to import data
6. Run python/analysis.py to generate charts

##  What I Learned
- Designing relational databases in MySQL
- Writing complex SQL queries with GROUP BY, CASE WHEN, aggregations
- Cleaning large datasets using Python and Pandas
- Building interactive dashboards in Power BI
- Translating raw data into business recommendations
