import time
import json
import random
import numpy as np
from datetime import datetime
from faker import Faker
from kafka import KafkaProducer

# --- CONFIGURATION ---
KAFKA_TOPIC = 'financial_logs'
KAFKA_BOOTSTRAP_SERVERS = 'kafka:29092'

# --- INITIALIZATION ---
# Initialize Faker and KafkaProducer once at the start
fake = Faker()
try:
    producer = KafkaProducer(
        bootstrap_servers=KAFKA_BOOTSTRAP_SERVERS,
        value_serializer=lambda v: json.dumps(v).encode('utf-8')
    )
    print("PRODUCER: Kafka Producer connected successfully.")
except Exception as e:
    print(f"PRODUCER: Error connecting to Kafka: {e}")
    # Exit if we can't connect to Kafka
    exit()

# --- USER PERSONAS ---
# Defines the "normal" behavior for different roles
PERSONAS = {
    'trader': {
        'actions': {'TRADE_EXECUTION': 0.7, 'QUERY_PORTFOLIO': 0.3},
        'volume_range': (1, 50),
        'hours': (14, 22) # Simulates NYSE trading hours in BST
    },
    'analyst': {
        'actions': {'QUERY_PORTFOLIO': 0.8, 'LOGIN': 0.2},
        'volume_range': (1024, 20480), # Higher data queries
        'hours': (8, 18)
    }
}

# --- ATTACK SCENARIOS ---
def gradual_data_leak(user_id, ip):
    print(f"--- PRODUCER: SIMULATING GRADUAL DATA LEAK by {user_id} ---")
    for _ in range(10):
        # Slightly larger than normal, but not huge, queries
        log = {'timestamp': datetime.now().isoformat(), 'user_id': user_id, 'source_ip': ip,
               'action_type': 'QUERY_PORTFOLIO', 'status': 'SUCCESS',
               'data_volume_kb': random.randint(25000, 40000)}
        producer.send(KAFKA_TOPIC, log)
        time.sleep(random.uniform(1, 3))
    print("--- PRODUCER: DATA LEAK SIMULATION COMPLETE ---")

def generate_persona_log(user_id, persona_name):
    """Generates a log based on a user persona."""
    persona = PERSONAS[persona_name]
    action = np.random.choice(list(persona['actions'].keys()), p=list(persona['actions'].values()))
    return {
        'timestamp': datetime.now().isoformat(),
        'user_id': f"{persona_name}_{user_id}",
        'source_ip': fake.ipv4(),
        'action_type': action,
        'data_volume_kb': random.randint(*persona['volume_range']),
        'status': 'SUCCESS'
    }

def main():
    """Main loop to generate a mix of persona-based traffic and attack scenarios."""
    print("PRODUCER: Starting log generation...")
    while True:
        # Generate some normal traffic based on personas
        for i in range(10):
            log = generate_persona_log(i, 'trader')
            producer.send(KAFKA_TOPIC, log)
            time.sleep(0.2)
        for i in range(3):
            log = generate_persona_log(i, 'analyst')
            producer.send(KAFKA_TOPIC, log)
            time.sleep(0.5)

        # Occasionally launch an attack
        if random.random() < 0.2:
            gradual_data_leak('analyst_2', fake.ipv4_public())
            time.sleep(10)

# --- EXECUTION BLOCK ---
if __name__ == "__main__":
    main()
