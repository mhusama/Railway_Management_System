from flask import Blueprint, Flask,redirect,render_template, request, flash, url_for
from flask_sqlalchemy import SQLAlchemy
import pymysql
pymysql.install_as_MySQLdb()
from flask import session
from flask_login import UserMixin
from flask_login import login_required,login_user,login_manager,LoginManager,current_user
from sqlalchemy import text
import base64

from models import Test,Users,Train,Class, Seats, Ticket, TicketStatus, Payment
from models import Station, Reaches, Employee, WorksAt, Controls, Admin 
from models import app,db


from flask import make_response
from xhtml2pdf import pisa
from io import BytesIO

import sys
print(sys.executable)
print("That is the script")



login_manager = LoginManager(app)
login_manager.login_view = 'user_login'


@login_manager.user_loader
def load_user(user_id):
    user = Users.query.get(int(user_id))
    print(f"Loaded user: {user}, is_active: {hasattr(user, 'is_active')}")
    return user



@app.route("/")
def home():
    if 'user' in session:
        flash( f"Welcome! {session['user']['f_name']} " , "success")
    return render_template("home.html")



@app.route("/user_login", methods=['GET', 'POST'])
def user_login():
    if request.method == "POST":
        user_id = request.form.get('id')
        password = request.form.get('password')  # get password from form

        try:
            user = Users.query.filter_by(id=user_id).first()
            if user:
                # If passwords are hashed: use check_password_hash(user.password, password)
                if user.password == password:  # Plain text (NOT recommended for production)
                    session['user'] = {
                        'id': user.id,
                        'f_name': user.f_name,
                        'l_name': user.l_name,
                        'city': user.city,
                        'area': user.area,
                        'dob': str(user.dob),
                        'mobile_no': user.mobile_no
                    }
                    flash(f"Welcome! {user.f_name}", "success")
                    return redirect(url_for('home'))
                else:
                    flash("Incorrect password", "danger")
            else:
                flash("User ID not found", "danger")

        except Exception as e:
            flash(f"Error: {str(e)}", "danger")

    return render_template("user_login.html")


@app.route("/user_signup", methods=['POST', 'GET'])
def user_signup():
    if request.method == "POST":
        f_Name = request.form.get('f_Name')
        l_Name = request.form.get('l_Name')
        city = request.form.get('city')
        area = request.form.get('area')
        dob = request.form.get('dob')
        mobile_no = request.form.get('mobile_no')
        password = request.form.get('password')

        try:

            stmt = text("""
                INSERT INTO users (f_name, l_name, city, area, dob, mobile_no, password)
                VALUES (:f_name, :l_name, :city, :area, :dob, :mobile_no, :password)
            """)
            db.session.execute(stmt, {
                "f_name": f_Name,
                "l_name": l_Name,
                "city": city,
                "area": area,
                "dob": dob,
                "mobile_no": mobile_no,
                "password": password
            })
            db.session.commit()

            stmt = text("SELECT id FROM users ORDER BY id DESC LIMIT 1;")
            result = db.session.execute(stmt).fetchone()
            new_id = result[0]

            flash(f"User successfully registered! Your User ID is {new_id}", "success")
            return redirect(url_for('user_login'))

        except Exception as e:
            flash(f"Error: {str(e)}", "danger")

    return render_template("user_signup.html")


@app.route("/profile")
def profile():
    if 'user' in session:
        return render_template("profile.html", **session['user'])
    else:
        flash("Please log in first.")
        return redirect(url_for('user_login'))
    
@app.route('/logout')
def logout():
    session.pop('user', None)
    flash("Logged out successfully.", "info")
    return redirect(url_for('home'))

    
@app.route("/station")
def station():
    try:
        stmt = text("SELECT * FROM station")
        result = db.session.execute(stmt).fetchall()

        stations = []
        for row in result:
            stations.append({
                "station_no": row[0],
                "name": row[1],
                "city": row[2],
                "image": row[3]
            })

        return render_template("station.html", stations=stations)

    except Exception as e:
        flash(f"Error fetching station data: {e}", "danger")
        return render_template("station.html", stations=[])

    


