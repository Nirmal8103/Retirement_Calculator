import os
import json
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from logic import calculate_retirement, run_monte_carlo

app = Flask(__name__)
app.config['SECRET_KEY'] = os.urandom(24)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///retirement.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
login_manager = LoginManager()
login_manager.login_view = 'login'
login_manager.init_app(app)

# Database Models
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(120), nullable=False)
    scenarios = db.relationship('Scenario', backref='user', lazy=True)

class Scenario(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    client_name = db.Column(db.String(100), nullable=True) # NEW
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.now)
    data_json = db.Column(db.Text, nullable=False) # Store input parameters

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Routes - Auth
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        if User.query.filter_by(username=username).first():
            flash('Username already exists.')
            return redirect(url_for('register'))
            
        new_user = User(username=username, password_hash=generate_password_hash(password))
        db.session.add(new_user)
        db.session.commit()
        flash('Registration successful! Please login.')
        return redirect(url_for('login'))
        
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        user = User.query.filter_by(username=username).first()
        
        if user and check_password_hash(user.password_hash, password):
            login_user(user)
            return redirect(url_for('dashboard'))
        
        flash('Invalid username or password.')
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

# Routes - Main Pages
@app.template_filter('from_json')
def from_json_filter(s):
    return json.loads(s)

@app.route('/')
def home():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

def get_ranked_scenarios(user_id):
    user_scenarios = Scenario.query.filter_by(user_id=user_id).all()
    
    scored_scenarios = []
    for s in user_scenarios:
        data = json.loads(s.data_json)
        calc_data = data.copy()
        calc_data['rate_of_return'] /= 100
        calc_data['rate_of_return_retirement'] /= 100
        calc_data['inflation_rate'] /= 100
        calc_data['salary_increase_rate'] /= 100
        
        results = calculate_retirement(calc_data)
        scored_scenarios.append({
            'scenario': s,
            'total_income': results['total_withdrawn'],
            'max_savings': results['max_savings']
        })
    
    scored_scenarios.sort(key=lambda x: x['total_income'], reverse=True)
    
    ranked_list = []
    for i, item in enumerate(scored_scenarios):
        rank = i + 1
        if rank == 1:
            label = "Best Strategy"
            color = "#ffd700" 
        elif rank == 2:
            label = "Runner Up"
            color = "#c0c0c0" 
        elif rank == 3:
            label = "Strong Contender"
            color = "#cd7f32" 
        elif rank == 4:
            label = "Worth Considering"
            color = "#a3b1c6"
        else:
            label = f"Rank: {rank}th"
            color = "#64748b"
            
        s = item['scenario']
        s.rank_label = label
        s.rank_color = color
        s.total_income_formatted = "${:,.0f}".format(item['total_income'])
        ranked_list.append(s)
    return ranked_list

@app.route('/dashboard')
@login_required
def dashboard():
    ranked_list = get_ranked_scenarios(current_user.id)
    return render_template('dashboard.html', scenarios=ranked_list)

@app.route('/delete-scenario/<int:scenario_id>', methods=['POST'])
@login_required
def delete_scenario(scenario_id):
    scenario = Scenario.query.get_or_404(scenario_id)
    if scenario.user_id != current_user.id:
        return "Unauthorized", 403
    db.session.delete(scenario)
    db.session.commit()
    return redirect(url_for('dashboard'))

@app.route('/data-entry')
@app.route('/edit-scenario/<int:scenario_id>')
@login_required
def data_entry(scenario_id=None):
    defaults = {
        'scenario_id': '',
        'name': 'My Plan',
        'client_name': current_user.username,
        'current_age': 30,
        'retirement_age': 65,
        'current_nest_egg': 10000,
        'rate_of_return': 4.5,
        'rate_of_return_retirement': 4.0,
        'inflation_rate': 1.5,
        'current_salary': 60000,
        'contribution_amount': 5000,
        'contribution_type': 'nominal',
        'salary_increase_rate': 2.0,
        'desired_income_active': 60000,
        'age_passive_start': 80,
        'desired_income_passive': 40000,
        'social_security_monthly': 2000
    }
    
    if scenario_id:
        scenario = Scenario.query.get_or_404(scenario_id)
        if scenario.user_id == current_user.id:
            db_data = json.loads(scenario.data_json)
            defaults.update(db_data)
            defaults['name'] = scenario.name
            defaults['scenario_id'] = scenario_id
            
    return render_template('data_entry.html', defaults=defaults)

