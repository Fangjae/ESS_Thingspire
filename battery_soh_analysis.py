import pandas as pd
import numpy as np
import json
import os
import math

class BatterySOHAnalyzer:
    """배터리 SOH(State of Health) 분석 클래스"""
    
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
        
        # SOH 감소 모델 파라미터 (Arrhenius 방정식 기반)
        self.soh_model_params = {
            'base_degradation_rate': 0.0001,  # 기본 열화율
            'temperature_factor': 0.05,       # 온도 영향 계수
            'rate_factor': 0.02,              # 충방전 속도 영향 계수
            'activation_energy': 0.5          # 활성화 에너지
        }
        
    def calculate_soh_degradation(self, cycles, temperature, charge_rate, discharge_rate):
        """SOH 감소 계산 (Arrhenius 방정식 기반)"""
        
        # 온도 영향 (절대 온도 기준)
        temp_kelvin = temperature + 273.15
        temp_factor = math.exp(-self.soh_model_params['activation_energy'] / (8.314 * temp_kelvin))
        
        # 충방전 속도 영향
        rate_factor = 1 + (charge_rate + discharge_rate) * self.soh_model_params['rate_factor']
        
        # 온도별 추가 영향
        if temperature < 0:
            temp_penalty = 1.5  # 저온에서 가속 열화
        elif temperature > 40:
            temp_penalty = 1.8  # 고온에서 가속 열화
        else:
            temp_penalty = 1.0  # 정상 온도
        
        # SOH 감소율 계산
        degradation_rate = (self.soh_model_params['base_degradation_rate'] * 
                           temp_factor * rate_factor * temp_penalty)
        
        # SOH 계산 (100%에서 시작하여 감소)
        soh = 100 * math.exp(-degradation_rate * cycles)
        
        return max(soh, 0)  # 0% 이하로 내려가지 않도록
    
    def calculate_capacity_retention(self, soh):
        """SOH를 기반으로 용량 유지율 계산"""
        return soh / 100.0
    
    def calculate_remaining_capacity(self, soh):
        """남은 용량 계산"""
        capacity_retention = self.calculate_capacity_retention(soh)
        return self.battery_specs['nominal_capacity_mah'] * capacity_retention
    
    def calculate_price_degradation(self, soh):
        """가격 감소 계산"""
        # SOH가 80% 이하로 떨어지면 가격이 급격히 감소
        if soh >= 80:
            price_factor = 1.0
        elif soh >= 60:
            price_factor = 0.7
        elif soh >= 40:
            price_factor = 0.4
        else:
            price_factor = 0.1
        
        return self.battery_specs['price_krw'] * price_factor
    
    def analyze_cycle_life(self, max_cycles=1500):
        """1500 사이클 동안의 SOH 및 가격 변화 분석"""
        
        # 분석 조건들
        conditions = [
            {'temp': -10, 'charge_rate': 0.2, 'discharge_rate': 0.2, 'name': '저온_저속'},
            {'temp': -10, 'charge_rate': 1.0, 'discharge_rate': 1.0, 'name': '저온_고속'},
            {'temp': 20, 'charge_rate': 0.2, 'discharge_rate': 0.2, 'name': '상온_저속'},
            {'temp': 20, 'charge_rate': 1.0, 'discharge_rate': 1.0, 'name': '상온_고속'},
            {'temp': 40, 'charge_rate': 0.2, 'discharge_rate': 0.2, 'name': '고온_저속'},
            {'temp': 40, 'charge_rate': 1.0, 'discharge_rate': 1.0, 'name': '고온_고속'},
            {'temp': 60, 'charge_rate': 0.2, 'discharge_rate': 0.2, 'name': '극고온_저속'},
            {'temp': 60, 'charge_rate': 1.0, 'discharge_rate': 1.0, 'name': '극고온_고속'}
        ]
        
        analysis_results = {}
        
        for condition in conditions:
            cycles_data = []
            
            for cycle in range(0, max_cycles + 1, 50):  # 50 사이클 간격으로 분석
                soh = self.calculate_soh_degradation(
                    cycle, 
                    condition['temp'], 
                    condition['charge_rate'], 
                    condition['discharge_rate']
                )
                
                remaining_capacity = self.calculate_remaining_capacity(soh)
                price = self.calculate_price_degradation(soh)
                
                cycles_data.append({
                    'cycle': cycle,
                    'soh_percent': soh,
                    'capacity_retention_percent': soh,
                    'remaining_capacity_mah': remaining_capacity,
                    'price_krw': price,
                    'price_degradation_percent': (1 - price / self.battery_specs['price_krw']) * 100
                })
            
            analysis_results[condition['name']] = {
                'condition': condition,
                'cycles_data': cycles_data
            }
        
        return analysis_results
    
    def calculate_economic_impact(self, analysis_results):
        """경제적 영향 분석"""
        economic_analysis = {}
        
        for condition_name, data in analysis_results.items():
            cycles_data = data['cycles_data']
            
            # 80% SOH 달성 시점 찾기
            soh_80_cycle = None
            for cycle_data in cycles_data:
                if cycle_data['soh_percent'] <= 80:
                    soh_80_cycle = cycle_data['cycle']
                    break
            
            # 60% SOH 달성 시점 찾기
            soh_60_cycle = None
            for cycle_data in cycles_data:
                if cycle_data['soh_percent'] <= 60:
                    soh_60_cycle = cycle_data['cycle']
                    break
            
            # 1500 사이클 후 상태
            final_state = cycles_data[-1]
            
            economic_analysis[condition_name] = {
                'soh_80_cycle': soh_80_cycle,
                'soh_60_cycle': soh_60_cycle,
                'final_soh': final_state['soh_percent'],
                'final_capacity': final_state['remaining_capacity_mah'],
                'final_price': final_state['price_krw'],
                'total_price_loss': self.battery_specs['price_krw'] - final_state['price_krw'],
                'price_loss_percent': final_state['price_degradation_percent']
            }
        
        return economic_analysis

