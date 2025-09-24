import pandas as pd
import numpy as np
import json
import os
import math
from scipy import interpolate
from scipy.optimize import curve_fit

class BatterySOHPredictor:
    """배터리 SOH 예측 클래스 (8회 사이클 데이터 기반)"""
    
    def __init__(self):
        # 배터리 스펙
        self.battery_specs = {
            'nominal_capacity_mah': 5000,  # 공칭 용량
            'min_capacity_mah': 4800,      # 최소 용량
            'nominal_voltage_v': 3.65,     # 공칭 전압
            'max_charge_voltage_v': 4.2,   # 최대 충전 전압
            'discharge_cutoff_v': 2.5,     # 방전 차단 전압
            'max_charge_current_a': 10,    # 최대 충전 전류
            'continuous_discharge_a': 25,  # 연속 방전 전류
            'peak_discharge_a': 45,        # 순간 최대 방전 전류
            'energy_density_wh_kg': 260,   # 에너지 밀도 (무게 기준)
            'energy_density_wh_l': 742,    # 에너지 밀도 (부피 기준)
            'weight_g': 71,                # 무게
            'diameter_mm': 21.2,           # 직경
            'length_mm': 70.6,             # 길이
            'internal_resistance_mohm': 14, # 내부 저항
            'charge_temp_range': (-10, 60), # 충전 온도 범위
            'discharge_temp_range': (-20, 80), # 방전 온도 범위
            'cycle_life': 1500,            # 사이클 수명
            'price_krw': 6000              # 평균 가격
        }
        
        # 20도 1C 충방전 조건
        self.operating_conditions = {
            'temperature': 20,  # 20도
            'charge_rate': 1.0,  # 1C 충전
            'discharge_rate': 1.0  # 1C 방전
        }
        
    def load_8_cycle_data(self):
        """8회 사이클 데이터 로드 (실제 데이터 또는 시뮬레이션)"""
        # 실제 데이터가 있다면 로드, 없다면 시뮬레이션 데이터 생성
        try:
            # 실제 데이터 파일 경로 확인
            data_file = r"C:\Users\thingspire\Desktop\박창재\Cursor AI\ESS\배터리 자료\2C 충방전_수정본.csv"
            if os.path.exists(data_file):
                df = pd.read_csv(data_file, encoding='cp949')
                print("✅ 실제 데이터 로드 성공")
                return self.process_real_data(df)
            else:
                print("⚠️ 실제 데이터 없음, 시뮬레이션 데이터 생성")
                return self.generate_simulation_data()
        except Exception as e:
            print(f"❌ 데이터 로드 실패: {e}")
            print("📊 시뮬레이션 데이터 생성")
            return self.generate_simulation_data()
    
    def process_real_data(self, df):
        """실제 데이터 처리"""
        # 8회 사이클 데이터 추출 (실제 데이터 구조에 맞게 수정 필요)
        cycle_data = []
        
        if 'CurCycle' in df.columns:
            cycles = sorted(df['CurCycle'].unique())[:8]  # 처음 8개 사이클
            
            for cycle_num in cycles:
                cycle_df = df[df['CurCycle'] == cycle_num]
                
                if 'Dischar. Cap.(mAh)' in cycle_df.columns:
                    discharge_capacity = cycle_df['Dischar. Cap.(mAh)'].max()
                else:
                    discharge_capacity = 5000  # 기본값
                
                if 'Voltage(V)' in cycle_df.columns:
                    avg_voltage = cycle_df['Voltage(V)'].mean()
                else:
                    avg_voltage = 3.65  # 기본값
                
                cycle_data.append({
                    'cycle': cycle_num,
                    'discharge_capacity_mah': discharge_capacity,
                    'avg_voltage_v': avg_voltage,
                    'capacity_retention_percent': (discharge_capacity / 5000) * 100
                })
        
        return cycle_data
    
    def generate_simulation_data(self):
        """8회 사이클 시뮬레이션 데이터 생성 (20도 1C 조건)"""
        # 20도 1C 조건에서의 일반적인 배터리 성능 곡선
        cycles = [1, 2, 3, 4, 5, 6, 7, 8]
        
        # 초기 용량 (약간의 변동 포함)
        initial_capacity = 5000
        
        cycle_data = []
        for i, cycle in enumerate(cycles):
            # 20도 1C 조건에서의 일반적인 열화 패턴
            # 초기에는 빠른 열화, 이후 안정화
            if cycle == 1:
                capacity_retention = 100.0
            elif cycle <= 3:
                # 초기 빠른 열화 (SEI 형성 등)
                capacity_retention = 100.0 - (cycle - 1) * 0.5
            else:
                # 점진적 열화
                capacity_retention = 98.5 - (cycle - 3) * 0.2
            
            discharge_capacity = initial_capacity * (capacity_retention / 100)
            
            # 전압도 약간 감소
            avg_voltage = 3.65 - (cycle - 1) * 0.01
            
            cycle_data.append({
                'cycle': cycle,
                'discharge_capacity_mah': discharge_capacity,
                'avg_voltage_v': avg_voltage,
                'capacity_retention_percent': capacity_retention
            })
        
        return cycle_data
    
    def fit_degradation_model(self, cycle_data):
        """열화 모델 피팅 (지수 감소 모델)"""
        cycles = [d['cycle'] for d in cycle_data]
        capacity_retention = [d['capacity_retention_percent'] for d in cycle_data]
        
        # 지수 감소 모델: y = a * exp(-b * x) + c
        def exponential_decay(x, a, b, c):
            return a * np.exp(-b * x) + c
        
        try:
            # 초기 추정값
            p0 = [2, 0.001, 95]  # a, b, c
            
            # 곡선 피팅
            popt, pcov = curve_fit(exponential_decay, cycles, capacity_retention, p0=p0)
            
            # 피팅된 파라미터
            a, b, c = popt
            
            print(f"📊 피팅된 모델 파라미터:")
            print(f"   a = {a:.4f}")
            print(f"   b = {b:.6f}")
            print(f"   c = {c:.2f}")
            
            return popt, exponential_decay
            
        except Exception as e:
            print(f"❌ 모델 피팅 실패: {e}")
            # 기본 모델 사용
            def default_model(x):
                return 100 * np.exp(-0.0001 * x)
            return [0.0001], default_model
    
    def predict_1500_cycles(self, model_params, model_func):
        """1500 사이클까지 예측"""
        cycles = list(range(1, 1501, 10))  # 10 사이클 간격으로 예측
        
        predictions = []
        
        for cycle in cycles:
            if len(model_params) == 3:
                # 피팅된 모델 사용
                capacity_retention = model_func(cycle, *model_params)
            else:
                # 기본 모델 사용
                capacity_retention = model_func(cycle)
            
            # 0% 이하로 내려가지 않도록 제한
            capacity_retention = max(capacity_retention, 0)
            
            # 용량 계산
            discharge_capacity = self.battery_specs['nominal_capacity_mah'] * (capacity_retention / 100)
            
            # 전압 예측 (용량과 연관)
            voltage_factor = capacity_retention / 100
            avg_voltage = 3.65 * voltage_factor + 2.5 * (1 - voltage_factor)
            
            # 가격 계산
            price = self.calculate_price_by_soh(capacity_retention)
            
            predictions.append({
                'cycle': cycle,
                'capacity_retention_percent': capacity_retention,
                'discharge_capacity_mah': discharge_capacity,
                'avg_voltage_v': avg_voltage,
                'price_krw': price,
                'soh_percent': capacity_retention
            })
        
        return predictions
    
    def calculate_price_by_soh(self, soh):
        """SOH에 따른 가격 계산"""
        if soh >= 80:
            return self.battery_specs['price_krw']
        elif soh >= 60:
            return self.battery_specs['price_krw'] * 0.7
        elif soh >= 40:
            return self.battery_specs['price_krw'] * 0.4
        else:
            return self.battery_specs['price_krw'] * 0.1
    
    def analyze_key_milestones(self, predictions):
        """주요 마일스톤 분석"""
        milestones = {}
        
        # 80% SOH 달성 시점
        for pred in predictions:
            if pred['soh_percent'] <= 80:
                milestones['soh_80_cycle'] = pred['cycle']
                break
        
        # 60% SOH 달성 시점
        for pred in predictions:
            if pred['soh_percent'] <= 60:
                milestones['soh_60_cycle'] = pred['cycle']
                break
        
        # 50% SOH 달성 시점
        for pred in predictions:
            if pred['soh_percent'] <= 50:
                milestones['soh_50_cycle'] = pred['cycle']
                break
        
        # 1000 사이클 시점
        for pred in predictions:
            if pred['cycle'] >= 1000:
                milestones['cycle_1000'] = pred
                break
        
        # 1500 사이클 시점 (최종)
        milestones['cycle_1500'] = predictions[-1]
        
        return milestones

