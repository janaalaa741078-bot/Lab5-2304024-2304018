USE library_db;

INSERT INTO author (author_id, name, country) VALUES
(1, 'Agatha Christie', 'UK'),
(2, 'J.K. Rowling', 'UK'),
(3, 'Dan Brown', 'USA'),
(4, 'Paulo Coelho', 'Brazil'),
(5, 'Naguib Mahfouz', 'Egypt')
ON DUPLICATE KEY UPDATE
    name = VALUES(name),
    country = VALUES(country);

INSERT INTO publisher (publisher_id, name, country) VALUES
(1, 'Bloomsbury Publishing', 'UK'),
(2, 'Doubleday', 'USA'),
(3, 'HarperCollins', 'UK')
ON DUPLICATE KEY UPDATE
    name = VALUES(name),
    country = VALUES(country);

INSERT INTO category (category_id, name) VALUES
(1, 'Mystery'),
(2, 'Fantasy'),
(3, 'Thriller')
ON DUPLICATE KEY UPDATE
    name = VALUES(name);

INSERT INTO book (book_id, title, price, publish_year, author_id, publisher_id, category_id) VALUES
(1, 'Murder on the Orient Express', 18.50, 1934, 1, 3, 1),
(2, 'And Then There Were None', 16.00, 1939, 1, 3, 1),
(3, 'The ABC Murders', 14.99, 1936, 1, 3, 1),
(4, 'Harry Potter and the Philosophers Stone', 22.00, 1997, 2, 1, 2),
(5, 'Harry Potter and the Chamber of Secrets', 24.50, 1998, 2, 1, 2),
(6, 'Harry Potter and the Prisoner of Azkaban', 25.00, 1999, 2, 1, 2),
(7, 'The Da Vinci Code', 19.99, 2003, 3, 2, 3),
(8, 'Angels & Demons', 17.50, 2000, 3, 2, 3),
(9, 'The Alchemist', 15.00, 1988, 4, 3, 2),
(10, 'Eleven Minutes', 13.50, 2003, 4, 3, 3)
ON DUPLICATE KEY UPDATE
    title = VALUES(title),
    price = VALUES(price),
    publish_year = VALUES(publish_year),
    author_id = VALUES(author_id),
    publisher_id = VALUES(publisher_id),
    category_id = VALUES(category_id);

INSERT INTO member (member_id, name, email, join_date) VALUES
(1, 'Jana Alaa', 'jana@example.com', '2026-01-10'),
(2, 'Mohamed Tarek', 'mohamed@example.com', '2026-02-15'),
(3, 'Zeina Khaled', 'zeina@example.com', '2026-03-01'),
(4, 'Omar Hassan', 'omar@example.com', '2026-04-12'),
(5, 'Yara Adel', 'yara@example.com', '2026-05-20')
ON DUPLICATE KEY UPDATE
    name = VALUES(name),
    email = VALUES(email),
    join_date = VALUES(join_date);

INSERT INTO loan (loan_id, book_id, member_id, loan_date, return_date) VALUES
(1, 1, 1, '2026-06-01', '2026-06-10'),
(2, 1, 2, '2026-06-15', '2026-06-25'),
(3, 1, 3, '2026-07-01', NULL),
(4, 4, 1, '2026-06-05', '2026-06-18'),
(5, 4, 2, '2026-07-02', NULL),
(6, 7, 1, '2026-06-12', '2026-06-20'),
(7, 7, 4, '2026-07-05', '2026-07-15'),
(8, 2, 1, '2026-07-10', NULL),
(9, 5, 3, '2026-07-12', '2026-07-22'),
(10, 8, 2, '2026-07-18', '2026-07-28'),
(11, 9, 4, '2026-08-01', '2026-08-11'),
(12, 3, 1, '2026-08-05', NULL)
ON DUPLICATE KEY UPDATE
    book_id = VALUES(book_id),
    member_id = VALUES(member_id),
    loan_date = VALUES(loan_date),
    return_date = VALUES(return_date);

INSERT INTO review (review_id, book_id, member_id, rating, review_date) VALUES
(1, 1, 1, 5, '2026-06-12'),
(2, 1, 2, 3, '2026-06-26'),
(3, 2, 1, 4, '2026-07-12'),
(4, 3, 1, 2, '2026-08-06'),
(5, 4, 1, 5, '2026-06-20'),
(6, 4, 2, 4, '2026-07-04'),
(7, 5, 3, 5, '2026-07-23'),
(8, 7, 4, 4, '2026-07-16'),
(9, 9, 4, 3, '2026-08-12')
ON DUPLICATE KEY UPDATE
    book_id = VALUES(book_id),
    member_id = VALUES(member_id),
    rating = VALUES(rating),
    review_date = VALUES(review_date);