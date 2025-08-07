from flask import Flask, flash, render_template, request, redirect, url_for, session
import mysql.connector
from flask_bcrypt import Bcrypt

app = Flask(__name__)
app.secret_key = "secret_key"
bcrypt = Bcrypt(app)

# ---------- MySQL Connection ----------
def get_mysql_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="Adarsh@Mysql15",
        database="cricscout"
    )

# ---------- Home Routes ----------
@app.route('/')
def index():
    return render_template("index.html")

@app.route('/home')
def home():
    return render_template("home.html")

# ---------- Admin Registration ----------
@app.route('/admin_register', methods=['GET', 'POST'])
def admin_register():
    if request.method == 'POST':
        username = request.form['username'].strip()
        password = request.form['password'].strip()

        if not username or not password:
            return redirect(url_for('admin_register', message="Username and password are required."))

        hashed_password = bcrypt.generate_password_hash(password).decode('utf-8')
        conn = get_mysql_connection()
        cursor = conn.cursor()

        try:
            cursor.execute("INSERT INTO admin (username, password) VALUES (%s, %s)", (username, hashed_password))
            conn.commit()
            return redirect(url_for('admin_login', message="Admin registered successfully."))
        except mysql.connector.errors.IntegrityError:
            return redirect(url_for('admin_register', message="Username already exists."))
        finally:
            cursor.close()
            conn.close()

    return render_template("admin_register.html")

# ---------- Admin Login ----------
from urllib.parse import urlencode

