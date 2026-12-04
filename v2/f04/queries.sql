SELECT * FROM economic_policies ORDER BY penalty_pen;
SELECT policy, SUM(unplanned_mwh) AS shortage, SUM(excess_mwh) AS excess FROM economic_monthly GROUP BY policy;
SELECT reference_gwh, excess_price, policy, penalty_pen FROM economic_sensitivity AS s WHERE penalty_pen=(SELECT MIN(t.penalty_pen) FROM economic_sensitivity AS t WHERE t.reference_gwh=s.reference_gwh AND t.excess_price=s.excess_price) ORDER BY reference_gwh, excess_price;
