DROP DATABASE IF EXISTS Online_Library;
CREATE DATABASE IF NOT EXISTS Online_Library;
USE Online_Library;


CREATE TABLE IF NOT EXISTS Publisher(
    Name VARCHAR(50) PRIMARY KEY,
    Phone_Number VARCHAR(10),
    Email VARCHAR(50),
    Location VARCHAR(50)
);

INSERT INTO Publisher (Name, Phone_Number, Email, Location)
VALUES
('Penguin Books', '1234567890', 'contact@penguin.com', 'New York'),
('HarperCollins', '2345678901', 'info@harpercollins.com', 'London'),
('Random House', '3456789012', 'support@randomhouse.com', 'Berlin'),
('Oxford Press', '4567890123', 'services@oxfordpress.com', 'Oxford'),
('Cambridge Press', '5678901234', 'contact@cambridgepress.com', 'Cambridge');


CREATE TABLE IF NOT EXISTS Author(
    AuthorID INT PRIMARY KEY,
    Full_Name VARCHAR(50),
    Birth_Date DATE,
    Average_Rating INT
);

INSERT INTO Author (AuthorID, Full_Name, Birth_Date, Average_Rating)
VALUES
(1, 'J.K. Rowling', '1965-07-31', 95),
(2, 'George R.R. Martin', '1948-09-20', 90),
(3, 'Haruki Murakami', '1949-01-12', 88),
(4, 'Isabel Allende', '1942-08-02', 85),
(5, 'Paulo Coelho', '1947-08-24', 80);


CREATE TABLE IF NOT EXISTS Book (
    ISBN INT PRIMARY KEY,
    Edition VARCHAR(50),
    Publication_Date DATE,
    Language VARCHAR(50)
);


INSERT INTO Book (ISBN, Edition, Publication_Date, Language)
VALUES
(111111, 'First Edition', '2020-05-10', 'English'),
(222222, 'Second Edition', '2021-08-15', 'French'),
(333333, 'Revised Edition', '2023-01-01', 'Japanese'),
(444444, 'Collector Edition', '2022-09-23', 'Spanish'),
(555555, 'Limited Edition', '2024-12-01', 'German');


CREATE TABLE IF NOT EXISTS Written_By(
    ISBN INT,
    AuthorID INT,
    PRIMARY KEY (ISBN, AuthorID),
    FOREIGN KEY (ISBN) REFERENCES Book(ISBN),
    FOREIGN KEY (AuthorID) REFERENCES Author(AuthorID)
);

INSERT INTO Written_By (ISBN, AuthorID)
VALUES
(111111, 1),
(222222, 2),
(333333, 3),
(444444, 4),
(555555, 5);

CREATE TABLE IF NOT EXISTS Published_By(
    ISBN INT,
    Publisher_Name VARCHAR(50),
    PRIMARY KEY (ISBN, Publisher_Name),
    FOREIGN KEY (ISBN) REFERENCES Book(ISBN),
    FOREIGN KEY (Publisher_Name) REFERENCES Publisher(Name)
);

INSERT INTO Published_By (ISBN, Publisher_Name)
VALUES
(111111, 'Penguin Books'),
(222222, 'HarperCollins'),
(333333, 'Random House'),
(444444, 'Oxford Press'),
(555555, 'Cambridge Press');

CREATE TABLE IF NOT EXISTS Book_Genre(
	ISBN INT,
    Genre VARCHAR(50),
    PRIMARY KEY (ISBN, Genre),
    FOREIGN KEY (ISBN) REFERENCES Book (ISBN)
);


INSERT INTO Book_Genre (ISBN, Genre)
VALUES
(111111, 'Fantasy'),
(111111, 'Adventure'),
(222222, 'Romance'),
(333333, 'Sci-Fi'),
(333333, 'Mystery'),
(444444, 'Non-fiction');


CREATE TABLE IF NOT EXISTS Wait_list (
    ISBN INT,
    Num_Waiting INT,
    Last_Update_Date DATE,
    Active_Status BOOL,
    PRIMARY KEY (ISBN, Num_Waiting),
    FOREIGN KEY (ISBN) REFERENCES Book(ISBN)
);

