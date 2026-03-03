import random

def calculate_retirement(data):
    """
    Calculates retirement nest egg and withdrawals year by year.
    """
    # Extract inputs with defaults (Matching app.py defaults)
    age = data.get('current_age', 30)
    retire_age = data.get('retirement_age', 65)
    nest_egg = data.get('current_nest_egg', 10000)
    roi_working = data.get('rate_of_return', 0.045)
    roi_retired = data.get('rate_of_return_retirement', 0.04)
    salary = data.get('current_salary', 60000)
    
    contribution_type = data.get('contribution_type', 'nominal') 
    contribution_val = data.get('contribution_amount', 5000)
    
    raise_rate = data.get('salary_increase_rate', 0.02)
    inflation_rate = data.get('inflation_rate', 0.015)
    
    active_income_start = data.get('desired_income_active', 60000)
    passive_age = data.get('age_passive_start', 80)
    passive_income_start = data.get('desired_income_passive', 40000)
    
    ss_monthly = data.get('social_security_monthly', 2000)
    ss_annual = ss_monthly * 12
    
    years_log = []
    max_savings = nest_egg
    total_withdrawn = 0
    total_ss_received = 0
    
    current_active_income = active_income_start
    current_passive_income = passive_income_start
    current_ss = ss_annual
    current_desired_withdrawal = 0
    
    # Support for specific year ROI (for Monte Carlo)
    yearly_rois = data.get('yearly_rois', {})

    while age <= 100:
        row = {
            'age': age,
            'nest_egg_start': round(nest_egg, 2),
            'salary': round(salary, 2),
            'contribution': 0,
            'withdrawal': 0,
            'social_security': 0,
            'nest_egg_end': 0,
            'status': 'Retired'
        }
        
        is_retired = (age >= retire_age)
        
        # Use provided yearly ROI or the mean
        current_roi = yearly_rois.get(age, roi_retired if is_retired else roi_working)
        
        growth = nest_egg * current_roi
        
        if not is_retired:
            row['status'] = 'Working'
            
            # Calculate contribution based on type
            if contribution_type == 'percent':
                current_contrib = salary * (contribution_val / 100)
            else:
                current_contrib = contribution_val
                
            row['contribution'] = round(current_contrib, 2)
            nest_egg = nest_egg + growth + current_contrib
            
            salary = salary * (1 + raise_rate)
            if contribution_type == 'nominal':
                contribution_val = contribution_val * (1 + raise_rate) 
            
            # Note: We do NOT inflate active_income_start/passive_income_start here.
            # The user enters the amount they want at the START of that phase.
            
        else:
            if age == retire_age:
                current_desired_withdrawal = active_income_start
                current_ss = ss_annual
            elif age == passive_age:
                current_desired_withdrawal = passive_income_start
            else:
                current_desired_withdrawal = current_desired_withdrawal * (1 + inflation_rate)
                current_ss = current_ss * (1 + inflation_rate)
            
            row['social_security'] = round(current_ss, 2)
            total_ss_received += current_ss
            
            needed_from_nest = max(0, current_desired_withdrawal - current_ss)
            available = nest_egg + growth
            
            if available >= needed_from_nest:
                withdrawal = needed_from_nest
                nest_egg = available - withdrawal
            else:
                withdrawal = available
                nest_egg = 0 
            
            row['withdrawal'] = round(withdrawal, 2)
            total_withdrawn += withdrawal
        
        if nest_egg > max_savings:
            max_savings = nest_egg
            
        row['nest_egg_end'] = round(nest_egg, 2)
        years_log.append(row)
        age += 1
        
    return {
        'log': years_log,
        'max_savings': round(max_savings, 2),
        'total_withdrawn': round(total_withdrawn, 2),
        'total_ss': round(total_ss_received, 2),
        'inflation_rate': inflation_rate
    }

def run_monte_carlo(data, iterations=50):
    """
    Runs multiple simulations with randomized ROI.
    """
    results = []
    
    # Volatility assumption (standard deviation of returns)
    std_dev = 0.07 # 7% volatility
    
    for _ in range(iterations):
        yearly_rois = {}
        # Randomize ROI for each year
        # Convert base rates from percentage to decimal before adding randomness
        base_roi_working = (data.get('rate_of_return', 4.5) / 100)
        base_roi_retired = (data.get('rate_of_return_retirement', 4.0) / 100)

        for age in range(data['current_age'], 101):
            mean = base_roi_retired if age >= data['retirement_age'] else base_roi_working
            yearly_rois[age] = random.normalvariate(mean, std_dev)
        
        sim_data = data.copy()
        sim_data['yearly_rois'] = yearly_rois
        # Pass the decimal ROIs directly
        sim_data['rate_of_return'] = base_roi_working
        sim_data['rate_of_return_retirement'] = base_roi_retired
        
        # Also convert other percentage-based rates to decimals for the simulation
        sim_data['inflation_rate'] = data.get('inflation_rate', 1.5) / 100
        sim_data['salary_increase_rate'] = data.get('salary_increase_rate', 2.0) / 100

        results.append(calculate_retirement(sim_data))
        
    return results
