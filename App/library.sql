-- ========================================================
--  LIBERTY Library Database Schema
-- ========================================================
DROP DATABASE IF EXISTS Online_Library;
CREATE DATABASE IF NOT EXISTS Online_Library CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE Online_Library;

-- ------------------------
--  USERS TABLE
-- ------------------------
CREATE TABLE IF NOT EXISTS users (
  id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(100) NOT NULL,
  email VARCHAR(120) NOT NULL UNIQUE,
  password_hash VARCHAR(255) NOT NULL,
  dob DATE NULL
);

-- ------------------------
--  BOOKS TABLE
-- ------------------------
CREATE TABLE IF NOT EXISTS books (
  id INT AUTO_INCREMENT PRIMARY KEY,
  title VARCHAR(255) NOT NULL,
  author VARCHAR(200),
  genre VARCHAR(100),
  status VARCHAR(20) DEFAULT 'available'
);

-- ------------------------
--  BORROWINGS TABLE
-- ------------------------
CREATE TABLE IF NOT EXISTS borrowings (
  id INT AUTO_INCREMENT PRIMARY KEY,
  user_id INT NOT NULL,
  book_id INT NOT NULL,
  borrow_date DATETIME DEFAULT CURRENT_TIMESTAMP,
  due_date DATETIME NULL,
  return_date DATETIME NULL,
  FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
  FOREIGN KEY (book_id) REFERENCES books(id) ON DELETE CASCADE
);

-- ------------------------
--  WAITLIST TABLE
-- ------------------------
CREATE TABLE IF NOT EXISTS waitlist (
  id INT AUTO_INCREMENT PRIMARY KEY,
  book_id INT NOT NULL,
  user_id INT NOT NULL,
  position INT NOT NULL,
  joined_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (book_id) REFERENCES books(id) ON DELETE CASCADE,
  FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- ========================================================
--  SAMPLE BOOK DATA
-- ========================================================
INSERT INTO books (title, author, genre, status) VALUES
('Atomic Habits', 'James Clear', 'Self-Help', 'available'),
('To Kill a Mockingbird', 'Harper Lee', 'Fiction', 'available'),
('The Great Gatsby', 'F. Scott Fitzgerald', 'Classic', 'available'),
('1984', 'George Orwell', 'Dystopian', 'available'),
('The Alchemist', 'Paulo Coelho', 'Adventure', 'available'),
('Sapiens', 'Yuval Noah Harari', 'History', 'available'),
('The Pragmatic Programmer', 'Andrew Hunt', 'Technology', 'available'),
('Educated', 'Tara Westover', 'Memoir', 'available');