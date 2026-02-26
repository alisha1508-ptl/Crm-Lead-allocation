from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from models import db, User 


# Initialize Flask app
app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///crm.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = 'crm-secret-key-123'

db.init_app(app)


# --------------------------------------------------
# Database Models
# --------------------------------------------------

class SalesRep(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100))
    active = db.Column(db.Boolean, default=True)

    leads = db.relationship('Lead', backref='rep', lazy=True)

    def __repr__(self):
        return f'<SalesRep {self.name}>'


class Lead(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    contact = db.Column(db.String(100))
    status = db.Column(db.String(20), default="new")
    rep_id = db.Column(db.Integer, db.ForeignKey("sales_rep.id"))
    created_date = db.Column(db.String(20))

    def __repr__(self):
        return f"<Lead {self.name}>"


# --------------------------------------------------
# Helper
# --------------------------------------------------

def get_current_date():
    return datetime.now().strftime("%d-%m-%Y")


def add_sample_data():
    """Runs only when DB empty"""
    if SalesRep.query.count() == 0:
        sample_reps = [
            SalesRep(name="John Smith", email="john@company.com"),
            SalesRep(name="Sarah Johnson", email="sarah@company.com"),
            SalesRep(name="Mike Davis", email="mike@company.com")
        ]
        db.session.add_all(sample_reps)
        db.session.commit()


# --------------------------------------------------
# Dashboard Route
# --------------------------------------------------
@app.route("/dashboard")
def dashboard():
    leads = Lead.query.all()
    users = User.query.all()
    return render_template("dashboard.html", leads=leads, users=users)

@app.route('/')
def home():
    reps_page = SalesRep.query.all()
    leads = Lead.query.all()
    last_allocations = Lead.query.order_by(Lead.id.desc()).limit(10).all()

    return render_template(
        'index.html',
        reps_page=reps_page,
        leads=leads,
        last_allocations=last_allocations
    )


# --------------------------------------------------
# Add User (Sales Rep)
# --------------------------------------------------

@app.route("/add_user", methods=["GET", "POST"])
def add_user():
    if request.method == "POST":
        username = request.form.get("username")
        email = request.form.get("email")
        role = request.form.get("role")

        # Check if email already exists
        existing_email = User.query.filter_by(email=email).first()
        if existing_email:
            flash("Email already exists! Please use another email.", "error")
            return redirect(url_for("add_user"))

        # Check if username exists
        existing_username = User.query.filter_by(username=username).first()
        if existing_username:
            flash("Username already exists! Choose another username.", "error")
            return redirect(url_for("add_user"))

        # Add new user
        new_user = User(username=username, email=email, role=role)
        db.session.add(new_user)
        db.session.commit()

        flash("User added successfully!", "success")
        return redirect(url_for("dashboard"))

    return render_template("add_user.html")


# --------------------------------------------------
# Sales Reps Page
# --------------------------------------------------

@app.route('/reps', methods=['GET', 'POST'])
def reps_page():
    if request.method == "POST":
        name = request.form.get("name")
        email = request.form.get("email")

        if not name:
            flash("Name is required!", "error")
            return redirect(url_for("reps_page"))

        new_rep = SalesRep(name=name, email=email)
        db.session.add(new_rep)
        db.session.commit()

        flash("Sales Representative Added Successfully!", "success")
        return redirect(url_for("reps_page"))

    # GET request → show page
    reps = SalesRep.query.all()
    return render_template("reps.html", reps=reps)

    reps = SalesRep.query.all()
    return render_template('reps.html', reps=reps)


@app.route('/toggle_rep/<int:rep_id>', methods=['POST'])
def toggle_rep(rep_id):
    rep = SalesRep.query.get(rep_id)

    if rep:
        rep.active = not rep.active
        db.session.commit()
        flash("Status changed!", "success")
    else:
        flash("Rep not found!", "error")

    return redirect(url_for('reps_page'))


# --------------------------------------------------
# Add Lead
# --------------------------------------------------

@app.route('/add_lead', methods=['GET', 'POST'])
def add_lead():
    if request.method == 'POST':
        name = request.form.get('name').strip()
        contact = request.form.get('contact').strip()

        if not name:
            flash("Lead name required!", 'error')
            return redirect(url_for('add_lead'))

        active_reps = SalesRep.query.filter_by(active=True).all()

        rep_id = None
        assigned_to = "Unassigned"

        if active_reps:
            rep_with_min_leads = min(active_reps, key=lambda rep: len(rep.leads))
            rep_id = rep_with_min_leads.id
            assigned_to = rep_with_min_leads.name

        new_lead = Lead(
            name=name,
            contact=contact or None,
            rep_id=rep_id,
            created_date=get_current_date()
        )

        db.session.add(new_lead)
        db.session.commit()

        flash(f"Lead added. Assigned to {assigned_to}", "success")
        return redirect(url_for('home'))

    return render_template('add_lead.html')


# --------------------------------------------------
# Update Lead Status
# --------------------------------------------------

@app.route('/update_status/<int:lead_id>', methods=['GET', 'POST'])
def update_status(lead_id):
    lead = Lead.query.get_or_404(lead_id)

    if request.method == 'POST':
        new_status = request.form.get('status')

        if new_status not in ['new', 'contacted', 'converted', 'lost']:
            flash("Invalid status!", 'error')
            return redirect(url_for('update_status', lead_id=lead_id))

        lead.status = new_status
        db.session.commit()

        flash("Status updated!", "success")
        return redirect(url_for('home'))

    return render_template("lead_status_update.html", lead=lead)


# --------------------------------------------------
# Full Allocation History
# --------------------------------------------------

@app.route('/last_allocation')
def last_allocation():
    leads = Lead.query.order_by(Lead.id.desc()).limit(2).all()
    return render_template('last_allocation.html', leads=leads)


# --------------------------------------------------
# Delete Lead
# --------------------------------------------------

@app.route('/delete_lead/<int:lead_id>', methods=['POST'])
def delete_lead(lead_id):
    lead = Lead.query.get(lead_id)

    if lead:
        db.session.delete(lead)
        db.session.commit()
        flash("Lead deleted!", "success")
    else:
        flash("Lead not found!", "error")

    return redirect(url_for('home'))


# --------------------------------------------------
# INIT
# --------------------------------------------------

with app.app_context():
    db.create_all()
    add_sample_data()

if __name__ == "__main__":
    app.run(debug=True)
