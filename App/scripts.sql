-- BASIC SQL SCRIPTS



-- QUERIES

-- Get all books
SELECT id, title, author, genre, published_year, status
FROM Book
ORDER BY title;

-- Get user's borrowed books
SELECT Book.title, Book.author, Borrowing
FROM Borrowing
	JOIN Book ON Book.book_id = Book.id
WHERE Borrowing.user_id = ? 
	AND Borrowing.return_date IS NULL;

-- Get borrow history
SELECT Book.title, Borrowing.borrow_date, Borrowing.return_date
FROM Borrowing
	JOIN Book ON Borrowing.book_id = Book.id
WHERE Borrowing.user_id = ?
ORDER BY Borrowing.borrow_date DESC;

-- Get waitlist entries for a user
SELECT W.id, B.title, W.position, W.joined_at
FROM Waitlist AS W
	JOIN Book AS B ON W.book_id = B.id
WHERE W.user_id = ?
ORDER BY W.joined_at ASC;

-- Get next person waiting for a book
SELECT user_id, position
FROM Waitlist
WHERE book_id = ?
ORDER BY position ASC
LIMIT 1;



-- INSERT

-- Add a new user when they sign up
INSERT INTO User (name, email, password_hash, dob)
VALUES (?, ?, ?, ?);

-- Add a new book (admin)
INSERT INTO Book (title, author, genre, published_year, status)
VALUES (?, ?, ?, ?, 'available');

-- Record new borrowing (book checkout)
INSERT INTO Borrowing (user_id, book_id)
VALUES (?, ?);

-- Add to waitlist (book currently borrowed)
INSERT INTO Waitlist (book_id, user_id, position)
VALUES (?, ?, ?);





-- UPDATE

-- Update book status when borrowed
UPDATE Book
SET status = 'borrowed'
WHERE id = ?;

-- Update book status when returned
UPDATE Book
SET status = 'available'
WHERE id = ?;

-- Mark borrowing as returned
UPDATE Borrowing
SET return_date = NOW()
WHERE id = ?;

 

-- DELETE

-- Delete a waitlist entry
DELETE FROM Waitlist
WHERE id = ?;

-- Delete all borrowings for a user
DELETE FROM Borrowing
WHERE user_id = ?;

-- Delete user account
DELETE FROM User
WHERE id = ?;





