import joblib
import os
import pandas as pd
from collections import defaultdict
from datetime import datetime, timedelta

# Import the feature engineering function from the local module
from features import feature_engineer

class ThreatDetector:
    """
    A class to encapsulate the detection logic, model, and state management.
    """
    
    def __init__(self, model_path: str):
        self.model = self._load_model(model_path)
        # State tracks events within a rolling 10-minute window for each user
        self.user_profiles = defaultdict(lambda: {'events': []})
        print("ThreatDetector initialized successfully.")

    def _load_model(self, model_path: str):
        """Loads the pre-trained model from the specified path."""
        try:
            print(f"Loading pre-trained model from {model_path}...")
            return joblib.load(model_path)
        except FileNotFoundError:
            print(f"Error: Model file not found at {model_path}. Make sure you have run train.py.")
            return None

    def _update_and_check_state(self, log: dict) -> dict or None:
        """Updates a user's profile with the new event and checks for stateful anomalies."""
        user_id = log.get('user_id')
        if not user_id:
            return None

        profile = self.user_profiles[user_id]
        now = datetime.fromisoformat(log['timestamp'])
        
        # Prune old events to maintain a rolling 10-minute window
        profile['events'] = [e for e in profile['events'] if now - e['time'] < timedelta(minutes=10)]
        profile['events'].append({'time': now, 'log': log})

        # Stateful Rule: Check for brute-force attack (e.g., >5 failed logins in 2 mins)
        failed_logins = [
            e for e in profile['events'] 
            if e['log'].get('action_type') == 'LOGIN' and e['log'].get('status') == 'FAILURE'
            and now - e['time'] < timedelta(minutes=2)
        ]
        if len(failed_logins) > 5:
            return {
                'reason': f"Stateful: Brute-force attempt detected ({len(failed_logins)} failures in 2 mins)",
                'risk_score': 0.9
            }
        return None

    def analyze(self, log: dict, producer):
        """Main analysis pipeline for a single log entry."""
        if not self.model:
            print("Cannot analyze log: Model is not loaded.")
            return
            
        alerts = []
        features_df = feature_engineer(log)

        # 1. ML Model Scoring
        score = self.model.decision_function(features_df)
        if score[0] < -0.15: # Anomaly threshold
            explanation = self._explain_anomaly(features_df.iloc[0])
            alerts.append({
                'log': log, 'reason': f"ML Anomaly (Score: {score[0]:.2f})",
                'explanation': explanation, 'risk_score': 0.8
            })

        # 2. Stateful Analysis
        stateful_alert = self._update_and_check_state(log)
        if stateful_alert:
            stateful_alert['log'] = log
            stateful_alert['explanation'] = "Behavioral pattern deviation based on recent activity."
            alerts.append(stateful_alert)
        
        # Send any generated alerts to the Kafka producer
        for alert in alerts:
            producer.send(alert) # The main.py will handle the topic and serialization
            print(f"ALERT DETECTED: {alert['reason']} for user {log.get('user_id')}")
            
    def _explain_anomaly(self, features: pd.Series) -> str:
        """Simulates an XAI tool to generate a human-readable explanation."""
        explanation_parts = []
        if not (9 <= features['hour'] < 18):
            explanation_parts.append(f"unusual hour ({features['hour']})")
        if features['data_volume_kb'] > 50000:
            explanation_parts.append(f"high data volume ({features['data_volume_kb']} KB)")
        if features['action_type_encoded'] > 3:
             explanation_parts.append("a sensitive action type")
        
        if not explanation_parts: return "A complex combination of factors."
        return "Anomaly driven by: " + ", ".join(explanation_parts) + "."
