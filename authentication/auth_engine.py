class AuthenticationEngine:
    def __init__(self):
        # Maps RL Actions to System Decisions
        self.decision_map = {
            'PT': 'ALLOW',
            'GT': 'ALLOW',
            'S': 'REAUTHENTICATE',
            'GD': 'SUSPICIOUS',
            'PD': 'BLOCK'
        }

    def get_final_decision(self, rl_action):
        return self.decision_map.get(rl_action, 'DENY')

    def validate_request(self, packet_data, profile):
        """
        Simulates additional validation logic (e.g. signature check)
        """
        # In a real system, we would check cryptographic signatures here
        # For prototype, we check if risk score is too high
        if profile.risk_score > 0.8:
            return False, "High Risk Score"
        return True, "Valid"
