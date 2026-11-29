USE library_db;

SELECT title,
       price,
       (SELECT AVG(price) FROM book) AS avg_library_price
FROM book_details
WHERE price > (SELECT AVG(price) FROM book)
ORDER BY price DESC;

SELECT b.book_id, b.title, b.price, b.publish_year
FROM book b
WHERE NOT EXISTS (
    SELECT 1 FROM loan l WHERE l.book_id = b.book_id
);

SELECT m.member_id, m.name, m.email, m.join_date
FROM member m
WHERE NOT EXISTS (
    SELECT 1 FROM loan l WHERE l.member_id = m.member_id
);

SELECT bd.category_name, bd.title, bd.price
FROM book_details bd
WHERE bd.price = (
    SELECT MAX(bd2.price)
    FROM book_details bd2
    WHERE bd2.category_id = bd.category_id
);

SELECT bd.category_name, bd.title, bd.price
FROM book_details bd
WHERE bd.price > (
    SELECT AVG(bd2.price)
    FROM book_details bd2
    WHERE bd2.category_id = bd.category_id
);

SELECT m.member_id, m.name, COALESCE(lc.loan_count, 0) AS loan_count
FROM member m
LEFT JOIN (
    SELECT member_id, COUNT(*) AS loan_count
    FROM loan
    GROUP BY member_id
) lc ON m.member_id = lc.member_id
WHERE COALESCE(lc.loan_count, 0) > (
    SELECT AVG(total_loans)
    FROM (
        SELECT COUNT(l.loan_id) AS total_loans
        FROM member m2
        LEFT JOIN loan l ON m2.member_id = l.member_id
        GROUP BY m2.member_id
    ) member_totals
);

SELECT a.author_id, a.name, a.country
FROM author a
WHERE EXISTS (
    SELECT 1
    FROM book b
    JOIN loan l ON b.book_id = l.book_id
    WHERE b.author_id = a.author_id
);

SELECT b.book_id,
       b.title,
       COUNT(r.review_id) AS review_count,
       COALESCE(ROUND(AVG(r.rating), 2), 0) AS avg_rating,
       CASE
           WHEN COUNT(r.review_id) = 0 THEN 'No review'
           WHEN AVG(r.rating) >= 4.5 THEN 'Excellent'
           WHEN AVG(r.rating) >= 3.5 THEN 'Good'
           ELSE 'Fair'
       END AS rating_label
FROM book b
LEFT JOIN review r ON b.book_id = r.book_id
GROUP BY b.book_id, b.title;

SELECT b.book_id,
       b.title,
       ROUND(AVG(r.rating), 2) AS avg_rating
FROM book b
JOIN review r ON b.book_id = r.book_id
GROUP BY b.book_id, b.title
HAVING AVG(r.rating) > (SELECT AVG(rating) FROM review);

SELECT country FROM author WHERE country IS NOT NULL
UNION
SELECT country FROM publisher WHERE country IS NOT NULL;

SELECT DISTINCT country FROM author WHERE country IS NOT NULL
INTERSECT
SELECT DISTINCT country FROM publisher WHERE country IS NOT NULL;

SELECT DISTINCT country FROM author WHERE country IS NOT NULL
EXCEPT
SELECT DISTINCT country FROM publisher WHERE country IS NOT NULL;

SELECT name, 'Author' AS type FROM author
UNION ALL
SELECT name, 'Member' AS type FROM member
ORDER BY name ASC;