@app.route("/train")
def train():
    try:
        stmt = text("""
            SELECT 
                T.train_id, 
                T.name AS train_name,
                T.image,
                GROUP_CONCAT(S.city ORDER BY R.stop_no SEPARATOR ' -> ')AS route
            FROM 
                reaches R
            JOIN 
                train T ON R.train_id = T.train_id
            JOIN 
                station S ON R.station_no = S.station_no
            GROUP BY 
                T.train_id, T.name, T.image
            ORDER BY 
                T.train_id;
        """)
        result = db.session.execute(stmt).fetchall()

        trains = []
        for row in result:

            trains.append({
                "train_id": row[0],
                "train_name": row[1],
                "image": row[2],
                "route": row[3]
            })

        return render_template("train.html", trains=trains)
    
    except Exception as e:
        flash(f"Error fetching train data: {e}", "danger")
        return render_template("train.html", trains=[])
    
    
@app.route('/book_ticket', methods=['GET', 'POST'])
def book_ticket():

    user = session.get('user')
    if not user:
        flash("Login required.", "warning")
        return redirect(url_for('user_login'))

    # Get distinct cities for dropdown
    city_query = text("SELECT DISTINCT city FROM Station")
    result = db.session.execute(city_query)
    cities = [row.city for row in result]

    trains = []

    if request.method == 'POST':
        # Case 1: The user selected source and destination
        if 'source' in request.form and 'destination' in request.form:
            source = request.form['source']
            destination = request.form['destination']

            if source != destination:
                query = text("""
                    SELECT 
                        T.train_id, 
                        T.name AS train_name,
                        T.image,
                        GROUP_CONCAT(S.city ORDER BY R.stop_no SEPARATOR ' -> ') AS route
                    FROM 
                        reaches R
                    JOIN 
                        train T ON R.train_id = T.train_id
                    JOIN 
                        station S ON R.station_no = S.station_no
                    GROUP BY 
                        T.train_id, T.name, T.image
                    HAVING 
                        route LIKE :src_pattern AND route LIKE :dst_pattern
                    ORDER BY 
                        T.train_id;
                """)

                result = db.session.execute(query, {
                    'src_pattern': f"%{source}%",
                    'dst_pattern': f"%{destination}%"
                }).fetchall()

                for row in result:
                    train_id = row[0]
                    route = row[3]

                    time_query = text("""
                        SELECT 
                            (SELECT R1.arrival_time 
                            FROM reaches R1 
                            JOIN station S1 ON R1.station_no = S1.station_no 
                            WHERE R1.train_id = :train_id AND S1.city = :source 
                            ORDER BY R1.arrival_time LIMIT 1) AS start_time,

                            (SELECT R2.arrival_time 
                            FROM reaches R2 
                            JOIN station S2 ON R2.station_no = S2.station_no 
                            WHERE R2.train_id = :train_id AND S2.city = :destination 
                            ORDER BY R2.arrival_time LIMIT 1) AS end_time
                    """)

                    time_result = db.session.execute(time_query, {
                        'train_id': train_id,
                        'source': source,
                        'destination': destination
                    }).fetchone()

                    trains.append({
                        "train_id": train_id,
                        "train_name": row[1],
                        "image": row[2],
                        "route": route,
                        "start_time": time_result.start_time,
                        "end_time": time_result.end_time
                    })

        # Case 2: The user clicked a "Select Train" button
        elif 'train_id' in request.form:
            train_id = request.form['train_id']
            session['selected_train_id'] = train_id
            return redirect(url_for('book_ticket2'))

    return render_template("book_ticket.html", cities=cities, trains=trains)


@app.route('/book_ticket2', methods=['GET', 'POST'])
def book_ticket2():
    if request.method == 'POST' and 'class_id' in request.form:
        # 🧾 This is the seat/date POST from the form
        class_id = request.form['class_id']
        train_id = request.form['train_id']
        source = request.form['source']
        destination = request.form['destination']
        start_time = request.form['start_time']
        end_time = request.form['end_time']
        travel_date = request.form['travel_date']
        num_seats_requested = int(request.form['num_seats'])

        # Step 1: Check available seats
        availability_query = text("""
            SELECT COUNT(*) 
            FROM seats 
            WHERE class_id = :class_id 
            AND date = :travel_date 
            AND is_available = 1
        """)
        result = db.session.execute(availability_query, {
            'class_id': class_id,
            'travel_date': travel_date
        }).scalar()

        if result >= num_seats_requested:
            flash(f"{num_seats_requested} seats are available!", "success")
            # Redirect to next step with all necessary POST data
            return redirect(url_for('book_ticket3'))
        else:
            flash(f"Only {result} seats available on {travel_date}. Please reduce seat count or choose another date.", "danger")
            # Continue to class selection page (retain previous form info)
            # So we fall back to the second half of the function

    # 🧾 This is the initial request or fallback after seat-check failure
    train_id = request.form.get('train_id')
    source = request.form.get('source')
    destination = request.form.get('destination')
    start_time = request.form.get('start_time')
    end_time = request.form.get('end_time')

    # Fetch class info
    class_query = text("""
        SELECT class_id, class_type, fare
        FROM class 
        WHERE train_id = :train_id
    """)
    class_result = db.session.execute(class_query, {'train_id': train_id}).fetchall()
    class_list = [{
        'class_id': row[0],
        'class_type': row[1],
        'fare': row[2],
    } for row in class_result]

    return render_template(
        "book_ticket2.html",
        train_id=train_id,
        source=source,
        destination=destination,
        start_time=start_time,
        end_time=end_time,
        classes=class_list
    )

    