def create_prediction_dashboard(cycle_data, predictions, milestones, battery_specs, operating_conditions):
    """예측 대시보드 생성"""
    
    html_content = f"""
<!DOCTYPE html>
<html lang="ko">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>배터리 SOH 예측 대시보드 (20°C 1C 충방전)</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }}
        
        .container {{
            max-width: 1800px;
            margin: 0 auto;
            background: rgba(255, 255, 255, 0.95);
            border-radius: 20px;
            box-shadow: 0 20px 40px rgba(0, 0, 0, 0.1);
            overflow: hidden;
        }}
        
        .header {{
            background: linear-gradient(135deg, #2c3e50 0%, #3498db 100%);
            color: white;
            padding: 30px;
            text-align: center;
        }}
        
        .header h1 {{
            font-size: 2.5em;
            margin-bottom: 10px;
            font-weight: 300;
        }}
        
        .operating-conditions {{
            background: white;
            border-radius: 15px;
            padding: 25px;
            margin: 30px;
            box-shadow: 0 10px 30px rgba(0, 0, 0, 0.1);
        }}
        
        .conditions-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 15px;
            margin-top: 20px;
        }}
        
        .condition-item {{
            background: #e8f4fd;
            padding: 15px;
            border-radius: 10px;
            text-align: center;
            border-left: 4px solid #3498db;
        }}
        
        .condition-label {{
            font-size: 0.9em;
            color: #2980b9;
            margin-bottom: 5px;
        }}
        
        .condition-value {{
            font-size: 1.3em;
            font-weight: bold;
            color: #2c3e50;
        }}
        
        .summary-stats {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            margin: 30px;
        }}
        
        .stat-card {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 25px;
            border-radius: 15px;
            text-align: center;
            transition: transform 0.3s ease;
        }}
        
        .stat-card:hover {{
            transform: translateY(-5px);
        }}
        
        .stat-number {{
            font-size: 2.5em;
            font-weight: bold;
            margin-bottom: 5px;
        }}
        
        .stat-label {{
            font-size: 1.1em;
            opacity: 0.9;
        }}
        
        .dashboard-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(500px, 1fr));
            gap: 20px;
            padding: 30px;
        }}
        
        .card {{
            background: white;
            border-radius: 15px;
            padding: 25px;
            box-shadow: 0 10px 30px rgba(0, 0, 0, 0.1);
            transition: transform 0.3s ease;
        }}
        
        .card:hover {{
            transform: translateY(-5px);
        }}
        
        .card h3 {{
            color: #2c3e50;
            margin-bottom: 20px;
            font-size: 1.4em;
            border-bottom: 3px solid #3498db;
            padding-bottom: 10px;
        }}
        
        .chart-container {{
            position: relative;
            height: 400px;
            margin: 20px 0;
        }}
        
        .milestone-table {{
            width: 100%;
            border-collapse: collapse;
            margin: 20px 0;
        }}
        
        .milestone-table th,
        .milestone-table td {{
            padding: 12px;
            text-align: center;
            border: 1px solid #ddd;
        }}
        
        .milestone-table th {{
            background: #f8f9fa;
            font-weight: bold;
            color: #2c3e50;
        }}
        
        .milestone-good {{ background: #d4edda; color: #155724; }}
        .milestone-warning {{ background: #fff3cd; color: #856404; }}
        .milestone-danger {{ background: #f8d7da; color: #721c24; }}
        
        .alert {{
            padding: 15px;
            border-radius: 10px;
            margin: 15px 0;
        }}
        
        .alert-success {{
            background: #d4edda;
            border: 1px solid #c3e6cb;
            color: #155724;
        }}
        
        .alert-warning {{
            background: #fff3cd;
            border: 1px solid #ffeaa7;
            color: #856404;
        }}
        
        .alert-danger {{
            background: #f8d7da;
            border: 1px solid #f5c6cb;
            color: #721c24;
        }}
        
        .alert-info {{
            background: #d1ecf1;
            border: 1px solid #bee5eb;
            color: #0c5460;
        }}
        
        .footer {{
            background: #2c3e50;
            color: white;
            padding: 20px;
            text-align: center;
            font-size: 0.9em;
        }}
        
        .insight-box {{
            background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%);
            border-left: 4px solid #3498db;
            padding: 20px;
            margin: 20px 0;
            border-radius: 8px;
        }}
        
        .insight-title {{
            font-weight: bold;
            color: #2c3e50;
            margin-bottom: 10px;
            font-size: 1.1em;
        }}
        
        .insight-content {{
            color: #495057;
            line-height: 1.6;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🔋 배터리 SOH 예측 대시보드</h1>
            <p>8회 사이클 데이터 기반 1500회 충방전 예측 (20°C 1C 조건)</p>
        </div>

        <!-- 운영 조건 -->
        <div class="operating-conditions">
            <h3>⚙️ 분석 조건</h3>
            <div class="conditions-grid">
                <div class="condition-item">
                    <div class="condition-label">온도</div>
                    <div class="condition-value">{operating_conditions['temperature']}°C</div>
                </div>
                <div class="condition-item">
                    <div class="condition-label">충전 속도</div>
                    <div class="condition-value">{operating_conditions['charge_rate']}C</div>
                </div>
                <div class="condition-item">
                    <div class="condition-label">방전 속도</div>
                    <div class="condition-value">{operating_conditions['discharge_rate']}C</div>
                </div>
                <div class="condition-item">
                    <div class="condition-label">기준 사이클</div>
                    <div class="condition-value">{len(cycle_data)}회</div>
                </div>
                <div class="condition-item">
                    <div class="condition-label">예측 사이클</div>
                    <div class="condition-value">1500회</div>
                </div>
                <div class="condition-item">
                    <div class="condition-label">공칭 용량</div>
                    <div class="condition-value">{battery_specs['nominal_capacity_mah']}mAh</div>
                </div>
            </div>
        </div>

        <div class="summary-stats">
            <div class="stat-card">
                <div class="stat-number">{len(cycle_data)}</div>
                <div class="stat-label">기준 사이클</div>
            </div>
            <div class="stat-card">
                <div class="stat-number">1500</div>
                <div class="stat-label">예측 사이클</div>
            </div>
            <div class="stat-card">
                <div class="stat-number">{cycle_data[-1]['capacity_retention_percent']:.1f}%</div>
                <div class="stat-label">현재 SOH</div>
            </div>
            <div class="stat-card">
                <div class="stat-number">{predictions[-1]['soh_percent']:.1f}%</div>
                <div class="stat-label">예측 SOH</div>
            </div>
        </div>

        <div class="dashboard-grid">
            <!-- SOH 예측 차트 -->
            <div class="card">
                <h3>📉 SOH 예측 곡선</h3>
                <div class="chart-container">
                    <canvas id="sohChart"></canvas>
                </div>
                <div class="alert alert-info">
                    <strong>📊 분석:</strong> 8회 사이클 데이터를 기반으로 한 1500회 예측
                </div>
            </div>

            <!-- 용량 변화 차트 -->
            <div class="card">
                <h3>🔋 용량 변화 예측</h3>
                <div class="chart-container">
                    <canvas id="capacityChart"></canvas>
                </div>
                <div class="alert alert-success">
                    <strong>✅ 예측:</strong> 1500회 후 약 {predictions[-1]['discharge_capacity_mah']:.0f}mAh 예상
                </div>
            </div>

            <!-- 가격 변화 차트 -->
            <div class="card">
                <h3>💰 가격 변화 예측</h3>
                <div class="chart-container">
                    <canvas id="priceChart"></canvas>
                </div>
                <div class="alert alert-warning">
                    <strong>💡 인사이트:</strong> SOH 80% 이하에서 가격 급락 예상
                </div>
            </div>

            <!-- 전압 변화 차트 -->
            <div class="card">
                <h3>⚡ 전압 변화 예측</h3>
                <div class="chart-container">
                    <canvas id="voltageChart"></canvas>
                </div>
                <div class="alert alert-info">
                    <strong>📊 분석:</strong> 용량 감소에 따른 전압 하락 패턴
                </div>
            </div>

            <!-- 주요 마일스톤 -->
            <div class="card">
                <h3>🎯 주요 마일스톤</h3>
                <table class="milestone-table">
                    <thead>
                        <tr>
                            <th>마일스톤</th>
                            <th>사이클</th>
                            <th>SOH</th>
                            <th>용량</th>
                            <th>가격</th>
                            <th>상태</th>
                        </tr>
                    </thead>
                    <tbody>
"""
    
    # 마일스톤 테이블 데이터 추가
    milestone_data = [
        ('현재 (8회)', 8, cycle_data[-1]['capacity_retention_percent'], 
         cycle_data[-1]['discharge_capacity_mah'], 6000, 'milestone-good'),
        ('1000회', 1000, milestones.get('cycle_1000', {}).get('soh_percent', 0), 
         milestones.get('cycle_1000', {}).get('discharge_capacity_mah', 0), 
         milestones.get('cycle_1000', {}).get('price_krw', 0), 'milestone-warning'),
        ('1500회 (최종)', 1500, predictions[-1]['soh_percent'], 
         predictions[-1]['discharge_capacity_mah'], predictions[-1]['price_krw'], 'milestone-danger')
    ]
    
    # 80%, 60% SOH 마일스톤 추가
    if 'soh_80_cycle' in milestones:
        milestone_data.insert(-2, ('SOH 80%', milestones['soh_80_cycle'], 80, 
                                  5000 * 0.8, 6000, 'milestone-warning'))
    
    if 'soh_60_cycle' in milestones:
        milestone_data.insert(-2, ('SOH 60%', milestones['soh_60_cycle'], 60, 
                                  5000 * 0.6, 4200, 'milestone-danger'))
    
    for milestone_name, cycle, soh, capacity, price, css_class in milestone_data:
        html_content += f"""
                        <tr class="{css_class}">
                            <td>{milestone_name}</td>
                            <td>{cycle}</td>
                            <td>{soh:.1f}%</td>
                            <td>{capacity:.0f}mAh</td>
                            <td>{price:.0f}원</td>
                            <td>{'양호' if soh >= 80 else '주의' if soh >= 60 else '위험'}</td>
                        </tr>
"""
    
    html_content += """
                    </tbody>
                </table>
            </div>

            <!-- 예측 요약 -->
            <div class="card">
                <h3>📊 예측 요약</h3>
                <div class="insight-box">
                    <div class="insight-title">🔍 주요 예측 결과</div>
                    <div class="insight-content">
                        • 1000회: SOH 약 {:.1f}%, 용량 {:.0f}mAh<br>
                        • 1500회: SOH 약 {:.1f}%, 용량 {:.0f}mAh<br>
                        • 가격 하락: {:.0f}원 ({:.1f}% 감소)<br>
                        • 권장 교체 시점: SOH 80% 이하
                    </div>
                </div>
                <div class="alert alert-success">
                    <strong>✅ 권장사항:</strong><br>
                    • 정기적인 SOH 모니터링<br>
                    • SOH 80% 이하 시 교체 검토<br>
                    • 온도 관리로 수명 연장
                </div>
                <div class="alert alert-warning">
                    <strong>⚠️ 주의사항:</strong><br>
                    • 예측은 8회 사이클 데이터 기반<br>
                    • 실제 환경에 따라 차이 가능<br>
                    • 정기적인 성능 검증 필요
                </div>
            </div>
        </div>

        <div class="footer">
            <p>🔋 배터리 SOH 예측 대시보드 | 생성일: 2025년 1월</p>
            <p>🔧 분석 도구: Python, 지수 감소 모델 | 📊 데이터: 8회 사이클 → 1500회 예측</p>
        </div>
    </div>

    <script>
        // SOH 예측 차트
        const sohCtx = document.getElementById('sohChart').getContext('2d');
        new Chart(sohCtx, {
            type: 'line',
            data: {
                labels: [
"""
    
    # 실제 데이터 포인트
    actual_cycles = [d['cycle'] for d in cycle_data]
    actual_soh = [d['capacity_retention_percent'] for d in cycle_data]
    
    # 예측 데이터 포인트 (처음 100개만 표시)
    pred_cycles = [d['cycle'] for d in predictions[:100]]
    pred_soh = [d['soh_percent'] for d in predictions[:100]]
    
    html_content += f"""
                    {actual_cycles + pred_cycles}
                ],
                datasets: [
                    {{
                        label: '실제 데이터 (8회)',
                        data: {actual_soh + [None] * len(pred_cycles)},
                        borderColor: '#e74c3c',
                        backgroundColor: '#e74c3c20',
                        pointBackgroundColor: '#e74c3c',
                        pointRadius: 6,
                        tension: 0.4,
                        fill: false
                    }},
                    {{
                        label: '예측 곡선 (1500회)',
                        data: {[None] * len(actual_cycles) + pred_soh},
                        borderColor: '#3498db',
                        backgroundColor: '#3498db20',
                        pointRadius: 2,
                        tension: 0.4,
                        fill: false
                    }}
                ]
            },
            options: {{
                responsive: true,
                maintainAspectRatio: false,
                scales: {{
                    y: {{
                        beginAtZero: true,
                        max: 100,
                        title: {{
                            display: true,
                            text: 'SOH (%)'
                        }}
                    }},
                    x: {{
                        title: {{
                            display: true,
                            text: '사이클 수'
                        }}
                    }}
                }}
            }}
        }});

        // 용량 변화 차트
        const capacityCtx = document.getElementById('capacityChart').getContext('2d');
        new Chart(capacityCtx, {{
            type: 'line',
            data: {{
                labels: {actual_cycles + pred_cycles},
                datasets: [
                    {{
                        label: '실제 용량',
                        data: {[d['discharge_capacity_mah'] for d in cycle_data] + [None] * len(pred_cycles)},
                        borderColor: '#e74c3c',
                        backgroundColor: '#e74c3c20',
                        pointBackgroundColor: '#e74c3c',
                        pointRadius: 6,
                        tension: 0.4,
                        fill: false
                    }},
                    {{
                        label: '예측 용량',
                        data: {[None] * len(actual_cycles) + [d['discharge_capacity_mah'] for d in predictions[:100]]},
                        borderColor: '#2ecc71',
                        backgroundColor: '#2ecc7120',
                        pointRadius: 2,
                        tension: 0.4,
                        fill: false
                    }}
                ]
            }},
            options: {{
                responsive: true,
                maintainAspectRatio: false,
                scales: {{
                    y: {{
                        beginAtZero: true,
                        title: {{
                            display: true,
                            text: '용량 (mAh)'
                        }}
                    }},
                    x: {{
                        title: {{
                            display: true,
                            text: '사이클 수'
                        }}
                    }}
                }}
            }}
        }});

        // 가격 변화 차트
        const priceCtx = document.getElementById('priceChart').getContext('2d');
        new Chart(priceCtx, {{
            type: 'line',
            data: {{
                labels: {pred_cycles},
                datasets: [{{
                    label: '예측 가격',
                    data: {[d['price_krw'] for d in predictions[:100]]},
                    borderColor: '#f39c12',
                    backgroundColor: '#f39c1220',
                    pointRadius: 2,
                    tension: 0.4,
                    fill: false
                }}]
            }},
            options: {{
                responsive: true,
                maintainAspectRatio: false,
                scales: {{
                    y: {{
                        beginAtZero: true,
                        title: {{
                            display: true,
                            text: '가격 (원)'
                        }}
                    }},
                    x: {{
                        title: {{
                            display: true,
                            text: '사이클 수'
                        }}
                    }}
                }}
            }}
        }});

        // 전압 변화 차트
        const voltageCtx = document.getElementById('voltageChart').getContext('2d');
        new Chart(voltageCtx, {{
            type: 'line',
            data: {{
                labels: {actual_cycles + pred_cycles},
                datasets: [
                    {{
                        label: '실제 전압',
                        data: {[d['avg_voltage_v'] for d in cycle_data] + [None] * len(pred_cycles)},
                        borderColor: '#e74c3c',
                        backgroundColor: '#e74c3c20',
                        pointBackgroundColor: '#e74c3c',
                        pointRadius: 6,
                        tension: 0.4,
                        fill: false
                    }},
                    {{
                        label: '예측 전압',
                        data: {[None] * len(actual_cycles) + [d['avg_voltage_v'] for d in predictions[:100]]},
                        borderColor: '#9b59b6',
                        backgroundColor: '#9b59b620',
                        pointRadius: 2,
                        tension: 0.4,
                        fill: false
                    }}
                ]
            }},
            options: {{
                responsive: true,
                maintainAspectRatio: false,
                scales: {{
                    y: {{
                        beginAtZero: true,
                        title: {{
                            display: true,
                            text: '전압 (V)'
                        }}
                    }},
                    x: {{
                        title: {{
                            display: true,
                            text: '사이클 수'
                        }}
                    }}
                }}
            }}
        }});
    </script>
</body>
</html>
""".format(
        milestones.get('cycle_1000', {}).get('soh_percent', 0),
        milestones.get('cycle_1000', {}).get('discharge_capacity_mah', 0),
        predictions[-1]['soh_percent'],
        predictions[-1]['discharge_capacity_mah'],
        battery_specs['price_krw'] - predictions[-1]['price_krw'],
        ((battery_specs['price_krw'] - predictions[-1]['price_krw']) / battery_specs['price_krw']) * 100
    )
    
    return html_content

