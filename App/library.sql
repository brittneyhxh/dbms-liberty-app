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
--  BOOKS TABLE (UPDATED: added release_year)
-- ------------------------
CREATE TABLE IF NOT EXISTS books (
  id INT AUTO_INCREMENT PRIMARY KEY,
  title VARCHAR(255) NOT NULL,
  author VARCHAR(200),
  genre VARCHAR(100),
  status VARCHAR(20) DEFAULT 'available',
  release_year INT NULL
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

-- ------------------------
--  RATINGS TABLE (NEW)
-- ------------------------
CREATE TABLE IF NOT EXISTS ratings (
  id INT AUTO_INCREMENT PRIMARY KEY,
  user_id INT NOT NULL,
  book_id INT NOT NULL,
  book_rating INT NULL,
  review TEXT,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
  FOREIGN KEY (book_id) REFERENCES books(id) ON DELETE CASCADE
);

-- ------------------------
--  WISHLISTS TABLE (NEW)
-- ------------------------
CREATE TABLE IF NOT EXISTS wishlists (
  id INT AUTO_INCREMENT PRIMARY KEY,
  user_id INT NOT NULL,
  book_title VARCHAR(255) NOT NULL,
  author_name VARCHAR(150) NULL,
  reason TEXT,
  status VARCHAR(20) DEFAULT 'pending',
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- ========================================================
--  SAMPLE BOOK DATA (UPDATED: added release years)
-- ========================================================
INSERT INTO books (title, author, genre, status, release_year) VALUES
('Atomic Habits', 'James Clear', 'Self-Help', 'available', 2018),
('To Kill a Mockingbird', 'Harper Lee', 'Fiction', 'available', 1960),
('The Great Gatsby', 'F. Scott Fitzgerald', 'Classic', 'available', 1925),
('1984', 'George Orwell', 'Dystopian', 'available', 1949),
('The Alchemist', 'Paulo Coelho', 'Adventure', 'available', 1988),
('Sapiens', 'Yuval Noah Harari', 'History', 'available', 2011),
('The Pragmatic Programmer', 'Andrew Hunt', 'Technology', 'available', 1999),
('Educated', 'Tara Westover', 'Memoir', 'available', 2018),
('Dune', 'Frank Herbert', 'Sci-Fi', 'available', 1965),
('The Hobbit', 'J.R.R. Tolkien', 'Fantasy', 'available', 1937),
('Brave New World', 'Aldous Huxley', 'Dystopian', 'available', 1932),
('The Catcher in the Rye', 'J.D. Salinger', 'Fiction', 'available', 1951),
('Fahrenheit 451', 'Ray Bradbury', 'Dystopian', 'available', 1953),
('The Lord of the Rings', 'J.R.R. Tolkien', 'Fantasy', 'available', 1954);