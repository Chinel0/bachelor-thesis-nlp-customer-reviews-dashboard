-- Example queries on the PostgreSQL database customer_reviews (localhost:5433). Numbers match Chapter 4 of the thesis.

-- 1. Reviews per topic and the share of negative text (Complaints & Regret: 42,331 reviews, 32.0% negative)
SELECT topic_name,
       COUNT(*) AS reviews,
       ROUND(100.0 * COUNT(*) FILTER (WHERE sentiment_label = 'negative')
                   / COUNT(*) FILTER (WHERE sentiment_label <> 'unknown'), 1) AS negative_pct
FROM v_reviews
GROUP BY topic_name
ORDER BY reviews DESC;

-- 2. Mean rating by sub-category, all reviews and excluding the reviews flagged at 5% (change = excluded minus all)
SELECT hair_group,
       COUNT(*) AS reviews,
       SUM(is_suspicious_5pct) AS flagged,
       ROUND(AVG(rating), 4) AS mean_all,
       ROUND(AVG(rating) FILTER (WHERE is_suspicious_5pct = 0), 4) AS mean_excluding_flagged,
       ROUND(AVG(rating) FILTER (WHERE is_suspicious_5pct = 0) - AVG(rating), 4) AS change
FROM v_reviews
GROUP BY hair_group
ORDER BY change DESC;

-- 3. Products with at least 50 reviews: largest change in mean rating at 5% (Pantene co-wash: 4.3699 to 4.6154, +0.2455)
SELECT product_title,
       COUNT(*) AS reviews,
       SUM(is_suspicious_5pct) AS flagged,
       ROUND(AVG(rating), 4) AS mean_all,
       ROUND(AVG(rating) FILTER (WHERE is_suspicious_5pct = 0), 4) AS mean_excluding_flagged,
       ROUND(AVG(rating) FILTER (WHERE is_suspicious_5pct = 0) - AVG(rating), 4) AS change
FROM v_reviews
GROUP BY product_key, product_title
HAVING COUNT(*) >= 50
ORDER BY ABS(AVG(rating) FILTER (WHERE is_suspicious_5pct = 0) - AVG(rating)) DESC
LIMIT 5;
