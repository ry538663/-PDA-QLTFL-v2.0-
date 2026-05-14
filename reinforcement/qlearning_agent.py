import numpy as np
import random
import pickle
import os
import logging

logger = logging.getLogger(__name__)

class QLearningAgent:
    def __init__(self, actions=['PT', 'GT', 'S', 'GD', 'PD'], 
                 learning_rate=0.1, 
                 discount_factor=0.9, 
                 epsilon=1.0, 
                 epsilon_decay=0.995, 
                 min_epsilon=0.01):
        self.actions = actions
        self.lr = learning_rate
        self.gamma = discount_factor
        self.epsilon = epsilon
        self.epsilon_decay = epsilon_decay
        self.min_epsilon = min_epsilon
        self.q_table = {}
        self.reward_history = []
        self.loss_history = []

    def get_state_key(self, fuzzy_score, risk_score):
        # Discretize for state space reduction (10x10 grid)
        f_state = int(np.clip(fuzzy_score * 10, 0, 9))
        r_state = int(np.clip(risk_score * 10, 0, 9))
        return (f_state, r_state)

    def choose_action(self, state):
        if state not in self.q_table:
            self.q_table[state] = np.zeros(len(self.actions))

        # Epsilon-greedy strategy
        if random.uniform(0, 1) < self.epsilon:
            return random.choice(range(len(self.actions)))
        else:
            return np.argmax(self.q_table[state])

    def learn(self, state, action, reward, next_state):
        if state not in self.q_table:
            self.q_table[state] = np.zeros(len(self.actions))
        if next_state not in self.q_table:
            self.q_table[next_state] = np.zeros(len(self.actions))

        # Q-Learning Formula: Q(s,a) = Q(s,a) + alpha * (reward + gamma * max(Q(s',a')) - Q(s,a))
        predict = self.q_table[state][action]
        target = reward + self.gamma * np.max(self.q_table[next_state])
        
        td_error = target - predict
        self.q_table[state][action] += self.lr * td_error
        
        self.reward_history.append(reward)
        self.loss_history.append(abs(td_error))

        # Epsilon decay
        if self.epsilon > self.min_epsilon:
            self.epsilon *= self.epsilon_decay

    def save_model(self, path='models/q_table.pkl'):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        data = {
            'q_table': self.q_table,
            'epsilon': self.epsilon,
            'reward_history': self.reward_history,
            'loss_history': self.loss_history
        }
        with open(path, 'wb') as f:
            pickle.dump(data, f)
        logger.info(f"Model saved to {path}")

    def load_model(self, path='models/q_table.pkl'):
        if os.path.exists(path):
            with open(path, 'rb') as f:
                data = pickle.load(f)
                self.q_table = data.get('q_table', {})
                self.epsilon = data.get('epsilon', self.epsilon)
                self.reward_history = data.get('reward_history', [])
                self.loss_history = data.get('loss_history', [])
            logger.info(f"Model loaded from {path}")
        else:
            logger.warning(f"No model found at {path}")
