import time

class DeviceProfile:
    def __init__(self, device_id):
        self.device_id = device_id
        self.auth_history = []
        self.request_timestamps = []
        self.trust_score = 0.7  # Initial trust (GT)
        self.risk_score = 0.05  # Initial risk
        self.frequency = 0      # Initial frequency
        self.last_seen = time.time()
        self.behavior_logs = []

    def update_activity(self, is_valid, packet_info=None):
        current_time = time.time()
        self.request_timestamps.append(current_time)
        self.last_seen = current_time
        
        # Calculate frequency (requests in last 60 seconds)
        recent_requests = [t for t in self.request_timestamps if current_time - t < 60]
        self.frequency = len(recent_requests)
        
        # Update scores
        if is_valid:
            self.trust_score = min(1.0, self.trust_score + 0.05)
            self.risk_score = max(0.0, self.risk_score - 0.01)
        else:
            self.trust_score = max(0.0, self.trust_score - 0.2)
            self.risk_score = min(1.0, self.risk_score + 0.1)
            
        self.auth_history.append({
            'timestamp': current_time,
            'status': 'SUCCESS' if is_valid else 'FAILED',
            'packet_info': packet_info
        })

    def get_profile_summary(self):
        return {
            'device_id': self.device_id,
            'trust_score': self.trust_score,
            'risk_score': self.risk_score,
            'request_frequency': len([t for t in self.request_timestamps if time.time() - t < 60]),
            'last_seen': self.last_seen
        }

class ProfilingManager:
    def __init__(self):
        self.devices = {}

    def get_device_profile(self, device_id):
        if device_id not in self.devices:
            self.devices[device_id] = DeviceProfile(device_id)
        return self.devices[device_id]