@app.route('/book_ticket3', methods=['GET', 'POST'])
def book_ticket3():
    user = session.get('user')
    if not user:
        flash("Login required to book ticket.", "warning")
        return redirect(url_for('user_login'))

    if request.method == 'POST':
        # Collect data from form (from book_ticket2)
        train_id = request.form.get('train_id')
        class_id = request.form.get('class_id')
        source = request.form.get('source')
        destination = request.form.get('destination')
        start_time = request.form.get('start_time')
        end_time = request.form.get('end_time')
        travel_date = request.form.get('travel_date')
        num_seats = int(request.form.get('num_seats'))

        # Fetch available seats
        seat_query = text("""
            SELECT seat_no, aisle_no FROM seats
            WHERE class_id = :class_id AND date = :travel_date AND is_available = 1
            ORDER BY LENGTH(seat_no), aisle_no, seat_no
        """)
        seat_result = db.session.execute(seat_query, {
            "class_id": class_id,
            "travel_date": travel_date
        }).fetchall()

        return render_template('book_ticket3.html',
                               seats=seat_result,
                               num_seats=num_seats,
                               train_id=train_id,
                               class_id=class_id,
                               source=source,
                               destination=destination,
                               start_time=start_time,
                               end_time=end_time,
                               travel_date=travel_date)

    return redirect(url_for('book_ticket2'))

@app.route('/confirm_booking', methods=['POST'])
def confirm_booking():
    try:
        user = session.get('user')
        if not user:
            flash("Login required.", "warning")
            return redirect(url_for('user_login'))

        user_id = user['id']

        train_id = request.form.get('train_id')
        class_id = request.form.get('class_id')
        source = request.form.get('source')
        destination = request.form.get('destination')
        travel_date = request.form.get('travel_date')
        num_seats = int(request.form.get('num_seats'))
        selected_seats_raw = request.form.getlist('selected_seats')

        if len(selected_seats_raw) != num_seats:
            flash(f"You must select exactly {num_seats} seats. You selected {len(selected_seats_raw)}.", "danger")
            return redirect(url_for('book_ticket3'))

        # Get fare
        fare = db.session.execute(text("""
            SELECT fare FROM class WHERE class_id = :class_id
        """), {"class_id": class_id}).scalar()

        parsed_seats = []
        
        for item in selected_seats_raw:
            seat_no, aisle_no = item.split('|')
            parsed_seats.append((seat_no, aisle_no))

            # Insert ticket
            db.session.execute(text("""
                INSERT INTO ticket (id, train_id, class_id, seat_no, aisle_no, ticket_price, date)
                VALUES (:id, :train_id, :class_id, :seat_no, :aisle_no, :price, :travel_date)
            """), {
                "id": user_id,
                "train_id": train_id,
                "class_id": class_id,
                "seat_no": seat_no,
                "aisle_no": aisle_no,
                "price": fare,
                "travel_date": travel_date
            })

            # Get the inserted ticket_id
            result = db.session.execute(text ("""
                    select ticket_ID from ticket
                    where id = :id
                    order by ticket_ID desc
                    limit 1
                    """), {"id": user_id})
                        
                    
            
            ticket_id = result.scalar()

            # Insert into ticket_status
            db.session.execute(text("""
                INSERT INTO ticket_status (id, ticket_id, status)
                VALUES (:id, :ticket_id, :status)
            """), {
                "id": user_id,
                "ticket_id": ticket_id,
                "status": "waiting"
            })

            # Mark seat as unavailable
            db.session.execute(text("""
                UPDATE seats
                SET is_available = 0
                WHERE class_id = :class_id AND seat_no = :seat_no AND aisle_no = :aisle_no AND date = :travel_date
            """), {
                "class_id": class_id,
                "seat_no": seat_no,
                "aisle_no": aisle_no,
                "travel_date": travel_date
            })

        db.session.commit()

        return render_template("confirm_booking.html", 
                               seats=parsed_seats,
                               source=source,
                               destination=destination,
                               travel_date=travel_date,
                               train_id=train_id)

    except Exception as e:
        db.session.rollback()
        flash(f"Error confirming booking: {str(e)}", "danger")
        return redirect(url_for('book_ticket2'))
    

