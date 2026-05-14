import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import logging
from preprocessing.preprocess import IIoTPreprocessor
from fuzzy.transfer_fuzzy import TransferFuzzyEngine
from reinforcement.qlearning_agent import QLearningAgent
from reinforcement.rewards import RewardEngine
from profiling.device_profile import ProfilingManager
from authentication.auth_engine import AuthenticationEngine
from policy.zero_trust_policy import ZeroTrustPolicy
from metrics.evaluation import PerformanceMetrics
from security.hashing import MPCHashing
from security.encryption import SPNEncryption
from simulation.attack_simulator import AttackSimulator
from results.report_gen import ReportGenerator

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def train_system(epochs=5000, dataset_size='10k'):
    logger.info(f"Starting Final Phase PDA-QLTFL Training (Size: {dataset_size})...")
    
    # Initialize components
    preprocessor = IIoTPreprocessor()
    df = preprocessor.load_dataset(size=dataset_size)
    X, y = preprocessor.preprocess(df)
    
    # Attack simulation integration
    simulator = AttackSimulator()
    X, y = simulator.inject_attack(X, y, injection_rate=0.15)
    
    fuzzy_engine = TransferFuzzyEngine()
    rl_agent = QLearningAgent(epsilon=1.0, epsilon_decay=0.998) # Slower decay for better exploration
    reward_engine = RewardEngine()
    profiling_mgr = ProfilingManager()
    auth_engine = AuthenticationEngine()
    zt_policy = ZeroTrustPolicy()
    metrics_engine = PerformanceMetrics()
    hashing = MPCHashing()
    encryption = SPNEncryption()
    report_gen = ReportGenerator()
    
    auth_logs = []
    trust_history = []
    
    # Training Loop
    for i in range(min(epochs, len(X))):
        device_id = f"device_{i % 15}" # Simulate 15 devices
        profile = profiling_mgr.get_device_profile(device_id)
        
        metrics_engine.start_timer(i)
        
        # Security Layer
        data_sample = str(X[i][:10].tolist()) # Sample 10 features for hashing
        hashing.generate_hash(data_sample)
        encryption.encrypt_data(data_sample)
        
        # Trust Evaluation
        fuzzy_score = fuzzy_engine.evaluate(profile.trust_score, profile.risk_score, profile.frequency)
        
        # RL Decision
        state = rl_agent.get_state_key(fuzzy_score, profile.risk_score)
        action_idx = rl_agent.choose_action(state)
        action_name = rl_agent.actions[action_idx]
        
        # Authentication
        decision = auth_engine.get_final_decision(action_name)
        
        # ZT Policy
        is_verified, msg = zt_policy.verify_access(profile, action_name)
        
        # Feedback & Learning
        is_attack = y[i]
        reward = reward_engine.calculate_reward(action_name, is_attack, fuzzy_score)
        
        profile.update_activity(is_valid=(not is_attack))
        
        new_fuzzy_score = fuzzy_engine.evaluate(profile.trust_score, profile.risk_score, profile.frequency)
        next_state = rl_agent.get_state_key(new_fuzzy_score, profile.risk_score)
        
        rl_agent.learn(state, action_idx, reward, next_state)
        
        nat = metrics_engine.end_timer(i)
        pred_label = 1 if decision in ['BLOCK', 'SUSPICIOUS'] else 0
        metrics_engine.record_result(is_attack, pred_label, nat)
        
        # Logging
        auth_logs.append({
            'sample': i, 'device': device_id, 'action': action_name, 
            'decision': decision, 'is_attack': is_attack, 'reward': reward
        })
        trust_history.append({'sample': i, 'trust': profile.trust_score, 'risk': profile.risk_score})

        if i % 200 == 0:
            logger.info(f"Progress: {i}/{epochs} | Epsilon: {rl_agent.epsilon:.3f} | Reward: {reward:.2f}")

    # Save outputs
    rl_agent.save_model()
    final_metrics = metrics_engine.calculate_metrics()
    report_gen.save_logs(auth_logs, trust_history, rl_agent.reward_history, [])
    report_gen.generate_summary(final_metrics)
    
    generate_research_graphs(metrics_engine, rl_agent, trust_history)
    
    logger.info("Training and Validation Complete.")
    return final_metrics

def generate_research_graphs(metrics_engine, rl_agent, trust_history):
    os.makedirs('graphs', exist_ok=True)
    sns.set_theme(style="darkgrid")
    df_res = metrics_engine.get_history_df()
    
    # 1. Sample Device vs FPR (Rolling)
    plt.figure(figsize=(10, 6))
    df_res['fpr'] = ((df_res['is_attack'] == 0) & (df_res['prediction'] == 1)).astype(int)
    sns.lineplot(data=df_res['fpr'].rolling(100).mean(), color='red')
    plt.title('Sample Device vs False Positive Rate (FPR)', fontsize=14)
    plt.xlabel('Sample Count', fontsize=12)
    plt.ylabel('FPR', fontsize=12)
    plt.savefig('graphs/fpr_comparison.png', dpi=300)
    plt.close()

    # 2. RL Reward Evolution
    plt.figure(figsize=(10, 6))
    sns.lineplot(data=pd.Series(rl_agent.reward_history).rolling(100).mean(), color='green')
    plt.title('RL Reward Convergence Evolution', fontsize=14)
    plt.xlabel('Iteration', fontsize=12)
    plt.ylabel('Cumulative Reward (Rolling Avg)', fontsize=12)
    plt.savefig('graphs/reward_evolution.png', dpi=300)
    plt.close()

    # 3. Trust Score Distribution
    df_trust = pd.DataFrame(trust_history)
    plt.figure(figsize=(10, 6))
    sns.histplot(df_trust['trust'], bins=20, kde=True, color='blue')
    plt.title('Device Trust Score Distribution', fontsize=14)
    plt.xlabel('Trust Score', fontsize=12)
    plt.savefig('graphs/trust_distribution.png', dpi=300)
    plt.close()

    # 4. Network Access Time
    plt.figure(figsize=(10, 6))
    sns.lineplot(data=df_res['access_time'].rolling(100).mean(), color='orange')
    plt.title('Sample Device vs Network Access Time (NAT)', fontsize=14)
    plt.xlabel('Sample Count', fontsize=12)
    plt.ylabel('NAT (ms)', fontsize=12)
    plt.savefig('graphs/nat_performance.png', dpi=300)
    plt.close()

    # 5. Confidentiality & Integrity
    plt.figure(figsize=(10, 6))
    plt.plot(df_res['confidentiality'].rolling(100).mean(), label='Confidentiality Rate', color='cyan')
    plt.plot(df_res['integrity'].rolling(100).mean(), label='Integrity Rate', color='magenta', linestyle='--')
    plt.title('Data Security Rates (Confidentiality & Integrity)', fontsize=14)
    plt.legend()
    plt.savefig('graphs/security_metrics.png', dpi=300)
    plt.close()

if __name__ == "__main__":
    train_system(epochs=5000, dataset_size='10k')
