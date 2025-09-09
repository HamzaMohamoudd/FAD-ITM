import pandas as pd
import numpy as np
from sklearn.ensemble import IsolationForest
import joblib
import random
import os

# Import the feature engineering logic from the detection_api module
# This requires setting up the project to handle imports across directories
import sys
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from detection_api.features import feature_engineer # Assuming features.py exists

def generate_normal_traffic(records=10000):
    """Generates a large dataset of simulated 'normal' user logs."""
    print(f"Generating {records} records of normal traffic...")
    normal_logs = []
    for _ in range(records):
        log = {
            'timestamp': pd.Timestamp.now() - pd.Timedelta(seconds=random.randint(0, 3600*24*30)),
            'user_id': f"user_{random.randint(1, 50)}",
            'source_ip': "192.168.1." + str(random.randint(10, 200)),
            'action_type': random.choice(['LOGIN', 'QUERY_PORTFOLIO', 'TRADE_EXECUTION']),
            'data_volume_kb': random.randint(1, 2048),
            'status': 'SUCCESS'
        }
        normal_logs.append(log)
    return normal_logs

def main():
    """Main function to train and save the anomaly detection model."""
    print("--- Starting Model Training Pipeline ---")
    
    # 1. Generate Data
    logs = generate_normal_traffic()
    
    # 2. Feature Engineering
    print("Performing feature engineering...")
    feature_dfs = [feature_engineer(log) for log in logs]
    training_data = pd.concat(feature_dfs, ignore_index=True)
    
    # 3. Train Model
    print("Training IsolationForest model...")
    model = IsolationForest(
        n_estimators=100,
        max_samples='auto',
        contamination=0.02, # Expect 2% of data to be anomalies
        random_state=42
    )
    model.fit(training_data)
    print("Model training complete.")
    
    # 4. Save Model
    output_path = 'models/model.joblib'
    print(f"Saving model to {output_path}...")
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    joblib.dump(model, output_path)
    
    print("--- Model Training Pipeline Finished Successfully ---")

if __name__ == "__main__":
    main()
