import pandas as pd
import sys
import os
# Add the project root to the Python path to allow for module imports
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from detection_api.features import feature_engineer

def test_feature_engineer_output():
    """Tests if the feature_engineer function produces the correct output format and values."""
    log = {
        'timestamp': '2025-09-08T14:30:00',
        'action_type': 'LOGIN',
        'data_volume_kb': 100
    }
    
    features = feature_engineer(log)
    
    assert isinstance(features, pd.DataFrame)
    assert features.shape == (1, 4) # 1 row, 4 features
    assert 'hour' in features.columns
    assert 'action_type_encoded' in features.columns
    assert features['hour'].iloc[0] == 14
    assert features['action_type_encoded'].iloc[0] == 1 # Based on ACTION_MAPPING