INSERT INTO Wait_list (ISBN, Num_Waiting, Last_Update_Date, Active_Status)
VALUES
(111111, 12, '2025-10-20', TRUE),
(222222, 5,  '2025-09-12', TRUE),
(333333, 0,  '2025-08-01', FALSE),
(444444, 8,  '2025-10-10', TRUE),
(555555, 3,  '2025-07-18', FALSE);


CREATE TABLE IF NOT EXISTS User (
    UserID INT AUTO_INCREMENT PRIMARY KEY,
    Name VARCHAR(100) NOT NULL,
    Phone_Number VARCHAR(15) NOT NULL,
    Email VARCHAR(100) NOT NULL,
    Birth_Date DATE,
    CHECK (Phone_Number REGEXP '^\\+?[0-9]{10,15}$'),
    CHECK (Email REGEXP '^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\\.[A-Za-z]{2,}$')
);

INSERT INTO User (Name, Phone_Number, Email, Birth_Date)
VALUES
('Alice Johnson', '+14155552671', 'alice@gmail.com', '1995-06-10'),
('Bob Smith', '9876543210', 'bob@yahoo.com', '1988-03-15'),
('Charlie Tanaka', '+81312345678', 'charlie@outlook.com', '1990-11-25'),
('Diana Müller', '4915123456789', 'diana@gmail.com', '1985-02-08');

CREATE TABLE IF NOT EXISTS Is_On(
    UserID INT,
    ISBN INT,
    Position INT NOT NULL ,
    PRIMARY KEY (UserID,ISBN),
    FOREIGN KEY (UserID) REFERENCES User(UserID),
    FOREIGN KEY (ISBN) REFERENCES Book(ISBN)
);

INSERT INTO Is_On (UserID, ISBN, Position)
VALUES
(1, 111111, 1),
(2, 111111, 2),
(3, 111111, 3),
(2, 222222, 1),
(4, 222222, 2),
(1, 333333, 1),
(3, 444444, 1),
(4, 555555, 1);

-- TBD
-- CREATE TABLE IF NOT EXISTS Past_Books (
-- 	UserID INT,
--     ISBN INT,
--     PRIMARY KEY (UserID),
--     FOREIGN KEY (UserID) REFERENCES Borrow_History
-- );

-- INSERT INTO Past_Books (UserID, ISBN)
-- VALUES
-- (1, 111111),
-- (2, 111111),
-- (3, 111111),
-- (2, 222222),
-- (1, 333333),
-- (3, 444444),
-- (4, 555555);

CREATE TABLE IF NOT EXISTS Borrow_History (
	UserID INT,
    ISBN INT,
	Borrow_Date DATE,
    PRIMARY KEY (UserID, ISBN, Borrow_Date),
    FOREIGN KEY (UserID) REFERENCES User(UserID)
);

INSERT INTO Borrow_History (UserID, ISBN, Borrow_Date)
VALUES
(1, 111111, '2019-03-12'),
(2, 111111, '2020-07-25'),
(3, 111111, '2021-02-09'),
(2, 222222, '2022-01-18'),
(1, 333333, '2023-09-02'),
(3, 444444, '2024-05-14'),
(4, 555555, '2024-11-20');

CREATE TABLE IF NOT EXISTS Borrows (
	UserID INT,
    ISBN INT,
    Due_Date DATE,
    Borrow_Date DATE,
    PRIMARY KEY (UserID, ISBN),
    FOREIGN KEY (UserID) REFERENCES User(UserID),
    FOREIGN KEY (ISBN) REFERENCES Book(ISBN)
);

INSERT INTO Borrows ()
VALUES
(1, 111111, '2019-03-12', '2024-11-22'),
(2, 111111, '2020-07-25', '2023-07-06'),
(3, 111111, '2021-02-09', '2022-09-29'),
(2, 222222, '2022-01-18', '2025-02-21'),
(1, 333333, '2023-09-02', '2020-03-30'),
(3, 444444, '2024-05-14', '2021-08-10'),
(4, 555555, '2024-11-20', '2023-10-26');

SELECT * FROM Book;
SELECT * FROM Book_Genre;
SELECT * FROM Wait_list;
SELECT * FROM User;
SELECT * FROM Is_On;
SELECT * FROM Author;
SELECT * FROM Written_By;
SELECT * FROM Publisher;
SELECT * FROM Published_By;
SELECT * FROM Borrow_History;
SELECT * FROM Borrows;