@app.route('/payment')
def payment():
    user = session.get('user')
    if not user:
        flash("Please login to proceed to payment.", "warning")
        return redirect(url_for('user_login'))

    user_id = user['id']

    result = db.session.execute(text("""
        SELECT ticket.train_id, ticket.seat_no, ticket.aisle_no, ticket.ticket_price
        FROM ticket
        JOIN ticket_status ON ticket.ticket_id = ticket_status.ticket_id
        WHERE ticket.id = :user_id AND ticket_status.status = 'waiting'
    """), {"user_id": user_id}).fetchall()

    unpaid_tickets = []
    total_due = 0

    for row in result:
        unpaid_tickets.append({
            "train_id": row.train_id,
            "seat_no": row.seat_no,
            "aisle_no": row.aisle_no
        })
        total_due += row.ticket_price

    return render_template("payment.html", unpaid_tickets=unpaid_tickets, total_due=total_due)

@app.route('/pay_bkash', methods=['POST'])
def pay_bkash():
    user = session.get('user')
    if not user:
        flash("Login required.", "warning")
        return redirect(url_for('user_login'))

    user_id = user['id']

    try:
        # Fetch all waiting tickets
        tickets = db.session.execute(text("""
            SELECT ticket.ticket_id, ticket.ticket_price
            FROM ticket
            JOIN ticket_status ON ticket.ticket_id = ticket_status.ticket_id
            WHERE ticket.id = :user_id AND ticket_status.status = 'waiting'
        """), {"user_id": user_id}).fetchall()

        # Insert payment for each ticket
        for ticket in tickets:
            db.session.execute(text("""
                INSERT INTO payment (pay_date, paid_amt, id, ticket_id)
                VALUES (CURRENT_DATE, :amt, :uid, :tid)
            """), {
                "amt": ticket.ticket_price,
                "uid": user_id,
                "tid": ticket.ticket_id
            })

        # Update ticket_status to 'paid'
        db.session.execute(text("""
            UPDATE ticket_status
            SET status = 'paid'
            WHERE id = :user_id AND status = 'waiting'
        """), {"user_id": user_id})

        db.session.commit()
        flash("Payment successful via bKash!", "success")
        return render_template("pay_done.html")

    except Exception as e:
        db.session.rollback()
        flash(f"Payment failed: {str(e)}", "danger")
        return redirect(url_for('payment'))


@app.route('/pay_mobile_banking', methods=['POST'])
def pay_mobile_banking():
    user = session.get('user')
    if not user:
        flash("Login required.", "warning")
        return redirect(url_for('user_login'))

    user_id = user['id']

    try:
        # Fetch all waiting tickets
        tickets = db.session.execute(text("""
            SELECT ticket.ticket_id, ticket.ticket_price
            FROM ticket
            JOIN ticket_status ON ticket.ticket_id = ticket_status.ticket_id
            WHERE ticket.id = :user_id AND ticket_status.status = 'waiting'
        """), {"user_id": user_id}).fetchall()

        # Insert payment for each ticket
        for ticket in tickets:
            db.session.execute(text("""
                INSERT INTO payment (pay_date, paid_amt, id, ticket_id)
                VALUES (CURRENT_DATE, :amt, :uid, :tid)
            """), {
                "amt": ticket.ticket_price,
                "uid": user_id,
                "tid": ticket.ticket_id
            })

        # Update ticket_status to 'paid'
        db.session.execute(text("""
            UPDATE ticket_status
            SET status = 'paid'
            WHERE id = :user_id AND status = 'waiting'
        """), {"user_id": user_id})

        db.session.commit()
        flash("Payment successful via Mobile Banking!", "success")
        return render_template("pay_done.html")

    except Exception as e:
        db.session.rollback()
        flash(f"Payment failed: {str(e)}", "danger")
        return redirect(url_for('payment'))



