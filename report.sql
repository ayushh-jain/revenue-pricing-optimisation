-- Each scenario changes the offered price for just one brand.
CREATE VIEW Scenarios AS
SELECT CASE WHEN changed_brand='weight' THEN 'Weight Watchers'
            ELSE UPPER(SUBSTR(changed_brand,1,1)) || SUBSTR(changed_brand,2) END AS Brand,
       price_change_pct AS Shift, new_share AS NewShare,
       (new_share-base_share)*100 AS Gain,
       brand_sales_index/100.0-1 AS BrandChange,
       category_sales_index/100.0-1 AS CategoryChange,
       100.0/NULLIF(category_sales_index,0)-1 AS VolumeChange,
       fraction_outside_brand_range AS Extrapolation,
       dannon AS DannonShare, hiland AS HilandShare,
       weight AS WeightShare, yoplait AS YoplaitShare
FROM scenarios_raw ORDER BY changed_brand,price_change_pct;

CREATE VIEW Panel AS
SELECT CASE WHEN brand='weight' THEN 'Weight Watchers'
            ELSE UPPER(SUBSTR(brand,1,1)) || SUBSTR(brand,2) END AS Product,
       purchases AS Chosen, observed AS ActualShare, held_out AS TestShare,
       s.elasticity AS Sensitivity
FROM shares JOIN scenarios_raw s ON brand=s.changed_brand AND s.price_change_pct=0
ORDER BY purchases DESC;

-- Pair each model score with the baseline for exactly the same held-out households.
CREATE VIEW Validation AS
SELECT a.fold AS Sample, a.purchases AS Cases, a.log_loss AS ModelLoss,
       b.log_loss AS ReferenceLoss, a.accuracy AS HitRate, b.accuracy AS ReferenceHits
FROM scores a JOIN scores b ON a.fold=b.fold AND a.purchases=b.purchases
WHERE a.model='MNL' AND b.model='Training shares' ORDER BY a.fold;
