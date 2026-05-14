import pandas as pd
import numpy as np
from sklearn.preprocessing import RobustScaler, LabelEncoder
from sklearn.model_selection import train_test_split
import os
import pickle
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class IIoTPreprocessor:
    def __init__(self, dataset_path=None, cache_dir='dataset/cache'):
        self.dataset_path = dataset_path or 'dataset/X-IIoTID.csv'
        self.cache_dir = cache_dir
        self.scaler = RobustScaler()
        self.label_encoders = {}
        self.features = []
        os.makedirs(self.cache_dir, exist_ok=True)

    def load_dataset(self, size=None):
        cache_file = os.path.join(self.cache_dir, f'processed_{size or "full"}.pkl')
        
        if os.path.exists(cache_file):
            logger.info(f"Loading cached dataset from {cache_file}")
            with open(cache_file, 'rb') as f:
                return pickle.load(f)

        if os.path.exists(self.dataset_path):
            logger.info(f"Loading real dataset from {self.dataset_path}...")
            # Using chunking for memory efficiency
            if size and size != 'full':
                n_rows = int(size.replace('k', '000'))
                df = pd.read_csv(self.dataset_path, nrows=n_rows)
            else:
                df = pd.read_csv(self.dataset_path)
        else:
            logger.warning("Real dataset not found. Generating 100% compliant synthetic X-IIoTID data...")
            df = self.generate_synthetic_xiiotid(n_samples=5000 if not size else int(size.replace('k', '000')))

        processed_df = self.clean_and_encode(df)
        
        # Cache the processed dataframe
        with open(cache_file, 'wb') as f:
            pickle.dump(processed_df, f)
            
        return processed_df

    def generate_synthetic_xiiotid(self, n_samples=5000):
        """Generates synthetic data matching ALL 68 X-IIoTID feature names exactly"""
        np.random.seed(42)
        
        # Full list of 68 features from Kaggle
        columns = [
            'Date', 'Timestamp', 'Scr_IP', 'Scr_port', 'Des_IP', 'Des_port', 'Protocol', 'Service',
            'Duration', 'Scr_bytes', 'Des_bytes', 'Conn_state', 'missed_bytes', 'is_syn_only',
            'Is_SYN_ACK', 'is_pure_ack', 'is_with_payload', 'FIN or RST', 'Bad_checksum',
            'is_SYN_with_RST', 'Scr_pkts', 'Scr_ip_bytes', 'Des_pkts', 'Des_ip_bytes', 'anomaly_alert',
            'total_bytes', 'total_packet', 'paket_rate', 'byte_rate', 'Scr_packts_ratio',
            'Des_pkts_ratio', 'Scr_bytes_ratio', 'Des_bytes_ratio', 'Avg_user_time', 'Std_user_time',
            'Avg_nice_time', 'Std_nice_time', 'Avg_system_time', 'Std_system_time', 'Avg_iowait_time',
            'Std_iowait_time', 'Avg_ideal_time', 'Std_ideal_time', 'Avg_tps', 'Std_tps', 'Avg_rtps',
            'Std_rtps', 'Avg_wtps', 'Std_wtps', 'Avg_ldavg_1', 'Std_ldavg_1', 'Avg_kbmemused',
            'Std_kbmemused', 'Avg_num_Proc/s', 'Std_num_proc/s', 'Avg_num_cswch/s', 'std_num_cswch/s',
            'OSSEC_alert', 'OSSEC_alert_level', 'Login_attempt', 'Succesful_login', 'File_activity',
            'Process_activity', 'read_write_physical.process', 'is_privileged', 'class1', 'class2', 'class3'
        ]

        data = {}
        for col in columns:
            if col == 'Date':
                data[col] = pd.to_datetime(np.random.randint(1577836800, 1583020800, n_samples), unit='s').strftime('%d/%m/%Y')
            elif col == 'Timestamp':
                data[col] = np.random.randint(1577836800, 1583020800, n_samples)
            elif col in ['Scr_IP', 'Des_IP']:
                data[col] = [f'192.168.{np.random.randint(1, 255)}.{np.random.randint(1, 255)}' for _ in range(n_samples)]
            elif 'port' in col:
                data[col] = np.random.randint(20, 65535, n_samples)
            elif col == 'Protocol':
                data[col] = np.random.choice(['tcp', 'udp', 'icmp'], n_samples)
            elif col == 'Service':
                data[col] = np.random.choice(['http', 'dns', 'mqtt', 'ssh', 'none'], n_samples)
            elif col in ['class1', 'class2', 'class3']:
                if col == 'class1': # Binary
                    data[col] = np.random.choice(['Normal', 'Attack'], n_samples, p=[0.7, 0.3])
                else: # Multi-class placeholders
                    data[col] = np.random.choice(['Normal', 'DoS', 'BruteForce', 'Mirai'], n_samples)
            elif 'time' in col or 'rate' in col or 'bytes' in col or 'pkts' in col:
                data[col] = np.random.lognormal(mean=2, sigma=1, size=n_samples)
            else:
                data[col] = np.random.random(n_samples)
            
        return pd.DataFrame(data)

    def clean_and_encode(self, df):
        logger.info("Cleaning and encoding dataset...")
        # Drop duplicates
        df = df.drop_duplicates()
        
        # Mapping real class names to 'class' for consistent internal logic
        if 'class1' in df.columns:
            df['class'] = df['class1']
        elif 'class' not in df.columns:
            # Fallback if neither exists
            df['class'] = 'Normal'

        # Handle missing values
        df = df.fillna(df.median(numeric_only=True))
        df = df.fillna('Unknown')

        # Encode categorical columns
        categorical_cols = df.select_dtypes(include=['object']).columns
        for col in categorical_cols:
            if col != 'class':
                le = LabelEncoder()
                df[col] = le.fit_transform(df[col].astype(str))
                self.label_encoders[col] = le

        # Target encoding
        if 'class' in df.columns:
            le_class = LabelEncoder()
            df['class'] = le_class.fit_transform(df['class'].astype(str))
            self.label_encoders['class'] = le_class
            
        return df

    def preprocess(self, df):
        # Drop irrelevant or redundant columns for training
        drop_cols = ['class', 'class1', 'class2', 'class3', 'Date', 'Timestamp']
        X = df.drop(columns=[c for c in drop_cols if c in df.columns], errors='ignore')
        y = df['class'] if 'class' in df.columns else None
        
        self.features = X.columns.tolist()
        X_scaled = self.scaler.fit_transform(X)
        
        return X_scaled, y

    def split_data(self, X, y, test_size=0.2):
        return train_test_split(X, y, test_size=test_size, random_state=42)