@app.route('/my_tickets')
def my_tickets():
    user = session.get('user')
    if not user:
        flash("Please login to view your tickets.", "warning")
        return redirect(url_for('user_login'))

    user_id = user['id']

    result = db.session.execute(text("""
        SELECT 
            ticket.ticket_id,
            ticket.train_id,
            ticket.seat_no,
            ticket.aisle_no,
            ticket.date,
            ticket.ticket_price,
            ticket_status.status
        FROM ticket
        JOIN ticket_status ON ticket.ticket_id = ticket_status.ticket_id
        WHERE ticket.id = :user_id
        ORDER BY ticket.date DESC
    """), {"user_id": user_id}).fetchall()

    tickets = [{
        "ticket_id": row.ticket_id,
        "train_id": row.train_id,
        "seat_no": row.seat_no,
        "aisle_no": row.aisle_no,
        "date": row.date,
        "price": row.ticket_price,
        "status": row.status
    } for row in result]

    return render_template("my_tickets.html", tickets=tickets)

@app.route('/download_ticket', methods=['POST'])
def download_ticket():
    ticket_id = request.form.get('ticket_id')
    user = session.get('user')
    if not user:
        flash("Login required.", "warning")
        return redirect(url_for('user_login'))

    # Fetch ticket and user info with aliasing
    ticket = db.session.execute(text("""
        SELECT 
            u.f_name,
            t.ticket_id,
            t.train_id,
            t.class_id,
            t.seat_no,
            t.aisle_no,
            t.date,
            t.ticket_price
        FROM users u
        JOIN ticket t ON u.id = t.id
        JOIN ticket_status ts ON ts.ticket_id = t.ticket_id
        WHERE t.ticket_id = :ticket_id AND t.id = :user_id AND ts.status = 'paid'
    """), {
        "ticket_id": ticket_id,
        "user_id": user['id']
    }).fetchone()

    if not ticket:
        flash("Ticket not found or unpaid.", "danger")
        return redirect(url_for('my_tickets'))

    # Render HTML to PDF
    html = render_template("ticket_pdf.html", ticket=ticket)
    pdf = BytesIO()
    pisa_status = pisa.CreatePDF(html, dest=pdf)

    if pisa_status.err:
        flash("Error generating PDF.", "danger")
        return redirect(url_for('my_tickets'))

    response = make_response(pdf.getvalue())
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = f'attachment; filename=ticket_{ticket_id}.pdf'
    return response

@app.route('/transactions')
def transactions():
    if 'user' not in session:
        flash("Please log in to view your transactions.", "warning")
        return redirect(url_for('user_login'))

    user_id = session['user']['id']
    try:
        stmt = text("""
            SELECT pay_date, paid_amt, id, ticket_id 
            FROM payment 
            WHERE id = :user_id
            ORDER BY pay_date DESC
        """)
        result = db.session.execute(stmt, {"user_id": user_id}).fetchall()

        payments = [{
            "pay_date": row.pay_date,
            "paid_amt": row.paid_amt,
            "user_id": row.id,
            "ticket_id": row.ticket_id
        } for row in result]

        return render_template('transactions.html', payments=payments)
    except Exception as e:
        flash(f"Error fetching transactions: {e}", "danger")
        return render_template('transactions.html', payments=[])



@app.route('/add_station', methods=['GET', 'POST'])
def add_station():
    if request.method == 'POST':
        station_no = request.form.get('station_no')
        name = request.form.get('name')
        city = request.form.get('city')
        image = request.form.get('image')

        try:
            stmt = text("""
                INSERT INTO station (station_no, name, city, image)
                VALUES (:station_no, :name, :city, :image)
            """)
            db.session.execute(stmt, {
                "station_no": station_no,
                "name": name,
                "city": city,
                "image": image
            })
            db.session.commit()
            flash("Station added successfully!", "success")
            return redirect(url_for('station'))
        except Exception as e:
            flash(f"Error: {str(e)}", "danger")
            return render_template("add_station.html")

    return render_template("add_station.html")


@app.route("/admin", methods=['GET', 'POST'])
def admin():
    if 'admin' not in session:
        flash("Please log in as admin.", "warning")
        return redirect(url_for('admin_login'))
    return render_template("admin.html")