def create_soh_dashboard(analysis_results, economic_analysis, battery_specs):
    """SOH 및 가격 감소 대시보드 생성"""
    
    html_content = f"""
<!DOCTYPE html>
<html lang="ko">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>배터리 SOH 및 가격 감소 분석 대시보드</title>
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
        
        .battery-specs {{
            background: white;
            border-radius: 15px;
            padding: 25px;
            margin: 30px;
            box-shadow: 0 10px 30px rgba(0, 0, 0, 0.1);
        }}
        
        .specs-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 15px;
            margin-top: 20px;
        }}
        
        .spec-item {{
            background: #f8f9fa;
            padding: 15px;
            border-radius: 10px;
            text-align: center;
        }}
        
        .spec-label {{
            font-size: 0.9em;
            color: #6c757d;
            margin-bottom: 5px;
        }}
        
        .spec-value {{
            font-size: 1.2em;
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
        
        .comparison-table {{
            width: 100%;
            border-collapse: collapse;
            margin: 20px 0;
        }}
        
        .comparison-table th,
        .comparison-table td {{
            padding: 12px;
            text-align: center;
            border: 1px solid #ddd;
        }}
        
        .comparison-table th {{
            background: #f8f9fa;
            font-weight: bold;
            color: #2c3e50;
        }}
        
        .temp-cold {{ background: #d1ecf1; color: #0c5460; }}
        .temp-normal {{ background: #d4edda; color: #155724; }}
        .temp-hot {{ background: #fff3cd; color: #856404; }}
        .temp-extreme {{ background: #f8d7da; color: #721c24; }}
        
        .rate-low {{ background: #e8f5e8; }}
        .rate-high {{ background: #ffe8e8; }}
        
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
            <h1>🔋 배터리 SOH 및 가격 감소 분석</h1>
            <p>1500 사이클 동안 온도/속도별 배터리 건강도 및 경제성 분석</p>
        </div>

        <!-- 배터리 스펙 -->
        <div class="battery-specs">
            <h3>📋 배터리 스펙</h3>
            <div class="specs-grid">
                <div class="spec-item">
                    <div class="spec-label">공칭 용량</div>
                    <div class="spec-value">{battery_specs['nominal_capacity_mah']}mAh</div>
                </div>
                <div class="spec-item">
                    <div class="spec-label">공칭 전압</div>
                    <div class="spec-value">{battery_specs['nominal_voltage_v']}V</div>
                </div>
                <div class="spec-item">
                    <div class="spec-label">최대 충전 전류</div>
                    <div class="spec-value">{battery_specs['max_charge_current_a']}A</div>
                </div>
                <div class="spec-item">
                    <div class="spec-label">연속 방전 전류</div>
                    <div class="spec-value">{battery_specs['continuous_discharge_a']}A</div>
                </div>
                <div class="spec-item">
                    <div class="spec-label">사이클 수명</div>
                    <div class="spec-value">{battery_specs['cycle_life']}회</div>
                </div>
                <div class="spec-item">
                    <div class="spec-label">평균 가격</div>
                    <div class="spec-value">{battery_specs['price_krw']:,}원</div>
                </div>
            </div>
        </div>

        <div class="summary-stats">
            <div class="stat-card">
                <div class="stat-number">{len(analysis_results)}</div>
                <div class="stat-label">분석 조건</div>
            </div>
            <div class="stat-card">
                <div class="stat-number">1500</div>
                <div class="stat-label">최대 사이클</div>
            </div>
            <div class="stat-card">
                <div class="stat-number">4</div>
                <div class="stat-label">온도 조건</div>
            </div>
            <div class="stat-card">
                <div class="stat-number">2</div>
                <div class="stat-label">충방전 속도</div>
            </div>
        </div>

        <div class="dashboard-grid">
            <!-- SOH 변화 차트 -->
            <div class="card">
                <h3>📉 SOH(State of Health) 변화</h3>
                <div class="chart-container">
                    <canvas id="sohChart"></canvas>
                </div>
                <div class="alert alert-info">
                    <strong>📊 분석:</strong> 온도와 충방전 속도에 따른 SOH 감소 패턴
                </div>
            </div>

            <!-- 가격 감소 차트 -->
            <div class="card">
                <h3>💰 가격 감소 분석</h3>
                <div class="chart-container">
                    <canvas id="priceChart"></canvas>
                </div>
                <div class="alert alert-warning">
                    <strong>💡 인사이트:</strong> SOH 80% 이하에서 가격이 급격히 하락
                </div>
            </div>

            <!-- 용량 유지율 차트 -->
            <div class="card">
                <h3>🔋 용량 유지율 변화</h3>
                <div class="chart-container">
                    <canvas id="capacityChart"></canvas>
                </div>
                <div class="alert alert-success">
                    <strong>✅ 최적 조건:</strong> 상온(20°C) + 저속(0.2C) 충방전
                </div>
            </div>

            <!-- 경제성 분석 -->
            <div class="card">
                <h3>💼 경제성 분석</h3>
                <div class="chart-container">
                    <canvas id="economicChart"></canvas>
                </div>
                <div class="alert alert-danger">
                    <strong>⚠️ 주의:</strong> 극고온(60°C) + 고속(1C)에서 최대 손실
                </div>
            </div>

            <!-- 상세 비교 테이블 -->
            <div class="card">
                <h3>📋 상세 분석 결과</h3>
                <table class="comparison-table">
                    <thead>
                        <tr>
                            <th>조건</th>
                            <th>온도</th>
                            <th>속도</th>
                            <th>80% SOH</th>
                            <th>60% SOH</th>
                            <th>최종 SOH</th>
                            <th>최종 용량</th>
                            <th>가격 손실</th>
                        </tr>
                    </thead>
                    <tbody>
"""
    
    # 테이블 데이터 추가
    for condition_name, data in economic_analysis.items():
        condition = analysis_results[condition_name]['condition']
        
        # 온도별 클래스
        temp_class = ""
        if condition['temp'] == -10:
            temp_class = "temp-cold"
        elif condition['temp'] == 20:
            temp_class = "temp-normal"
        elif condition['temp'] == 40:
            temp_class = "temp-hot"
        elif condition['temp'] == 60:
            temp_class = "temp-extreme"
        
        # 속도별 클래스
        rate_class = ""
        if condition['charge_rate'] == 0.2:
            rate_class = "rate-low"
        else:
            rate_class = "rate-high"
        
        html_content += f"""
                        <tr class="{temp_class} {rate_class}">
                            <td>{condition_name}</td>
                            <td>{condition['temp']}°C</td>
                            <td>{condition['charge_rate']}C</td>
                            <td>{data['soh_80_cycle'] if data['soh_80_cycle'] else 'N/A'}</td>
                            <td>{data['soh_60_cycle'] if data['soh_60_cycle'] else 'N/A'}</td>
                            <td>{data['final_soh']:.1f}%</td>
                            <td>{data['final_capacity']:.0f}mAh</td>
                            <td>{data['total_price_loss']:.0f}원</td>
                        </tr>
"""
    
    html_content += """
                    </tbody>
                </table>
            </div>

            <!-- 권장사항 -->
            <div class="card">
                <h3>💡 최적화 권장사항</h3>
                <div class="alert alert-success">
                    <strong>✅ 최적 운영 조건:</strong><br>
                    • 온도: 20°C ± 5°C 유지<br>
                    • 충방전 속도: 0.2C ~ 0.5C 권장<br>
                    • SOH 80% 이상 유지로 가격 보호
                </div>
                <div class="alert alert-warning">
                    <strong>⚠️ 주의사항:</strong><br>
                    • 60°C 이상 고온 환경에서 급격한 열화<br>
                    • 1C 이상 고속 충방전 시 수명 단축<br>
                    • SOH 60% 이하에서 가격 급락
                </div>
                <div class="alert alert-danger">
                    <strong>🚫 피해야 할 조건:</strong><br>
                    • 60°C 이상 극고온 환경<br>
                    • 1C 이상 고속 충방전<br>
                    • SOH 40% 이하까지 사용
                </div>
            </div>
        </div>

        <div class="footer">
            <p>🔋 배터리 SOH 및 가격 감소 분석 대시보드 | 생성일: 2025년 1월</p>
            <p>🔧 분석 도구: Python, Arrhenius 방정식 | 📊 데이터: 1500 사이클 시뮬레이션</p>
        </div>
    </div>

    <script>
        // SOH 변화 차트
        const sohCtx = document.getElementById('sohChart').getContext('2d');
        new Chart(sohCtx, {
            type: 'line',
            data: {
                labels: Array.from({{range(0, 1501, 100)}}, x => x),
                datasets: [
"""
    
    # 차트 데이터 생성
    colors = ['#3498db', '#e74c3c', '#2ecc71', '#f39c12', '#9b59b6', '#1abc9c', '#e67e22', '#34495e']
    for i, (condition_name, data) in enumerate(analysis_results.items()):
        cycles_data = data['cycles_data']
        cycles = [d['cycle'] for d in cycles_data]
        soh_values = [d['soh_percent'] for d in cycles_data]
        
        html_content += f"""
                    {{
                        label: '{condition_name}',
                        data: {soh_values},
                        borderColor: '{colors[i % len(colors)]}',
                        backgroundColor: '{colors[i % len(colors)]}20',
                        tension: 0.4,
                        fill: false
                    }},
"""
    
    html_content += """
                ]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                scales: {
                    y: {
                        beginAtZero: true,
                        max: 100,
                        title: {
                            display: true,
                            text: 'SOH (%)'
                        }
                    },
                    x: {
                        title: {
                            display: true,
                            text: '사이클 수'
                        }
                    }
                }
            }
        });

        // 가격 감소 차트
        const priceCtx = document.getElementById('priceChart').getContext('2d');
        new Chart(priceCtx, {
            type: 'line',
            data: {
                labels: Array.from({{range(0, 1501, 100)}}, x => x),
                datasets: [
"""
    
    for i, (condition_name, data) in enumerate(analysis_results.items()):
        cycles_data = data['cycles_data']
        price_values = [d['price_krw'] for d in cycles_data]
        
        html_content += f"""
                    {{
                        label: '{condition_name}',
                        data: {price_values},
                        borderColor: '{colors[i % len(colors)]}',
                        backgroundColor: '{colors[i % len(colors)]}20',
                        tension: 0.4,
                        fill: false
                    }},
"""
    
    html_content += """
                ]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                scales: {
                    y: {
                        beginAtZero: true,
                        title: {
                            display: true,
                            text: '가격 (원)'
                        }
                    },
                    x: {
                        title: {
                            display: true,
                            text: '사이클 수'
                        }
                    }
                }
            }
        });

        // 용량 유지율 차트
        const capacityCtx = document.getElementById('capacityChart').getContext('2d');
        new Chart(capacityCtx, {
            type: 'line',
            data: {
                labels: Array.from({{range(0, 1501, 100)}}, x => x),
                datasets: [
"""
    
    for i, (condition_name, data) in enumerate(analysis_results.items()):
        cycles_data = data['cycles_data']
        capacity_values = [d['remaining_capacity_mah'] for d in cycles_data]
        
        html_content += f"""
                    {{
                        label: '{condition_name}',
                        data: {capacity_values},
                        borderColor: '{colors[i % len(colors)]}',
                        backgroundColor: '{colors[i % len(colors)]}20',
                        tension: 0.4,
                        fill: false
                    }},
"""
    
    html_content += """
                ]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                scales: {
                    y: {
                        beginAtZero: true,
                        title: {
                            display: true,
                            text: '용량 (mAh)'
                        }
                    },
                    x: {
                        title: {
                            display: true,
                            text: '사이클 수'
                        }
                    }
                }
            }
        });

        // 경제성 분석 차트
        const economicCtx = document.getElementById('economicChart').getContext('2d');
        new Chart(economicCtx, {
            type: 'bar',
            data: {
                labels: [
"""
    
    for condition_name in analysis_results.keys():
        html_content += f"'{condition_name}',"
    
    html_content += """
                ],
                datasets: [{
                    label: '가격 손실 (원)',
                    data: [
"""
    
    for condition_name, data in economic_analysis.items():
        html_content += f"{data['total_price_loss']},"
    
    html_content += """
                    ],
                    backgroundColor: [
                        '#3498db', '#e74c3c', '#2ecc71', '#f39c12',
                        '#9b59b6', '#1abc9c', '#e67e22', '#34495e'
                    ],
                    borderRadius: 5
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                scales: {
                    y: {
                        beginAtZero: true,
                        title: {
                            display: true,
                            text: '가격 손실 (원)'
                        }
                    }
                }
            }
        });
    </script>
</body>
</html>
"""
    
    return html_content

