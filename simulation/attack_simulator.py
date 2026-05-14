import numpy as np
import random

class AttackSimulator:
    def __init__(self):
        self.attack_types = ['Brute Force', 'DoS', 'MQTT Anomaly', 'Fake Auth', 'Data Tampering']

    def generate_malicious_packet(self):
        """Generates features for a malicious request"""
        attack_type = random.choice(self.attack_types)
        
        # Simulating anomaly features
        if attack_type == 'DoS':
            return {
                'type': attack_type,
                'Duration': 0.001,
                'Packet_Rate': 5000.0, # High rate
                'Byte_Rate': 1000000.0,
                'Packet_Count': 10000
            }
        elif attack_type == 'Brute Force':
            return {
                'type': attack_type,
                'Duration': 0.1,
                'Packet_Rate': 100.0,
                'Byte_Rate': 5000.0,
                'Packet_Count': 50
            }
        else:
            return {
                'type': attack_type,
                'Duration': random.uniform(0.1, 5.0),
                'Packet_Rate': random.uniform(10, 50),
                'Byte_Rate': random.uniform(1000, 5000),
                'Packet_Count': random.randint(1, 100)
            }

    def inject_attack(self, dataset_X, dataset_y, injection_rate=0.1):
        """Modifies a portion of the dataset to represent specific attacks"""
        n_inject = int(len(dataset_X) * injection_rate)
        indices = random.sample(range(len(dataset_X)), n_inject)
        
        X_modified = dataset_X.copy()
        y_modified = dataset_y.copy()
        
        for idx in indices:
            # Simulate high frequency/high risk features
            # Assuming first few columns are Duration, Packet_Rate, Byte_Rate based on preprocessor
            X_modified[idx, 0] = random.uniform(0, 0.1) # Short duration
            X_modified[idx, 1] = random.uniform(5.0, 10.0) # High scaled rate
            y_modified[idx] = 1 # Mark as attack
            
        return X_modified, y_modified
