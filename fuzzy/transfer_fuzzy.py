import numpy as np
import skfuzzy as fuzz
from skfuzzy import control as ctrl

class TransferFuzzyEngine:
    def __init__(self):
        # Define Antecedents (Inputs)
        self.trust_score = ctrl.Antecedent(np.arange(0, 1.1, 0.1), 'trust_score')
        self.risk_score = ctrl.Antecedent(np.arange(0, 1.1, 0.1), 'risk_score')
        self.frequency = ctrl.Antecedent(np.arange(0, 101, 1), 'frequency')

        # Define Consequent (Output)
        self.decision = ctrl.Consequent(np.arange(0, 1.1, 0.1), 'decision')

        # Membership functions for trust_score
        self.trust_score['PD'] = fuzz.trapmf(self.trust_score.universe, [0, 0, 0.1, 0.3])
        self.trust_score['GD'] = fuzz.trimf(self.trust_score.universe, [0.2, 0.4, 0.6])
        self.trust_score['S'] = fuzz.trimf(self.trust_score.universe, [0.5, 0.7, 0.9])
        self.trust_score['GT'] = fuzz.trimf(self.trust_score.universe, [0.7, 0.85, 1.0])
        self.trust_score['PT'] = fuzz.trapmf(self.trust_score.universe, [0.8, 0.9, 1.0, 1.0])

        # Membership functions for risk_score (Inverse of trust)
        self.risk_score['Low'] = fuzz.trapmf(self.risk_score.universe, [0, 0, 0.2, 0.4])
        self.risk_score['Medium'] = fuzz.trimf(self.risk_score.universe, [0.3, 0.5, 0.7])
        self.risk_score['High'] = fuzz.trapmf(self.risk_score.universe, [0.6, 0.8, 1.0, 1.0])

        # Membership functions for decision
        self.decision['PD'] = fuzz.trimf(self.decision.universe, [0, 0, 0.2])
        self.decision['GD'] = fuzz.trimf(self.decision.universe, [0.1, 0.3, 0.5])
        self.decision['S'] = fuzz.trimf(self.decision.universe, [0.4, 0.6, 0.8])
        self.decision['GT'] = fuzz.trimf(self.decision.universe, [0.7, 0.85, 1.0])
        self.decision['PT'] = fuzz.trimf(self.decision.universe, [0.9, 1.0, 1.0])

        # Fuzzy Rules
        rule1 = ctrl.Rule(self.trust_score['PT'] & self.risk_score['Low'], self.decision['PT'])
        rule2 = ctrl.Rule(self.trust_score['GT'] & self.risk_score['Low'], self.decision['GT'])
        rule3 = ctrl.Rule(self.trust_score['S'] | self.risk_score['Medium'], self.decision['S'])
        rule4 = ctrl.Rule(self.trust_score['GD'] | self.risk_score['High'], self.decision['GD'])
        rule5 = ctrl.Rule(self.trust_score['PD'] & self.risk_score['High'], self.decision['PD'])

        # Control System
        self.decision_ctrl = ctrl.ControlSystem([rule1, rule2, rule3, rule4, rule5])
        self.decision_sim = ctrl.ControlSystemSimulation(self.decision_ctrl)

    def evaluate(self, trust_val, risk_val, freq_val):
        try:
            self.decision_sim.input['trust_score'] = trust_val
            self.decision_sim.input['risk_score'] = risk_val
            self.decision_sim.input['frequency'] = min(freq_val, 100)
            
            self.decision_sim.compute()
            return self.decision_sim.output['decision']
        except:
            # Default to GD if calculation fails
            return 0.3

    def get_category(self, score):
        if score >= 0.9: return 'PT'
        if score >= 0.7: return 'GT'
        if score >= 0.5: return 'S'
        if score >= 0.3: return 'GD'
        return 'PD'

if __name__ == "__main__":
    engine = TransferFuzzyEngine()
    res = engine.evaluate(0.9, 0.1, 10)
    print(f"Fuzzy Decision Score: {res:.2f} ({engine.get_category(res)})")
