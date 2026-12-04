-- Descriptive exploration; execute against eda.sqlite.
SELECT year, COUNT(*) AS months, ROUND(SUM(generation_gwh),2) AS total_gwh FROM monthly GROUP BY year HAVING COUNT(*)=12 ORDER BY year;
SELECT month, ROUND(AVG(generation_gwh),2) AS mean_gwh FROM monthly WHERE year BETWEEN 2016 AND 2023 GROUP BY month ORDER BY mean_gwh;
SELECT year, ROUND(SUM(generation_gwh),2) AS h1_gwh FROM monthly WHERE month<=6 GROUP BY year ORDER BY year;
SELECT date, rolling_cv_12_pct FROM monthly WHERE rolling_cv_12_pct IS NOT NULL ORDER BY rolling_cv_12_pct DESC LIMIT 5;
