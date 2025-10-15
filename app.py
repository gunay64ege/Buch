import pymysql
import pymysql.cursors
from flask import Flask, render_template, request, redirect, url_for, flash
from flask_bootstrap import Bootstrap5 
# Die Importe für Flask-WTF und Bootstrap5 wurden entfernt
# import os # Ist hier nicht mehr nötig

app = Flask(__name__)
# Secret Key ist für flash() Nachrichten erforderlich
app.secret_key = 'dein_geheimer_schluessel' 

# --- DATENBANK-KONFIGURATION ---
db_config = {
    'host': 'localhost',
    'user': 'root', 
    'password': 'UserHblfaHerbst2025!', 
    'database': 'rookie',
    'cursorclass': pymysql.cursors.DictCursor
}

def get_db_connection():
    """Stellt die Verbindung zur MySQL-Datenbank her."""
    return pymysql.connect(**db_config)

# ==============================================================================
# ROUTEN DEFINITION
# ==============================================================================

@app.route('/')
def index():
    """Leitet die Startseite (/ ) auf die Buchliste (/books) um."""
    return redirect(url_for('books'))

@app.route('/books')
def books():
    """Zeigt die Liste aller Bücher an."""
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute("SELECT * FROM Buch ORDER BY id DESC")
            books = cursor.fetchall()
        return render_template('books.html', books=books)
    finally:
        conn.close()

@app.route('/add_book', methods=['GET', 'POST'])
def add_book():
    """Behandelt das Hinzufügen neuer Bücher (manuelle Validierung)."""
    if request.method == 'POST':
        title = request.form.get('title')
        author = request.form.get('author')
        year = request.form.get('year')
        
        # MANUELLE VALIDIERUNG (statt form.validate_on_submit())
        if not title or not author:
            flash('Titel und Autor sind erforderlich!', 'danger')
            # Hier müssen die eingegebenen Daten wieder an das Formular übergeben werden (ist komplizierter ohne WTForms)
            return render_template('add_book.html', title=title, author=author, year=year)

        conn = get_db_connection() 
        try:
            with conn.cursor() as cursor:
                cursor.execute(
                    "INSERT INTO Buch (title, author, year) VALUES (%s, %s, %s)",
                    (title, author, year)
                )
                conn.commit()
            flash('Buch erfolgreich hinzugefügt!', 'success')
            return redirect(url_for('books'))
        finally:
            conn.close() 

    # Im GET-Fall oder wenn die Validierung fehlschlägt und die Daten beibehalten werden sollen
    return render_template('add_book.html') # Hier wird kein 'form' Objekt übergeben

@app.route('/books/edit/<int:id>', methods=['GET', 'POST'])
def edit_book(id):
    """Behandelt das Bearbeiten eines bestehenden Buches."""
    conn = get_db_connection() 
    
    try:
        with conn.cursor() as cursor:
            cursor.execute("SELECT * FROM Buch WHERE id = %s", (id,))
            book = cursor.fetchone()
        
        if book is None:
            flash('Buch nicht gefunden!', 'danger')
            return redirect(url_for('books'))
        
        if request.method == 'POST':
            title = request.form.get('title')
            author = request.form.get('author')
            year = request.form.get('year')

            # MANUELLE VALIDIERUNG
            if not title or not author:
                flash('Titel und Autor sind erforderlich!', 'danger')
                return render_template('edit_book.html', book={'id': id, 'title': title, 'author': author, 'year': year})

            with conn.cursor() as cursor:
                cursor.execute(
                    "UPDATE Buch SET title = %s, author = %s, year = %s WHERE id = %s",
                    (title, author, year, id)
                )
                conn.commit()
            flash('Buch aktualisiert!', 'info')
            return redirect(url_for('books'))

        # Im GET-Fall (vor dem POST)
        return render_template('edit_book.html', book=book)

    finally:
        conn.close()


@app.route('/books/delete/<int:id>', methods=['POST'])
def delete_book(id):
    """Löscht ein Buch."""
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute("DELETE FROM Buch WHERE id = %s", (id,))
            conn.commit()
        flash('Buch gelöscht!', 'warning')
    finally:
        conn.close()
        
    return redirect(url_for('books'))


if __name__ == '__main__':
    app.run(debug=True)