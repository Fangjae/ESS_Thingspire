"""
ESS 실시간 모니터링 시스템
Flask 기반 웹 애플리케이션으로 실시간 ESS 상태 모니터링
"""

from flask import Flask, render_template, jsonify, request
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import json
import threading
import time
import random

app = Flask(__name__)

class ESSMonitor:
    """ESS 실시간 모니터링 클래스"""
    
    def __init__(self):
        """모니터 초기화"""
        self.ess_status = {
            'soc': 75.0,  # State of Charge (%)
            'temperature': 25.0,  # 온도 (°C)
            'voltage': 400.0,  # 전압 (V)
            'current': 0.0,  # 전류 (A)
            'power': 0.0,  # 전력 (kW)
            'health': 98.0,  # 배터리 건강도 (%)
            'charge_cycles': 1250,  # 충방전 사이클
            'status': 'standby',  # 상태 (charging, discharging, standby, error)
            'last_update': datetime.now()
        }
        
        self.operating_mode = 'auto'  # auto, manual, maintenance
        self.alarms = []
        self.historical_data = []
        
        # 시뮬레이션 데이터 생성
        self.generate_historical_data()
        
    def generate_historical_data(self):
        """과거 데이터 생성 (시뮬레이션)"""
        now = datetime.now()
        hours_ago = now - timedelta(hours=24)
        
        # 1시간 간격으로 24시간 데이터 생성
        time_points = pd.date_range(start=hours_ago, end=now, freq='1H')
        
        for i, timestamp in enumerate(time_points):
            # SoC 시뮬레이션 (70-85% 범위에서 변동)
            soc = 75 + 10 * np.sin(i * 0.1) + random.uniform(-2, 2)
            soc = max(70, min(85, soc))
            
            # 온도 시뮬레이션 (20-30°C 범위)
            temp = 25 + 5 * np.sin(i * 0.2) + random.uniform(-1, 1)
            temp = max(20, min(30, temp))
            
            # 전력 시뮬레이션 (충방전 패턴)
            if 2 <= i <= 6:  # 새벽 충전
                power = random.uniform(-20, -5)  # 충전 (음수)
                status = 'charging'
            elif 14 <= i <= 16:  # 오후 방전
                power = random.uniform(5, 30)  # 방전 (양수)
                status = 'discharging'
            else:
                power = random.uniform(-2, 2)  # 대기
                status = 'standby'
            
            self.historical_data.append({
                'timestamp': timestamp.isoformat(),
                'soc': round(soc, 1),
                'temperature': round(temp, 1),
                'power': round(power, 1),
                'status': status
            })
    
    def update_status(self):
        """ESS 상태 업데이트 (시뮬레이션)"""
        # SoC 업데이트
        soc_change = random.uniform(-0.5, 0.5)
        self.ess_status['soc'] = max(0, min(100, self.ess_status['soc'] + soc_change))
        
        # 온도 업데이트
        temp_change = random.uniform(-0.2, 0.2)
        self.ess_status['temperature'] = max(15, min(35, self.ess_status['temperature'] + temp_change))
        
        # 전력 업데이트
        if self.ess_status['status'] == 'charging':
            self.ess_status['power'] = random.uniform(-25, -5)
            self.ess_status['current'] = self.ess_status['power'] * 1000 / self.ess_status['voltage']
        elif self.ess_status['status'] == 'discharging':
            self.ess_status['power'] = random.uniform(5, 30)
            self.ess_status['current'] = self.ess_status['power'] * 1000 / self.ess_status['voltage']
        else:
            self.ess_status['power'] = random.uniform(-1, 1)
            self.ess_status['current'] = self.ess_status['power'] * 1000 / self.ess_status['voltage']
        
        # 건강도 업데이트 (매우 천천히 감소)
        health_change = random.uniform(-0.001, 0.001)
        self.ess_status['health'] = max(95, min(100, self.ess_status['health'] + health_change))
        
        # 상태 업데이트
        self.ess_status['last_update'] = datetime.now()
        
        # 알람 체크
        self.check_alarms()
        
        # 히스토리 데이터에 추가
        self.historical_data.append({
            'timestamp': datetime.now().isoformat(),
            'soc': round(self.ess_status['soc'], 1),
            'temperature': round(self.ess_status['temperature'], 1),
            'power': round(self.ess_status['power'], 1),
            'status': self.ess_status['status']
        })
        
        # 히스토리 데이터 크기 제한 (최근 100개만 유지)
        if len(self.historical_data) > 100:
            self.historical_data = self.historical_data[-100:]
    
    def check_alarms(self):
        """알람 체크"""
        current_time = datetime.now()
        
        # SoC 알람
        if self.ess_status['soc'] < 20:
            self.add_alarm('warning', f'SoC가 낮습니다: {self.ess_status["soc"]:.1f}%')
        elif self.ess_status['soc'] > 90:
            self.add_alarm('warning', f'SoC가 높습니다: {self.ess_status["soc"]:.1f}%')
        
        # 온도 알람
        if self.ess_status['temperature'] > 30:
            self.add_alarm('danger', f'온도가 높습니다: {self.ess_status["temperature"]:.1f}°C')
        elif self.ess_status['temperature'] < 15:
            self.add_alarm('warning', f'온도가 낮습니다: {self.ess_status["temperature"]:.1f}°C')
        
        # 건강도 알람
        if self.ess_status['health'] < 95:
            self.add_alarm('danger', f'배터리 건강도가 낮습니다: {self.ess_status["health"]:.1f}%')
    
    def add_alarm(self, level, message):
        """알람 추가"""
        alarm = {
            'timestamp': datetime.now().isoformat(),
            'level': level,  # info, warning, danger
            'message': message
        }
        
        # 중복 알람 방지
        if not any(a['message'] == message and 
                  (datetime.now() - datetime.fromisoformat(a['timestamp'])).seconds < 300 
                  for a in self.alarms):
            self.alarms.append(alarm)
            
            # 알람 개수 제한 (최근 50개만 유지)
            if len(self.alarms) > 50:
                self.alarms = self.alarms[-50:]
    
    def get_status(self):
        """현재 상태 반환"""
        return {
            'ess_status': self.ess_status,
            'operating_mode': self.operating_mode,
            'alarms': self.alarms[-10:],  # 최근 10개 알람만
            'historical_data': self.historical_data[-24:]  # 최근 24시간 데이터
        }
    
    def set_operating_mode(self, mode):
        """운영 모드 설정"""
        if mode in ['auto', 'manual', 'maintenance']:
            self.operating_mode = mode
            return True
        return False
    
    def manual_control(self, action):
        """수동 제어"""
        if self.operating_mode != 'manual':
            return False, "수동 모드가 아닙니다"
        
        if action == 'start_charge':
            self.ess_status['status'] = 'charging'
            return True, "충전 시작"
        elif action == 'start_discharge':
            self.ess_status['status'] = 'discharging'
            return True, "방전 시작"
        elif action == 'stop':
            self.ess_status['status'] = 'standby'
            return True, "정지"
        else:
            return False, "알 수 없는 명령"