@app.route('/calculate', methods=['POST'])
@login_required
def calculate():
    try:
        data = {
            'name': request.form.get('name', 'New Scenario'),
            'client_name': request.form.get('client_name', 'Client'),
            'current_age': int(request.form.get('current_age', 30)),
            'retirement_age': int(request.form.get('retirement_age', 65)),
            'current_nest_egg': float(request.form.get('current_nest_egg', 10000)),
            'rate_of_return': float(request.form.get('rate_of_return', 4.5)),
            'rate_of_return_retirement': float(request.form.get('rate_of_return_retirement', 4.0)),
            'inflation_rate': float(request.form.get('inflation_rate', 1.5)),
            'current_salary': float(request.form.get('current_salary', 60000)),
            'contribution_amount': float(request.form.get('contribution_amount', 5000)),
            'contribution_type': request.form.get('contribution_type', 'nominal'),
            'salary_increase_rate': float(request.form.get('salary_increase_rate', 2.0)),
            'desired_income_active': float(request.form.get('desired_income_active', 60000)),
            'age_passive_start': int(request.form.get('age_passive_start', 80)),
            'desired_income_passive': float(request.form.get('desired_income_passive', 40000)),
            'social_security_monthly': float(request.form.get('social_security_monthly', 2000))
        }
        
        # Prepare data for calculation (convert rates to decimals for internal logic if needed, 
        # though run_monte_carlo/calculate_retirement should be consistent)
        calc_data = data.copy()
        calc_data['rate_of_return'] /= 100
        calc_data['rate_of_return_retirement'] /= 100
        calc_data['inflation_rate'] /= 100
        calc_data['salary_increase_rate'] /= 100
        
        # Perform base calculation
        results = calculate_retirement(calc_data)
        
        # Perform Monte Carlo simulation
        mc_results = run_monte_carlo(data, iterations=100)
        
        # Process MC results for the "fan" chart (min, max, median)
        mc_summary = []
        for age_idx in range(len(results['log'])):
            age_values = [sim['log'][age_idx]['nest_egg_end'] for sim in mc_results]
            age_values.sort()
            mc_summary.append({
                'age': results['log'][age_idx]['age'],
                'p10': age_values[int(len(age_values) * 0.1)],
                'p50': age_values[int(len(age_values) * 0.5)],
                'p90': age_values[int(len(age_values) * 0.9)]
            })
        
        # Save to DB if requested
        save = request.form.get('save_scenario') == 'true'
        scenario_id = request.form.get('scenario_id')
        
        if save:
            if scenario_id:
                scenario = Scenario.query.get(int(scenario_id))
                if scenario and scenario.user_id == current_user.id:
                    scenario.name = data['name']
                    scenario.client_name = data.get('client_name', current_user.username)
                    scenario.data_json = json.dumps(data)
                    db.session.commit()
            else:
                new_scenario = Scenario(
                    name=data['name'],
                    client_name=data.get('client_name', current_user.username),
                    user_id=current_user.id,
                    data_json=json.dumps(data)
                )
                db.session.add(new_scenario)
                db.session.commit()
            
        return render_template('results.html', 
                               results=results, 
                               mc_summary=mc_summary,
                               scenario_name=data['name'], 
                               scenario_id=scenario_id,
                               inputs_json=json.dumps(data))
    except Exception as e:
        flash(f"Error: {str(e)}")
        import traceback
        print(traceback.format_exc())
        return redirect(url_for('data_entry'))

@app.route('/compare', methods=['GET', 'POST'])
@login_required
def compare():
    user_scenarios = Scenario.query.filter_by(user_id=current_user.id).all()
    if request.method == 'POST':
        s1_id = request.form.get('scenario1')
        s2_id = request.form.get('scenario2')
        
        s1 = Scenario.query.get(s1_id)
        s2 = Scenario.query.get(s2_id)
        
        if not s1 or not s2 or s1.user_id != current_user.id or s2.user_id != current_user.id:
            flash("Invalid scenarios selected.")
            return redirect(url_for('compare'))
            
        d1 = json.loads(s1.data_json)
        d2 = json.loads(s2.data_json)
        
        # Convert rates to decimals
        def to_decimal(d):
            c = d.copy()
            c['rate_of_return'] /= 100
            c['rate_of_return_retirement'] /= 100
            c['inflation_rate'] /= 100
            c['salary_increase_rate'] /= 100
            return c
            
        r1 = calculate_retirement(to_decimal(d1))
        r2 = calculate_retirement(to_decimal(d2))
        
        return render_template('compare_results.html', 
                               r1=r1, r2=r2, 
                               s1=s1, s2=s2,
                               n1=s1.name, n2=s2.name)
                               
    ranked_scenarios = get_ranked_scenarios(current_user.id)
    return render_template('compare_selection.html', scenarios=ranked_scenarios)

@app.route('/view-scenario/<int:scenario_id>')
@login_required
def view_scenario(scenario_id):
    scenario = Scenario.query.get_or_404(scenario_id)
    if scenario.user_id != current_user.id:
        return redirect(url_for('dashboard'))
    
    data = json.loads(scenario.data_json)
    calc_data = data.copy()
    calc_data['rate_of_return'] /= 100
    calc_data['rate_of_return_retirement'] /= 100
    calc_data['inflation_rate'] /= 100
    calc_data['salary_increase_rate'] /= 100
    
    results = calculate_retirement(calc_data)
    
    # Run MC for saved view as well
    mc_results = run_monte_carlo(data, iterations=50)
    mc_summary = []
    for age_idx in range(len(results['log'])):
        age_values = [sim['log'][age_idx]['nest_egg_end'] for sim in mc_results]
        age_values.sort()
        mc_summary.append({
            'age': results['log'][age_idx]['age'],
            'p10': age_values[int(len(age_values) * 0.1)],
            'p50': age_values[int(len(age_values) * 0.5)],
            'p90': age_values[int(len(age_values) * 0.9)]
        })
        
    return render_template('results.html', 
                           results=results, 
                           mc_summary=mc_summary,
                           scenario_name=scenario.name, 
                           scenario_id=scenario_id,
                           inputs_json=scenario.data_json)

# Initialize DB
with app.app_context():
    db.create_all()

if __name__ == '__main__':
    app.run(debug=True, port=5000)
