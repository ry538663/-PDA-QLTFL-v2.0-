from flask import Flask, render_template, jsonify, request
from flask_socketio import SocketIO, emit
import pandas as pd
import numpy as np
import threading
import time
import os
import logging
from datetime import datetime
from preprocessing.preprocess import IIoTPreprocessor
from fuzzy.transfer_fuzzy import TransferFuzzyEngine
from reinforcement.qlearning_agent import QLearningAgent
from profiling.device_profile import ProfilingManager
from authentication.auth_engine import AuthenticationEngine
from metrics.evaluation import PerformanceMetrics
from simulation.attack_simulator import AttackSimulator

# Configure Logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__, template_folder='dashboard/templates', static_folder='dashboard/static')
socketio = SocketIO(app, cors_allowed_origins="*")

# System Components
preprocessor = IIoTPreprocessor()
fuzzy_engine = TransferFuzzyEngine()
rl_agent = QLearningAgent()
rl_agent.load_model()
profiling_mgr = ProfilingManager()
auth_engine = AuthenticationEngine()
metrics_engine = PerformanceMetrics()
attack_sim = AttackSimulator()

X, y = None, None
current_idx = 0
simulation_active = True
attack_queued = False

# Historical Data Store (for initial page load)
historical_logs = []
historical_metrics = []
historical_rewards = []
historical_nat = []

def init_system():
    global X, y
    try:
        logger.info("Initializing system for dashboard simulation...")
        df = preprocessor.load_dataset(size='10k')
        X, y = preprocessor.preprocess(df)
        X, y = attack_sim.inject_attack(X, y, injection_rate=0.05)
    except Exception as e:
        logger.error(f"Failed to initialize system: {str(e)}")

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/metrics')
def get_metrics():
    return jsonify(metrics_engine.calculate_metrics())

@app.route('/api/logs')
def get_logs():
    return jsonify(historical_logs[-20:])

@app.route('/api/devices')
def get_devices():
    return jsonify([p.get_profile_summary() for p in profiling_mgr.devices.values()])

@app.route('/api/graphs')
def get_graphs():
    return jsonify({
        'nat': historical_nat[-50:],
        'rewards': historical_rewards[-50:],
        'accuracy': [m.get('Accuracy', 0) for m in historical_metrics[-50:]]
    })

@app.route('/api/trigger_attack', methods=['POST'])
def trigger_attack():
    global attack_queued
    attack_queued = True
    logger.info("Manual attack triggered from dashboard")
    return jsonify({"status": "Attack Injection Queued"})

def background_simulation():
    global current_idx, X, y, attack_queued
    if X is None: init_system()
    
    while simulation_active:
        try:
            if current_idx >= len(X): current_idx = 0
            
            device_id = f"device_{np.random.randint(0, 15)}"
            profile = profiling_mgr.get_device_profile(device_id)
            
            metrics_engine.start_timer(current_idx)
            
            # Simulation Logic
            fuzzy_score = fuzzy_engine.evaluate(profile.trust_score, profile.risk_score, profile.frequency)
            state = rl_agent.get_state_key(fuzzy_score, profile.risk_score)
            
            # Epsilon-greedy (use a smaller epsilon for demo if needed, but here we use the agent's)
            action_idx = rl_agent.choose_action(state)
            action_name = rl_agent.actions[action_idx]
            decision = auth_engine.get_final_decision(action_name)
            
            # Handle attack injection
            is_attack = y[current_idx]
            if attack_queued:
                is_attack = 1 # Force attack
                attack_queued = False
                logger.info(f"Injecting forced attack for {device_id}")
            
            profile.update_activity(is_valid=(not is_attack))
            
            nat = metrics_engine.end_timer(current_idx)
            pred_label = 1 if decision in ['BLOCK', 'SUSPICIOUS'] else 0
            metrics_engine.record_result(is_attack, pred_label, nat)
            
            # Real-time Broadcast
            metrics = metrics_engine.calculate_metrics()
            log_entry = {
                'device_id': device_id,
                'action': action_name,
                'decision': decision,
                'status': 'ATTACK' if is_attack else 'NORMAL',
                'trust': round(profile.trust_score, 2),
                'risk': round(profile.risk_score, 2),
                'nat': round(nat, 2),
                'timestamp': datetime.now().strftime('%H:%M:%S')
            }
            
            # Update historical data
            historical_logs.append(log_entry)
            historical_metrics.append(metrics)
            historical_nat.append({'time': log_entry['timestamp'], 'val': nat})
            
            if len(rl_agent.reward_history) > 0:
                reward_val = np.mean(rl_agent.reward_history[-10:]) if len(rl_agent.reward_history) >= 10 else rl_agent.reward_history[-1]
                historical_rewards.append({'time': log_entry['timestamp'], 'val': round(reward_val, 2)})

            # Keep history manageable
            if len(historical_logs) > 100: historical_logs.pop(0)
            if len(historical_metrics) > 100: historical_metrics.pop(0)
            if len(historical_nat) > 100: historical_nat.pop(0)
            if len(historical_rewards) > 100: historical_rewards.pop(0)

            # Emit events
            socketio.emit('new_event', log_entry)
            socketio.emit('update_dashboard_metrics', metrics)
            
            socketio.emit('rl_stats', {
                'epsilon': round(rl_agent.epsilon, 3),
                'avg_reward': historical_rewards[-1]['val'] if historical_rewards else 0
            })
            
            current_idx += 1
            time.sleep(2) # Refresh every 2 seconds for visibility
            
        except Exception as e:
            logger.error(f"Simulation error: {str(e)}")
            time.sleep(5)

if __name__ == '__main__':
    threading.Thread(target=background_simulation, daemon=True).start()
    socketio.run(app, debug=True, host='0.0.0.0', port=8080)