@app.route("/admin_login", methods=['GET', 'POST'])
def admin_login():
    if request.method == "POST":
        emp_id = request.form.get("emp_id")
        password = request.form.get("password")

        try:
            # Raw SQL query to match admin credentials and get employee info
            stmt = text("""
                SELECT a.admin_id, e.emp_id, e.f_name, e.l_name, e.role
                FROM admin a
                JOIN employee e ON a.emp_id = e.emp_id
                WHERE a.emp_id = :emp_id AND a.password = :password
            """)
            result = db.session.execute(stmt, {"emp_id": emp_id, "password": password}).fetchone()

            if result:
                session['admin'] = {
                    'admin_id': result.admin_id,
                    'emp_id': result.emp_id,
                    'f_name': result.f_name,
                    'l_name': result.l_name,
                    'role': result.role
                }
                flash(f"Welcome Admin {result.f_name}!", "success")
                return redirect(url_for('admin'))
            else:
                flash("Invalid Admin credentials", "danger")

        except Exception as e:
            flash(f"Login error: {str(e)}", "danger")

    return render_template("admin_login.html")


@app.route('/admin_signup', methods=['GET', 'POST'])
def admin_signup():
    if request.method == 'POST':
        emp_id = request.form.get('emp_id')
        password = request.form.get('password')

        try:
            # Check if emp_id exists in employee table
            emp_exists = db.session.execute(text("SELECT 1 FROM employee WHERE emp_id = :emp_id"), {'emp_id': emp_id}).first()
            if not emp_exists:
                flash("Employee ID not found in employee records.", "danger")
                return render_template("admin_signup.html")

            # Insert into admin table
            db.session.execute(text("""
                INSERT INTO admin (emp_id, password)
                VALUES (:emp_id, :password)
            """), {"emp_id": emp_id, "password": password})
            db.session.commit()

            flash("Admin signup successful!", "success")
            return redirect(url_for('admin_login'))

        except Exception as e:
            db.session.rollback()
            flash(f"Signup failed: {str(e)}", "danger")

    return render_template("admin_signup.html")



@app.route('/admin_dashboard')
def admin_dashboard():
    if 'admin' not in session:
        flash("Please log in as admin.", "warning")
        return redirect(url_for('admin_login'))

    admin_id = session['admin']['admin_id']

    admin = {}

    # Join admin and employee tables
    result = db.session.execute(text("""
        SELECT 
            a.admin_id,
            e.emp_id,
            e.f_name,
            e.l_name,
            e.role,
            e.mobile_no
        FROM admin a
        JOIN employee e ON a.emp_id = e.emp_id
        WHERE a.admin_id = :admin_id
    """), {"admin_id": admin_id}).fetchone()

    if not result:
        flash("Admin data not found.", "danger")
        return redirect(url_for('admin_login'))

    admin = {
        "admin_id": result.admin_id,
        "emp_id": result.emp_id,
        "f_name": result.f_name,
        "l_name": result.l_name,
        "role": result.role,
        "mobile_no": result.mobile_no
    }

    return render_template("admin_dashboard", admin=admin)

@app.route('/add_employee', methods=['GET', 'POST'])
def add_employee():
    if request.method == 'POST':
        f_name = request.form.get('f_name')
        l_name = request.form.get('l_name')
        mobile_no = request.form.get('mobile_no')
        role = request.form.get('role')

        try:
            # Insert into employee
            db.session.execute(text("""
                INSERT INTO employee (f_name, l_name, role, mobile_no)
                VALUES (:f_name, :l_name, :role, :mobile_no)
            """), {
                "f_name": f_name,
                "l_name": l_name,
                "role": role,
                "mobile_no": mobile_no
            })
            db.session.commit()

            emp_id = db.session.execute(text("select * from employee order by Emp_ID desc")).scalar()

            if role == 'Admin':
                password = request.form.get('password')
                db.session.execute(text("""
                    INSERT INTO admin (emp_id, password)
                    VALUES (:emp_id, :password)
                """), {"emp_id": emp_id, "password": password})

            elif role == 'Station Staff':
                station_id = request.form.get('station_id')
                db.session.execute(text("""
                    INSERT INTO works_at (emp_id, station_no, role)
                    VALUES (:emp_id, :station_no, :role)
                """), {"emp_id": emp_id, "station_no": station_id, "role": role})

            else:  # Train roles
                train_id = request.form.get('train_id')
                db.session.execute(text("""
                    INSERT INTO controls (emp_id, train_id, role)
                    VALUES (:emp_id, :train_id, :role)
                """), {"emp_id": emp_id, "train_id": train_id, "role": role})

            db.session.commit()
            flash(f"Employee added successfully! ID: {emp_id}", "success")
            return redirect(url_for('admin'))

        except Exception as e:
            db.session.rollback()
            flash(f"Error: {str(e)}", "danger")

    return render_template("add_employee.html")


