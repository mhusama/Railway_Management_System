from flask import Flask,redirect,render_template, request, flash, url_for
from flask_sqlalchemy import SQLAlchemy
import pymysql
pymysql.install_as_MySQLdb()
from flask import session

from flask_login import UserMixin
from flask_login import login_required,login_user,login_manager,LoginManager,current_user
from sqlalchemy import text
import base64

# mydatabase connection
local_server=True
app = Flask(__name__)
app.secret_key = "usama"
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:root@localhost:3306/rms'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

class Test(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key = True, autoincrement = True)
    name = db.Column(db.String(50))

# 1. Users Table
class Users(db.Model, UserMixin):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    f_name = db.Column(db.String(50))
    l_name = db.Column(db.String(50))
    city = db.Column(db.String(50))
    area = db.Column(db.String(50))
    dob = db.Column(db.Date)
    mobile_no = db.Column(db.String(20))
    password = db.Column(db.String(100))  # Add this line



# 2. Train Table
class Train(db.Model):
    __tablename__ = 'train'
    train_id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    image = db.Column(db.String(255))


# 3. Class Table
class Class(db.Model):
    __tablename__ = 'class'
    class_id = db.Column(db.Integer, primary_key=True)
    train_id = db.Column(db.Integer, db.ForeignKey('train.train_id'))
    class_type = db.Column(db.String(20))
    fare = db.Column(db.Integer)
    no_of_aisle = db.Column(db.Integer)
    seat_per_aisle = db.Column(db.Integer)


# 4. Seats Table
class Seats(db.Model):
    __tablename__ = 'seats'

    seat_no = db.Column(db.Integer, primary_key=True)
    aisle_no = db.Column(db.String(1), primary_key=True)
    class_id = db.Column(db.Integer, db.ForeignKey('class.class_id'), primary_key=True)
    date = db.Column(db.Date, primary_key=True)
    is_available = db.Column(db.Boolean)



# 5. Ticket Table
class Ticket(db.Model):
    __tablename__ = 'ticket'
    ticket_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    id = db.Column(db.Integer, db.ForeignKey('users.id'))
    train_id = db.Column(db.Integer, db.ForeignKey('train.train_id'))
    class_id = db.Column(db.Integer, db.ForeignKey('class.class_id'))
    seat_no = db.Column(db.Integer)
    aisle_no = db.Column(db.String(5))
    ticket_price = db.Column(db.Integer)
    date = db.Column(db.Date)



# 6. Payment Table
class Payment(db.Model):
    __tablename__ = 'payment'
    pay_date = db.Column(db.Date)
    paid_amt = db.Column(db.Numeric(10, 2))
    id = db.Column(db.Integer, db.ForeignKey('users.id'), primary_key=True)
    ticket_id = db.Column(db.Integer, db.ForeignKey('ticket.ticket_id'), primary_key=True)


# 7. Ticket_Status Table
class TicketStatus(db.Model):
    __tablename__ = 'ticket_status'
    id = db.Column(db.Integer)
    status = db.Column(db.String(10))
    ticket_id = db.Column(db.Integer, db.ForeignKey('ticket.ticket_id'), primary_key=True)



# 8. Station Table
class Station(db.Model):
    __tablename__ = 'station'
    station_no = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    city = db.Column(db.String(50))
    image = db.Column(db.String(255))


# 9. Reaches Table
class Reaches(db.Model):
    __tablename__ = 'reaches'
    train_id = db.Column(db.Integer, db.ForeignKey('train.train_id'), primary_key=True)
    station_no = db.Column(db.Integer, db.ForeignKey('station.station_no'), primary_key=True)
    arrival_time = db.Column(db.Time, primary_key=True)
    stop_no = db.Column(db.Integer)


# 10. Employee Table
class Employee(db.Model):
    __tablename__ = 'employee'
    emp_id = db.Column(db.Integer, primary_key=True)
    role = db.Column(db.String(50))
    f_name = db.Column(db.String(50))
    l_name = db.Column(db.String(50))
    mobile_no = db.Column(db.String(15))


# 11. Works_at Table
class WorksAt(db.Model):
    __tablename__ = 'works_at'
    emp_id = db.Column(db.Integer, db.ForeignKey('employee.emp_id'), primary_key=True)
    station_no = db.Column(db.Integer, db.ForeignKey('station.station_no'), primary_key=True)
    role = db.Column(db.String(50))




# 12. Controls Table
class Controls(db.Model):
    __tablename__ = 'controls'
    emp_id = db.Column(db.Integer, db.ForeignKey('employee.emp_id'), primary_key=True)
    train_id = db.Column(db.Integer, db.ForeignKey('train.train_id'), primary_key=True)
    role = db.Column(db.String(50))



#13. Admin Table
class Admin(db.Model):
    __tablename__ = 'admin'
    admin_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    emp_id = db.Column(db.Integer, db.ForeignKey('employee.emp_id'), unique=True)
    password = db.Column(db.String(100))



    