# 전역 모니터 인스턴스
ess_monitor = ESSMonitor()

# 백그라운드 업데이트 스레드
def background_update():
    """백그라운드에서 ESS 상태 업데이트"""
    while True:
        ess_monitor.update_status()
        time.sleep(5)  # 5초마다 업데이트

# 백그라운드 스레드 시작
update_thread = threading.Thread(target=background_update, daemon=True)
update_thread.start()

@app.route('/')
def dashboard():
    """메인 대시보드"""
    return render_template('ess_monitor.html')

@app.route('/api/status')
def get_status():
    """ESS 상태 API"""
    return jsonify(ess_monitor.get_status())

@app.route('/api/control', methods=['POST'])
def control_ess():
    """ESS 제어 API"""
    data = request.get_json()
    action = data.get('action')
    mode = data.get('mode')
    
    if mode:
        success = ess_monitor.set_operating_mode(mode)
        if success:
            return jsonify({'success': True, 'message': f'운영 모드가 {mode}로 변경되었습니다'})
        else:
            return jsonify({'success': False, 'message': '잘못된 운영 모드입니다'})
    
    if action:
        success, message = ess_monitor.manual_control(action)
        return jsonify({'success': success, 'message': message})
    
    return jsonify({'success': False, 'message': '잘못된 요청입니다'})

@app.route('/api/history')
def get_history():
    """히스토리 데이터 API"""
    hours = int(request.args.get('hours', 24))
    data = ess_monitor.historical_data[-hours:]
    return jsonify(data)

if __name__ == '__main__':
    print("🔋 ESS 실시간 모니터링 시스템 시작")
    print("📊 대시보드: http://localhost:5000")
    print("🔧 API: http://localhost:5000/api/status")
    app.run(debug=True, host='0.0.0.0', port=5000)

