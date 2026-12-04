SELECT substr(date,1,4) AS year, count(critical) AS evaluated, sum(critical) AS alerts FROM risk_monthly GROUP BY year HAVING count(critical)>0;
SELECT * FROM risk_episodes ORDER BY gap_gwh DESC;
SELECT date, generation_gwh, reference_gwh, deviation_pct, gap_gwh FROM risk_monthly WHERE critical=1 ORDER BY deviation_pct;
SELECT * FROM risk_sensitivity ORDER BY threshold_pct;
