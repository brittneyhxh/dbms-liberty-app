import mysql.connector

def get_all_books():
    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="1234",
        database="Online_Library"
    )
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM Book;")
    books = cursor.fetchall()
    cursor.close()
    conn.close()
    return books

if __name__ == "__main__":
    result = get_all_books()
    for book in result:
        print(book)