@app.route('/admin_login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        username = request.form['username'].strip()
        password = request.form['password'].strip()

        if len(username) < 3 or len(password) < 6:
            message = "Username must be at least 3 characters and password at least 6 characters long."
            return redirect(url_for('admin_login') + '?' + urlencode({'message': message}))

        conn = get_mysql_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT admin_id, password FROM admin WHERE username=%s", (username,))
        result = cursor.fetchone()
        cursor.close()
        conn.close()

        if result and bcrypt.check_password_hash(result[1], password):
            session['admin_id'] = result[0]
            session['admin_username'] = username
            message = "Admin logged in successfully."
            return redirect(url_for('home') + '?' + urlencode({'message': message}))
        else:
            message = "Invalid admin credentials."
            return redirect(url_for('admin_login') + '?' + urlencode({'message': message}))

    return render_template("admin_login.html")




# ---------- Player Registration ----------
@app.route('/player_register', methods=['GET', 'POST'])
def player_register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        if not username or not password:
            return redirect(url_for('player_register', message="All fields are required."))

        hashed = bcrypt.generate_password_hash(password).decode('utf-8')

        conn = get_mysql_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("INSERT INTO player_login (username, password) VALUES (%s, %s)", (username, hashed))
            conn.commit()
            return redirect(url_for('player_login', message="Player registered successfully."))
        except mysql.connector.errors.IntegrityError:
            return redirect(url_for('player_register', message="Username already exists."))
        finally:
            cursor.close()
            conn.close()

    return render_template('player_register.html')

# ---------- Player Login ----------
@app.route('/player_login', methods=['GET', 'POST'])
def player_login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        conn = get_mysql_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT player_id, password FROM player_login WHERE username=%s", (username,))
        result = cursor.fetchone()
        cursor.close()
        conn.close()

        if result and bcrypt.check_password_hash(result[1], password):
            session['player_id'] = result[0]
            session['player_username'] = username
            return redirect(url_for('add_player', message="Player logged in successfully."))
        else:
            return redirect(url_for('player_login', message="Invalid player credentials."))

    return render_template("player_login.html")

# ---------- Player CRUD ----------
@app.route('/players', methods=['GET', 'POST'])
def add_player():
    conn = get_mysql_connection()
    cursor = conn.cursor()

    if request.method == 'POST':
        data = (
            request.form['name'],
            request.form['dob'],
            request.form['age'],
            request.form['gender'],
            request.form['role'],
            request.form['batting_style'],
            request.form['bowling_style'],
            request.form['matches_played'],
            request.form['runs_scored'],
            request.form['wickets_taken'],
            request.form['country'],
            request.form['state']
        )

        cursor.execute("""
            INSERT INTO player (
                name, dob, age, gender, role, batting_style, bowling_style,
                matches_played, runs_scored, wickets_taken, country, state
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """, data)
        conn.commit()
        return redirect(url_for('add_player', message="Player added successfully."))

    cursor.execute("SELECT * FROM player")
    players = cursor.fetchall()
    cursor.close()
    conn.close()

    return render_template("players.html", players=players)



# ---------- Scouting ----------
@app.route('/scouting', methods=['GET', 'POST'])
def scouting():
    conn = get_mysql_connection()
    cursor = conn.cursor()

    if request.method == 'POST':
        data = (
            request.form['scout_name'],
            request.form['player_id'],
            request.form['batting_rating'],
            request.form['bowling_rating'],
            request.form['fielding_rating']
        )

        cursor.execute("""
            INSERT INTO scouting (scout_name, player_id, batting_rating, bowling_rating, fielding_rating)
            VALUES (%s, %s, %s, %s, %s)
        """, data)

        cursor.execute("""
            INSERT IGNORE INTO auction_player_list (player_id, name)
            SELECT player_id, name FROM player WHERE player_id = %s
        """, (request.form['player_id'],))
        conn.commit()

        return redirect(url_for('scouting', message="Scouting record added and player added to auction list."))

    cursor.execute("""
        SELECT scouting_id, scout_name, player_id, batting_rating, bowling_rating, fielding_rating
        FROM scouting
    """)
    scouting_records = cursor.fetchall()

    cursor.execute("SELECT player_id, name, role, country, state FROM player")
    players = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template("scouting.html", players=players, records=scouting_records)





#-----------scouted_new_players_through_ADD-----
@app.route('/scouting_new')
def scouting_new():
    

    return render_template("scouting.html")








@app.route('/scouted_players')
def scouted_players():
    conn = get_mysql_connection()
    cursor = conn.cursor()
    cursor.execute("""
    SELECT DISTINCT p.name, p.age, p.role, p.batting_style, p.bowling_style
    FROM scouting s
    JOIN player p ON s.player_id = p.player_id
    """)
    players = cursor.fetchall()
    conn.close()

    return render_template('scouted_players.html', players=players)

# ---------- Auction ----------
@app.route('/auction')
def auction():
    conn = get_mysql_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM auction_player_list")
    players = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template("auction_player_list.html", players=players)

@app.route('/auction_player_list')
def auction_player_list():
    conn = get_mysql_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
    SELECT a.id, p.name, p.age, p.role, p.batting_style, p.bowling_style, s.batting_rating, s.bowling_rating, s.fielding_rating
    FROM auction_player_list a
    JOIN player p ON a.player_id = p.id
    JOIN scouting s ON a.scouting_id = s.id
    """)
    auction_data = cursor.fetchall()
    conn.close()
    return render_template('auction_list.html', auction_list=auction_data)

# ---------- Scouting Registration ----------
@app.route('/scouting_register', methods=['GET', 'POST'])
def scouting_register():
    if request.method == 'POST':
        username = request.form['username']
        password = bcrypt.generate_password_hash(request.form['password']).decode('utf-8')

        conn = get_mysql_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("INSERT INTO scouting_login (username, password) VALUES (%s, %s)", (username, password))
            conn.commit()
            return redirect(url_for('scouting_login', message="Scouting user registered successfully."))
        except mysql.connector.errors.IntegrityError:
            return redirect(url_for('scouting_register', message="Username already exists."))
        finally:
            cursor.close()
            conn.close()

    return render_template("scouting_register.html")

# ---------- Scouting Login ----------
@app.route('/scouting_login', methods=['GET', 'POST'])
def scouting_login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        conn = get_mysql_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT scout_id, password FROM scouting_login WHERE username=%s", (username,))
        result = cursor.fetchone()
        cursor.close()
        conn.close()

        if result and bcrypt.check_password_hash(result[1], password):
            session['scout_id'] = result[0]
            session['scout_username'] = username
            return redirect(url_for('scouting_home', message="Scouting user logged in successfully."))
        else:
            return redirect(url_for('scouting_login', message="Invalid scouting credentials."))

    return render_template("scouting_login.html")

# ---------- Scouting Home ----------
@app.route('/scouting_home')
def scouting_home():
    return render_template("scouting_home.html")

@app.route('/view_scouts')
def view_scouts():
    conn = get_mysql_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT DISTINCT scouting_id, scout_name FROM scouting")
    scouts = cursor.fetchall()
    conn.close()
    return render_template('view_scouts.html', scouts=scouts)

@app.route('/view_all_players')
def view_all_players():
    conn = get_mysql_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM player")
    players = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template('view_all_players.html', players=players)


#------------view all players for scout----------
@app.route('/view_all_players_scout')
def view_all_players_scout():
    conn = get_mysql_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM player")
    players = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template('view_all_players_scout.html', players=players)




#----------delete player-----------
@app.route('/delete_player/<int:player_id>', methods=['POST'])
def delete_player(player_id):
    conn = get_mysql_connection()
    cursor = conn.cursor()

    try:
        # First delete all scouting records related to this player
        cursor.execute("DELETE FROM scouting WHERE player_id = %s", (player_id,))
        
        # Then delete the player
        cursor.execute("DELETE FROM player WHERE player_id = %s", (player_id,))
        
        conn.commit()
    except mysql.connector.Error as err:
        conn.rollback()
        flash(f"Error deleting player: {err}", "error")
    finally:
        cursor.close()
        conn.close()

    return redirect(url_for('view_all_players'))






#----------delete scouts------------
@app.route('/delete_scout/<int:scout_id>', methods=['POST'])
def delete_scout(scout_id):
    conn = get_mysql_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("DELETE FROM scouting WHERE scouting_id = %s", (scout_id,))
        conn.commit()
    except mysql.connector.Error as err:
        conn.rollback()
        print(f"Error deleting scout: {err}")
    finally:
        cursor.close()
        conn.close()

    return redirect(url_for('view_scouts'))
  # Replace with your actual route




@app.route('/view_all_scouts')
def view_all_scouts():
    conn = get_mysql_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT scouting_id, scout_name FROM scouting")
    scouts = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template("views_scouts.html", scouts=scouts)






# ---------- Logout ----------
@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index', message="Logged out successfully."))

# ---------- Main ----------
if __name__ == '__main__':
    app.run(debug=True)
