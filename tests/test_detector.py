import sys
import os
from unittest.mock import MagicMock

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from detection_api.detector import ThreatDetector # Assuming you have a detector.py

def test_high_volume_alert():
    """Tests if the detector correctly identifies a high-volume data exfiltration log."""
    # 1. Setup
    detector = ThreatDetector()
    mock_producer = MagicMock() # Mock the Kafka producer so we don't actually send a message

    # 2. Create a highly anomalous log
    anomalous_log = {
        'timestamp': '2025-09-08T03:15:00', # Off-hours
        'user_id': 'test_user',
        'source_ip': '1.2.3.4',
        'action_type': 'DB_BACKUP', # Sensitive action
        'data_volume_kb': 500000, # Extremely high volume
        'status': 'SUCCESS'
    }

    # 3. Action
    detector.analyze(anomalous_log, mock_producer)
    
    # 4. Assert
    # Check if the producer's 'send' method was called, meaning an alert was generated
    mock_producer.send.assert_called() 
    
    # Check the content of the alert
    # call_args[0] is the topic, call_args[1] is the message
    sent_alert = mock_producer.send.call_args[0][1]
    
    assert sent_alert['risk_score'] > 0.7
    assert "high data volume" in sent_alert.get('explanation', '')