def main():
    """메인 실행 함수"""
    print("🔋 배터리 SOH 예측 분석 시작...")
    print("📊 조건: 20°C, 1C 충방전")
    print("📈 기준: 8회 사이클 데이터")
    print("🎯 목표: 1500회 예측")
    
    # SOH 예측기 초기화
    predictor = BatterySOHPredictor()
    
    # 8회 사이클 데이터 로드
    print("\n📁 8회 사이클 데이터 로드 중...")
    cycle_data = predictor.load_8_cycle_data()
    print(f"✅ {len(cycle_data)}회 사이클 데이터 로드 완료")
    
    # 열화 모델 피팅
    print("\n🔬 열화 모델 피팅 중...")
    model_params, model_func = predictor.fit_degradation_model(cycle_data)
    
    # 1500회 예측
    print("\n🔮 1500회 예측 중...")
    predictions = predictor.predict_1500_cycles(model_params, model_func)
    print(f"✅ {len(predictions)}개 예측 포인트 생성 완료")
    
    # 주요 마일스톤 분석
    print("\n🎯 주요 마일스톤 분석 중...")
    milestones = predictor.analyze_key_milestones(predictions)
    
    # 대시보드 생성
    print("\n🎨 대시보드 생성 중...")
    html_content = create_prediction_dashboard(
        cycle_data, predictions, milestones, 
        predictor.battery_specs, predictor.operating_conditions
    )
    
    # HTML 파일 저장
    output_path = r"C:\Users\thingspire\Desktop\박창재\Cursor AI\ESS\배터리_SOH_예측_대시보드.html"
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(html_content)
    
    print(f"🎉 대시보드 생성 완료: {output_path}")
    
    # JSON 데이터 저장
    json_data = {
        'cycle_data': cycle_data,
        'predictions': predictions,
        'milestones': milestones,
        'battery_specs': predictor.battery_specs,
        'operating_conditions': predictor.operating_conditions,
        'model_params': model_params.tolist() if hasattr(model_params, 'tolist') else list(model_params)
    }
    
    json_path = r"C:\Users\thingspire\Desktop\박창재\Cursor AI\ESS\battery_soh_prediction.json"
    with open(json_path, 'w', encoding='utf-8') as f:
        json.dump(json_data, f, ensure_ascii=False, indent=2, default=str)
    
    print(f"💾 분석 데이터 저장: {json_path}")
    
    # 브라우저에서 열기
    import webbrowser
    webbrowser.open(output_path)
    
    print("🌐 브라우저에서 대시보드를 열었습니다.")
    
    # 주요 결과 요약 출력
    print("\n📋 주요 예측 결과:")
    print("=" * 50)
    print(f"현재 상태 (8회): SOH {cycle_data[-1]['capacity_retention_percent']:.1f}%")
    print(f"1000회 예측: SOH {milestones.get('cycle_1000', {}).get('soh_percent', 0):.1f}%")
    print(f"1500회 예측: SOH {predictions[-1]['soh_percent']:.1f}%")
    print(f"가격 변화: {battery_specs['price_krw'] - predictions[-1]['price_krw']:.0f}원 감소")
    
    if 'soh_80_cycle' in milestones:
        print(f"SOH 80% 달성: {milestones['soh_80_cycle']}회 사이클")
    if 'soh_60_cycle' in milestones:
        print(f"SOH 60% 달성: {milestones['soh_60_cycle']}회 사이클")

if __name__ == "__main__":
    main()
