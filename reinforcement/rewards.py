class RewardEngine:
    def __init__(self):
        # Action value mapping (0.0 to 1.0)
        self.trust_map = {
            'PT': 1.0,
            'GT': 0.8,
            'S': 0.5, # Reduced from 0.6 to separate from GT
            'GD': 0.3, # Reduced from 0.4
            'PD': 0.1  # Reduced from 0.2
        }

    def calculate_reward(self, action_name, is_attack, fuzzy_score):
        """
        Calculates a research-grade reward based on decision accuracy and trust alignment.
        """
        action_val = self.trust_map.get(action_name, 0.0)
        
        # Internal Consistency Reward: How well does the action match the fuzzy trust?
        consistency = 1.0 - abs(action_val - fuzzy_score)
        
        # External Accuracy Reward: Did we correctly identify an attack?
        accuracy_reward = 0
        if is_attack:
            if action_name in ['PD', 'GD', 'S']: # S is acceptable for an attack as a warning
                accuracy_reward = 5.0 * consistency 
            else:
                # Failed to block attack (High Penalty)
                accuracy_reward = -15.0 
        else:
            if action_name in ['PT', 'GT']: # Only PT and GT are truly correct for normal traffic
                accuracy_reward = 5.0 * consistency # Increased from 2.0
            elif action_name == 'S':
                # Neutral reward for suspicious but normal traffic
                accuracy_reward = 0.5
            else:
                # False Positive (Blocking normal traffic)
                accuracy_reward = -5.0 # Increased penalty from -3.0

        # Total Reward = Consistency + Accuracy
        return consistency + accuracy_reward