@app.route('/admin_transactions')
def admin_transactions():
    if 'admin' not in session:
        flash("Admin login required.", "warning")
        return redirect(url_for('admin_login'))

    try:
        stmt = text("""
            SELECT 
                p.pay_date, 
                p.paid_amt, 
                p.id AS user_id,
                u.f_name, 
                u.l_name,
                p.ticket_id
            FROM payment p
            JOIN users u ON p.id = u.id
            ORDER BY p.pay_date DESC
        """)
        result = db.session.execute(stmt).fetchall()

        transactions = []
        for row in result:
            transactions.append({
                "pay_date": row.pay_date,
                "paid_amt": row.paid_amt,
                "user_id": row.user_id,
                "f_name": row.f_name,
                "l_name": row.l_name,
                "ticket_id": row.ticket_id
            })

        return render_template("admin_transactions.html", transactions=transactions)

    except Exception as e:
        flash(f"Error loading transactions: {str(e)}", "danger")
        return render_template("admin_transactions.html", transactions=[])

@app.route('/show_employees')
def show_employees():
    try:
        result = db.session.execute(text("""
            SELECT * FROM employee
        """)).fetchall()

        return render_template("show_employees.html", employees=result)
    except Exception as e:
        flash(f"Error fetching employees: {e}", "danger")
        return render_template("show_employees.html", employees=[])


@app.route('/show_admin')
def show_admin():
    try:
        result = db.session.execute(text("""
            SELECT a.admin_id, e.emp_id, e.f_name, e.l_name, e.mobile_no, e.role
            FROM admin a
            JOIN employee e ON a.emp_id = e.emp_id
        """)).fetchall()

        return render_template("show_admin.html", admins=result)
    except Exception as e:
        flash(f"Error fetching admin data: {e}", "danger")
        return render_template("show_admin.html", admins=[])


@app.route('/show_controls')
def show_controls():
    try:
        result = db.session.execute(text("""
            SELECT e.emp_id, e.f_name, e.l_name, c.train_id, c.role
            FROM employee e
            JOIN controls c ON e.emp_id = c.emp_id
        """)).fetchall()

        return render_template("show_controls.html", controls=result)
    except Exception as e:
        flash(f"Error fetching controls data: {e}", "danger")
        return render_template("show_controls.html", controls=[])


@app.route('/show_works_at')
def show_works_at():
    try:
        result = db.session.execute(text("""
            SELECT s.station_no, s.name, s.city, e.emp_id, e.f_name, e.l_name, w.role
            FROM station s
            JOIN works_at w ON s.station_no = w.station_no
            JOIN employee e ON w.emp_id = e.emp_id
        """)).fetchall()

        return render_template("show_works_at.html", assignments=result)
    except Exception as e:
        flash(f"Error fetching works_at data: {e}", "danger")
        return render_template("show_works_at.html", assignments=[])

@app.route('/edit_reaches')
def edit_reaches():
    if 'admin' not in session:
        flash("Admin login required.", "warning")
        return redirect(url_for('admin_login'))

    try:
        result = db.session.execute(text("""
            SELECT * 
            FROM reaches 
            JOIN station ON reaches.station_no = station.station_no
            ORDER BY reaches.train_id, reaches.stop_no
        """)).fetchall()

        return render_template("edit_reaches.html", rows=result)

    except Exception as e:
        flash(f"Error fetching reaches data: {str(e)}", "danger")
        return render_template("edit_reaches.html", rows=[])

from datetime import datetime

