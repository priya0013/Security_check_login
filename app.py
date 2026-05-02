from flask import Flask, request, jsonify
import mysql.connector
import bcrypt

app = Flask(__name__)

# Database connection
db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="priya@33699",
    database="security_login"
)

# -------------------------
#  INSECURE LOGIN (for demo attack)
# -------------------------
@app.route('/login_insecure', methods=['POST'])
def login_insecure():
    data = request.json
    username = data['name']
    password = data['password']

    cursor = db.cursor()

    # ❌ Vulnerable query
    query = f"SELECT * FROM users WHERE name = '{username}' AND password = '{password}'"
    cursor.execute(query)

    user = cursor.fetchone()

    if user:
        return jsonify({"message": "Login Success (INSECURE)"})
    else:
        return jsonify({"message": "Login Failed"})


# -------------------------
#  SECURE LOGIN
# -------------------------
@app.route('/login_secure', methods=['POST'])
def login_secure():
    data = request.json
    username = data['name']
    password = data['password']

    cursor = db.cursor()

    #  Safe query
    query = "SELECT password FROM users WHERE name = %s"
    cursor.execute(query, (username,))
    result = cursor.fetchone()

    if result:
        stored_password = result[0]

        if bcrypt.checkpw(password.encode('utf-8'), stored_password.encode('utf-8')):
            return jsonify({"message": "Login Success (SECURE)"})

    return jsonify({"message": "Login Failed"})


# -------------------------
#  REGISTER USER (with hashing)
# -------------------------
@app.route('/register', methods=['POST'])
def register():
    data = request.json
    username = data['name']
    password = data['password']

    cursor = db.cursor()

    #  Hash password
    hashed = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())

    query = "INSERT INTO users (name, password) VALUES (%s, %s)"
    cursor.execute(query, (username, hashed.decode('utf-8')))
    db.commit()

    return jsonify({"message": "User Registered Successfully"})


if __name__ == '__main__':
    app.run(debug=True)