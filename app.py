from flask import Flask, render_template, request, redirect, session
import mysql.connector
import random

app = Flask(__name__)
app.secret_key = "super_secret_key"


# ---------------- DATABASE ----------------
db = mysql.connector.connect(
    host="localhost",
    user="root",      # change if needed
    password="123456",  # change if needed
    database="bankdb"
)

cursor = db.cursor(dictionary=True)


# ---------------- HOME ----------------
@app.route('/')
def home():
    return render_template("login.html")


# ---------------- REGISTER ----------------
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form['name']
        mobile = request.form['mobile']
        pin = request.form['pin']

        acctno = random.randint(100000000, 999999999)

        cursor.execute("""
        INSERT INTO customers(name, acctno, mobile, pin, balance)
        VALUES(%s,%s,%s,%s,0)
        """, (name, acctno, mobile, pin))

        db.commit()

        return f"Account Created! Your Account No: {acctno} <br><a href='/'>Login</a>"

    return render_template("register.html")


# ---------------- LOGIN ----------------
@app.route('/login', methods=['POST'])
def login():
    acct = request.form['acct']
    pin = request.form['pin']

    cursor.execute("SELECT * FROM customers WHERE acctno=%s AND pin=%s", (acct, pin))
    user = cursor.fetchone()

    if user:
        session['acct'] = acct
        return redirect('/dashboard')

    return "Invalid Login"


# ---------------- DASHBOARD ----------------
@app.route('/dashboard')
def dashboard():
    acct = session.get('acct')

    cursor.execute("SELECT * FROM customers WHERE acctno=%s", (acct,))
    user = cursor.fetchone()

    return render_template("dashboard.html", user=user)


# ---------------- DEPOSIT ----------------
@app.route('/deposit', methods=['POST'])
def deposit():
    amount = int(request.form['amount'])
    acct = session['acct']

    cursor.execute("UPDATE customers SET balance = balance + %s WHERE acctno=%s", (amount, acct))
    cursor.execute("INSERT INTO transactions(acctno,type,amount) VALUES(%s,'Deposit',%s)", (acct, amount))
    db.commit()

    return redirect('/dashboard')


# ---------------- WITHDRAW ----------------
@app.route('/withdraw', methods=['POST'])
def withdraw():
    amount = int(request.form['amount'])
    acct = session['acct']

    cursor.execute("SELECT balance FROM customers WHERE acctno=%s", (acct,))
    bal = cursor.fetchone()['balance']

    if bal >= amount:
        cursor.execute("UPDATE customers SET balance = balance - %s WHERE acctno=%s", (amount, acct))
        cursor.execute("INSERT INTO transactions(acctno,type,amount) VALUES(%s,'Withdraw',%s)", (acct, amount))
        db.commit()

    return redirect('/dashboard')


# ---------------- HISTORY ----------------
@app.route('/history')
def history():
    acct = session['acct']

    cursor.execute("SELECT * FROM transactions WHERE acctno=%s ORDER BY date DESC", (acct,))
    data = cursor.fetchall()

    return render_template("history.html", data=data)


# ---------------- LOGOUT ----------------
@app.route('/logout')
def logout():
    session.clear()
    return redirect('/')


if __name__ == "__main__":
    app.run(debug=True)
