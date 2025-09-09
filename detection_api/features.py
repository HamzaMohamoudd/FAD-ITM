import pandas as pd

# This mapping provides a consistent, robust way to encode action types.
ACTION_MAPPING = {
    'LOGIN': 1,
    'QUERY_PORTFOLIO': 2,
    'TRADE_EXECUTION': 3,
    'QUERY_SENSITIVE_FILES': 4,
    'DB_BACKUP': 5
}

def feature_engineer(log: dict) -> pd.DataFrame:
    """
    Converts a raw log entry (dictionary) into a feature vector (DataFrame)
    for the machine learning model.
    """
    timestamp = pd.to_datetime(log['timestamp'])
    
    features = {
        'hour': timestamp.hour,
        'day_of_week': timestamp.dayofweek,
        'data_volume_kb': log.get('data_volume_kb', 0),
        'action_type_encoded': ACTION_MAPPING.get(log.get('action_type'), 0) # Use 0 for unknown actions
    }
    
    return pd.DataFrame([features])