def main():
    """메인 실행 함수"""
    print("🔋 배터리 SOH 및 가격 감소 분석 시작...")
    
    # SOH 분석기 초기화
    analyzer = BatterySOHAnalyzer()
    
    # 1500 사이클 분석
    print("📊 1500 사이클 동안 SOH 변화 분석 중...")
    analysis_results = analyzer.analyze_cycle_life(1500)
    
    # 경제성 분석
    print("💰 경제성 영향 분석 중...")
    economic_analysis = analyzer.calculate_economic_impact(analysis_results)
    
    # 대시보드 생성
    print("🎨 대시보드 생성 중...")
    html_content = create_soh_dashboard(analysis_results, economic_analysis, analyzer.battery_specs)
    
    # HTML 파일 저장
    output_path = r"C:\Users\thingspire\Desktop\박창재\Cursor AI\ESS\배터리_SOH_가격_분석_대시보드.html"
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(html_content)
    
    print(f"🎉 대시보드 생성 완료: {output_path}")
    
    # JSON 데이터 저장
    json_data = {
        'analysis_results': analysis_results,
        'economic_analysis': economic_analysis,
        'battery_specs': analyzer.battery_specs
    }
    
    json_path = r"C:\Users\thingspire\Desktop\박창재\Cursor AI\ESS\battery_soh_analysis.json"
    with open(json_path, 'w', encoding='utf-8') as f:
        json.dump(json_data, f, ensure_ascii=False, indent=2, default=str)
    
    print(f"💾 분석 데이터 저장: {json_path}")
    
    # 브라우저에서 열기
    import webbrowser
    webbrowser.open(output_path)
    
    print("🌐 브라우저에서 대시보드를 열었습니다.")
    
    # 주요 결과 요약 출력
    print("\n📋 주요 분석 결과:")
    print("=" * 50)
    for condition_name, data in economic_analysis.items():
        print(f"{condition_name}:")
        print(f"  - 최종 SOH: {data['final_soh']:.1f}%")
        print(f"  - 최종 용량: {data['final_capacity']:.0f}mAh")
        print(f"  - 가격 손실: {data['total_price_loss']:.0f}원 ({data['price_loss_percent']:.1f}%)")
        print()

if __name__ == "__main__":
    main()
