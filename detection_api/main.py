import json
import threading
import pandas as pd
from kafka import KafkaConsumer, KafkaProducer
from sklearn.ensemble import IsolationForest
from collections import defaultdict
import numpy as np
import joblib # Used for saving/loading models
import os
from datetime import datetime, timedelta

# --- Configuration ---
INPUT_KAFKA_TOPIC = 'financial_logs'
OUTPUT_KAFKA_TOPIC = 'alerts'
KAFKA_BOOTSTRAP_SERVERS = 'kafka:29092'
MODEL_PATH = 'model.joblib'

# --- Action Type Encoding Map (more robust than hash) ---
ACTION_MAPPING = {
    'LOGIN': 1, 'QUERY_PORTFOLIO': 2, 'TRADE_EXECUTION': 3,
    'QUERY_SENSITIVE_FILES': 4, 'DB_BACKUP': 5
}

class ThreatDetector:
    """A class to encapsulate the detection logic and state."""
    
    def __init__(self):
        self.model = self._load_model()
        # State tracks activity within a rolling time window (e.g., last 10 mins)
        self.user_profiles = defaultdict(lambda: {'events': []})
        print("ThreatDetector initialized.")

    def _load_model(self):
        """Loads a pre-trained model or creates a new one if it doesn't exist."""
        if os.path.exists(MODEL_PATH):
            print(f"Loading pre-trained model from {MODEL_PATH}")
            return joblib.load(MODEL_PATH)
        else:
            print("No pre-trained model found. Creating and fitting a new one.")
            # Fit on representative 'normal' data
            normal_data = pd.DataFrame({
                'hour': np.random.randint(9, 18, 1000), # Business hours
                'day_of_week': np.random.randint(0, 5, 1000), # Weekdays
                'data_volume_kb': np.random.randint(1, 1024, 1000),
                'action_type_encoded': np.random.randint(1, 4, 1000)
            })
            model = IsolationForest(contamination=0.02, random_state=42)
            model.fit(normal_data)
            joblib.dump(model, MODEL_PATH)
            return model

    def _feature_engineer(self, log):
        """Converts raw log into a feature vector."""
        timestamp = pd.to_datetime(log['timestamp'])
        features = {
            'hour': timestamp.hour,
            'day_of_week': timestamp.dayofweek,
            'data_volume_kb': log.get('data_volume_kb', 0),
            'action_type_encoded': ACTION_MAPPING.get(log.get('action_type'), 0)
        }
        return pd.DataFrame([features])

    def _update_and_check_state(self, log):
        """Updates user profile and checks for stateful anomalies."""
        user_id = log.get('user_id')
        if not user_id:
            return None

        profile = self.user_profiles[user_id]
        now = datetime.fromisoformat(log['timestamp'])
        
        # Prune old events (keep only last 10 minutes)
        profile['events'] = [e for e in profile['events'] if now - e['time'] < timedelta(minutes=10)]
        profile['events'].append({'time': now, 'log': log})

        # Stateful Rule: Check for brute-force attack (e.g., >5 failed logins in 2 mins)
        failed_logins = [
            e for e in profile['events'] 
            if e['log']['action_type'] == 'LOGIN' and e['log']['status'] == 'FAILURE'
            and now - e['time'] < timedelta(minutes=2)
        ]
        if len(failed_logins) > 5:
            return {
                'reason': f"Stateful: Brute-force attempt detected ({len(failed_logins)} failures in 2 mins)",
                'risk_score': 0.9
            }
        return None

    def analyze(self, log, producer):
        """Main analysis pipeline for a single log entry."""
        alerts = []
        features_df = self._feature_engineer(log)

        # 1. ML Model Scoring
        score = self.model.decision_function(features_df)
        if score[0] < -0.15: # Stricter threshold
            # Simulate XAI: Explain which features were anomalous
            explanation = self._explain_anomaly(features_df.iloc[0])
            alerts.append({
                'log': log, 'reason': f"ML Anomaly (Score: {score[0]:.2f})",
                'explanation': explanation, 'risk_score': 0.8
            })

        # 2. Stateful Analysis
        stateful_alert = self._update_and_check_state(log)
        if stateful_alert:
            stateful_alert['log'] = log
            stateful_alert['explanation'] = "Behavioral pattern deviation."
            alerts.append(stateful_alert)
        
        # Send alerts to Kafka
        for alert in alerts:
            producer.send(OUTPUT_KAFKA_TOPIC, alert)
            print(f"ALERT: {alert['reason']} for user {log.get('user_id')}")
            
    def _explain_anomaly(self, features):
        """Simulates an XAI tool like SHAP or LIME."""
        explanation_parts = []
        if not (9 <= features['hour'] < 18):
            explanation_parts.append(f"unusual hour ({features['hour']})")
        if features['data_volume_kb'] > 50000:
            explanation_parts.append(f"high data volume ({features['data_volume_kb']} KB)")
        if features['action_type_encoded'] > 3:
             explanation_parts.append("sensitive action type")
        
        if not explanation_parts: return "Complex multivariate anomaly."
        return "Anomaly driven by: " + ", ".join(explanation_parts) + "."

def main():
    consumer, producer = KafkaConsumer(...), KafkaProducer(...) # Simplified for brevity
    detector = ThreatDetector()
    for message in consumer:
        threading.Thread(target=detector.analyze, args=(message.value, producer)).start()

# Main execution block with proper Kafka connection handling
if __name__ == "__main__":
    # Ensure Dockerfile is updated to install 'joblib'
    print("Starting Detection API...")
    # The rest of the Kafka connection logic would go here
    # This is a conceptual representation. The previous full script can be adapted.
