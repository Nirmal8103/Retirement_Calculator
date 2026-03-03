from logic import calculate_retirement
import json

def test_basic_scenario():
    print("Testing Basic Scenario...")
    data = {
        'current_age': 50,
        'retirement_age': 60,
        'current_nest_egg': 100000,
        'rate_of_return': 0.05,
        'current_salary': 50000,
        'contribution_amount': 10000,
        'salary_increase_rate': 0.02,
        'desired_income_active': 40000,
        'age_passive_start': 80,
        'desired_income_passive': 30000
    }
    
    result = calculate_retirement(data)
    
    with open('test_output.txt', 'w') as f:
        f.write("-" * 30 + "\n")
        f.write(f"Max Savings: ${result['max_savings']:,.2f}\n")
        f.write(f"Total Withdrawn: ${result['total_withdrawn']:,.2f}\n")
        f.write("-" * 30 + "\n")
        
        # Print a few key years
        for row in result['log']:
            if row['age'] in [50, 55, 60, 65, 80, 100]:
                f.write(f"Age {row['age']}: Status={row['status']}, Nest Egg=${row['nest_egg_end']:,.2f}, Withdrawal=${row['withdrawal']:,.2f}\n")

if __name__ == "__main__":
    test_basic_scenario()
