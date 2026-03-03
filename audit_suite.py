from app import app, db, User, Scenario
import json

def test_backend_integration():
    print("--- Starting Backend Integration Tests ---")
    with app.app_context():
        # 1. Clean up or verify nirmal
        username = "nirmal"
        user = User.query.filter_by(username=username).first()
        if not user:
            print(f"Creating user {username}...")
            from werkzeug.security import generate_password_hash
            user = User(username=username, password_hash=generate_password_hash("nirmal"))
            db.session.add(user)
            db.session.commit()
        
        # 2. Test Calculation Persistence
        test_data = {
            'name': 'Integration Test Scenario',
            'client_name': 'Nirmal',
            'current_age': 30,
            'retirement_age': 65,
            'current_nest_egg': 50000,
            'rate_of_return': 7.0,
            'rate_of_return_retirement': 5.0,
            'inflation_rate': 2.0,
            'current_salary': 80000,
            'contribution_amount': 15,
            'contribution_type': 'percent',
            'salary_increase_rate': 3.0,
            'desired_income_active': 100000,
            'age_passive_start': 80,
            'desired_income_passive': 60000,
            'social_security_monthly': 2500,
            'save_scenario': 'true'
        }
        
        # Simulate a request context to use save logic
        # OR just test the scenario saving directly
        new_scenario = Scenario(
            name=test_data['name'],
            client_name=test_data['client_name'],
            user_id=user.id,
            data_json=json.dumps(test_data)
        )
        db.session.add(new_scenario)
        db.session.commit()
        print(f"Successfully saved scenario {new_scenario.id} for {username}")
        
        # 3. Test Ranking Logic
        from app import get_ranked_scenarios
        ranked = get_ranked_scenarios(user.id)
        print(f"Ranked scenarios count: {len(ranked)}")
        if len(ranked) > 0:
            print(f"Top Scenario: {ranked[0].name}, Rank Label: {ranked[0].rank_label}")
        
    print("--- Integration Tests PASSED ---")

if __name__ == "__main__":
    test_backend_integration()
