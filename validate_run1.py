from logic import calculate_retirement

def validate_run1():
    print("Validating Run 1 (from PDF)...")
    
    # Inputs derived from PDF Page 1 & 2
    data = {
        'current_age': 30,
        'retirement_age': 70,
        'current_nest_egg': 0,
        'rate_of_return': 0.045, # Pre-retirement
        'rate_of_return_retirement': 0.040, # Post-retirement
        'current_salary': 60000,
        'contribution_amount': 6000, # 10%
        'salary_increase_rate': 0.02,
        'inflation_rate': 0.015,
        'desired_income_active': 44000,
        'age_passive_start': 80,
        'desired_income_passive': 44000
    }
    
    result = calculate_retirement(data)
    
    # Expected Values (from PDF Page 6 Recap)
    expected_max_savings = 866000 # Approx
    expected_end_80 = 704000 # Ending TF+NTF bal. at slow down age
    expected_end_100 = 34000 # Ending total bal. at age 100
    
    # Calculate actuals
    actual_max = result['max_savings']
    
    # Find specific years
    actual_end_80 = 0
    actual_end_100 = 0
    
    with open('output_final.txt', 'w', encoding='utf-8') as f:
        f.write("-" * 50 + "\n")
        f.write(f"{'Age':<5} {'Status':<10} {'Nest Egg':<15} {'Withdrawal':<15}\n")
        f.write("-" * 50 + "\n")
        
        for row in result['log']:
            if row['age'] == 80:
                actual_end_80 = row['nest_egg_end']
            if row['age'] == 100:
                actual_end_100 = row['nest_egg_end']
                
            # Print key ages to compare with PDF Layout
            if row['age'] in [30, 31, 69, 70, 71, 79, 80, 81, 100]:
                 f.write(f"{row['age']:<5} {row['status']:<10} ${row['nest_egg_end']:<15,.2f} ${row['withdrawal']:<15,.2f}\n")
    
        f.write("-" * 50 + "\n")
        f.write("COMPARISON:\n")
        f.write(f"Max Savings: Expected ~${expected_max_savings/1000}k, Actual ${actual_max/1000:,.1f}k\n")
        f.write(f"End Age 80:  Expected ~${expected_end_80/1000}k, Actual ${actual_end_80/1000:,.1f}k\n")
        f.write(f"End Age 100: Expected ~${expected_end_100/1000}k,  Actual ${actual_end_100/1000:,.1f}k\n")
        f.write("-" * 50 + "\n")

if __name__ == "__main__":
    validate_run1()
