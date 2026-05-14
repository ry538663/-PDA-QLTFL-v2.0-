class ZeroTrustPolicy:
    def __init__(self):
        self.min_trust_threshold = 0.4
        self.max_risk_threshold = 0.7

    def verify_access(self, profile, current_action):
        """
        Continuous verification logic.
        Even if previously allowed, current state must be within thresholds.
        """
        if profile.trust_score < self.min_trust_threshold:
            return False, "Trust score below threshold"
        
        if profile.risk_score > self.max_risk_threshold:
            return False, "Risk score above threshold"
            
        if current_action == 'BLOCK':
            return False, "Device is blocked by RL policy"
            
        return True, "Verified"