@app.route('/edit_arrival/<int:train_id>/<int:station_no>/<arrival_time>', methods=['GET', 'POST'])
def edit_arrival(train_id, station_no, arrival_time):
    if 'admin' not in session:
        flash("Admin login required.", "warning")
        return redirect(url_for('admin_login'))

    if request.method == 'POST':
        new_time = request.form.get('new_time')
        try:
            db.session.execute(text("""
                UPDATE reaches
                SET arrival_time = :new_time
                WHERE train_id = :train_id AND station_no = :station_no AND arrival_time = :old_time
            """), {
                "new_time": new_time,
                "train_id": train_id,
                "station_no": station_no,
                "old_time": arrival_time
            })
            db.session.commit()
            flash("Arrival time updated successfully.", "success")
            return redirect(url_for('edit_reaches'))
        except Exception as e:
            db.session.rollback()
            flash(f"Update failed: {str(e)}", "danger")

    return render_template("edit_arrival.html", train_id=train_id, station_no=station_no, arrival_time=arrival_time)

from flask import render_template, request, session, redirect, url_for, flash
from sqlalchemy import text
@app.route('/show_classes')
def show_classes():
    classes = []
    try:
        results = db.session.execute(text("""
            SELECT class_ID, train_ID, class_type, fare, no_of_aisle, seat_per_aisle 
            FROM class
        """)).fetchall()


        classes = [
            {
                "class_id": row[0],
                "train_id": row[1],
                "class_type": row[2],
                "fare": row[3],
                "no_of_aisle": row[4],
                "seat_per_aisle": row[5]
            }
            for row in results
        ]

        return render_template("show_classes.html", classes=classes)

    except Exception as e:
        flash(f"Error fetching class data: {str(e)}", "danger")
        return render_template("show_classes.html", classes=[])

@app.route('/show_seats', methods=['GET', 'POST'])
def show_seats():
    seats = []
    class_id = None

    if request.method == 'POST':
        class_id = request.form.get('class_id')
        try:
            stmt = text("""
                SELECT class_id, aisle_no, seat_no, date, is_available FROM seats
                WHERE class_id = :class_id
                ORDER BY date, aisle_no, seat_no
            """)
            result = db.session.execute(stmt, {"class_id": class_id,}).fetchall()
            seats = result
        except Exception as e:
            flash(f"Error fetching seat data: {str(e)}", "danger")

    return render_template("show_seats.html", seats=seats, class_id=class_id)

from datetime import datetime
import string

@app.route('/generate_seats', methods=['GET', 'POST'])
def generate_seats():
    if request.method == 'POST':
        selected_date = request.form.get('date')

        try:
            seat_date = datetime.strptime(selected_date, "%Y-%m-%d").date()

            # Fetch all classes
            classes = db.session.execute(text("SELECT class_id, no_of_aisle, seat_per_aisle FROM class")).fetchall()

            seat_inserts = []

            for class_id, no_of_aisle, seat_per_aisle in classes:
                # Aisle labels: A, B, C, ...
                for i in range(no_of_aisle):
                    aisle = string.ascii_uppercase[i]
                    for seat_no in range(1, seat_per_aisle + 1):
                        # Check if this seat already exists for this date
                        existing = db.session.execute(text("""
                            SELECT class_id FROM seats 
                            WHERE class_id = :class_id AND aisle_no = :aisle_no AND seat_no = :seat_no AND date = :date
                            limit 1
                        """), {
                            "class_id": class_id,
                            "aisle_no": aisle,
                            "seat_no": seat_no,
                            "date": seat_date
                        }).fetchone()

                        if not existing:
                            seat_inserts.append({
                                "class_id": class_id,
                                "aisle_no": aisle,
                                "seat_no": seat_no,
                                "date": seat_date,
                                "is_available": True
                            })

                            if existing:
                                flash(f"Seats already available for {seat_date}.", "success")
                                return render_template(generate_seats.html)

            # Bulk insert
            for seat in seat_inserts:
                db.session.execute(text("""
                    INSERT INTO seats (seat_no, aisle_no, class_id, date, is_available)
                    VALUES (:seat_no, :aisle_no, :class_id, :date, :is_available)
                """), seat)

            db.session.commit()
            flash(f"Successfully generated {len(seat_inserts)} seats for {seat_date}.", "success")
        except Exception as e:
            db.session.rollback()
            flash(f"Error generating seats: {str(e)}", "danger")


        return redirect(url_for('generate_seats'))

    return render_template("generate_seats.html")



#@app.route('/addUser', methods=['POST','GET'])
#def addUser():
#    return render_template(addUser)

@app.route("/test")
def test():
    try:
        a=Test.query.all()
        print(a)
        return 'MY DATABASE IS CONNECTED'
    except Exception as e:
        print(e)
        return f'MY DATABASE IS NOT CONNECTED {e}'
    


app.run(debug=True)








