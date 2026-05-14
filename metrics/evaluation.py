import time
import numpy as np
import pandas as pd

class PerformanceMetrics:
    def __init__(self):
        self.results = []
        self.start_times = {}

    def start_timer(self, request_id):
        self.start_times[request_id] = time.time()

    def end_timer(self, request_id):
        if request_id in self.start_times:
            elapsed = (time.time() - self.start_times[request_id]) * 1000 # ms
            del self.start_times[request_id]
            return elapsed
        return 0

    def record_result(self, is_attack, prediction, access_time, integrity_valid=True, confidentiality_valid=True):
        self.results.append({
            'is_attack': int(is_attack),
            'prediction': int(prediction), # 1 for Block/Deny, 0 for Allow
            'access_time': access_time,
            'integrity': 1 if integrity_valid else 0,
            'confidentiality': 1 if confidentiality_valid else 0
        })

    def calculate_metrics(self):
        if not self.results:
            return {
                'FPR': 0, 'DCR': 0, 'DIR': 0, 'Avg_NAT': 0, 'Accuracy': 0, 'Precision': 0, 'Recall': 0, 'F1': 0
            }

        df = pd.DataFrame(self.results)
        
        tp = ((df['is_attack'] == 1) & (df['prediction'] == 1)).sum()
        tn = ((df['is_attack'] == 0) & (df['prediction'] == 0)).sum()
        fp = ((df['is_attack'] == 0) & (df['prediction'] == 1)).sum()
        fn = ((df['is_attack'] == 1) & (df['prediction'] == 0)).sum()

        # Research Paper Metrics
        fpr = fp / (fp + tn) if (fp + tn) > 0 else 0
        dcr = df['confidentiality'].mean()
        dir_val = df['integrity'].mean()
        avg_nat = df['access_time'].mean()
        
        accuracy = (tp + tn) / len(df)
        precision = tp / (tp + fp) if (tp + fp) > 0 else 0
        recall = tp / (tp + fn) if (tp + fn) > 0 else 0
        f1 = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0

        return {
            'FPR': fpr,
            'DCR': dcr,
            'DIR': dir_val,
            'Avg_NAT': avg_nat,
            'Accuracy': accuracy,
            'Precision': precision,
            'Recall': recall,
            'F1': f1
        }
    
    def get_history_df(self):
        return pd.DataFrame(self.results)
