import json
import os

def create_corrected_dashboard():
    """9번째 사이클을 제외한 수정된 HTML 대시보드 생성"""
    
    # 수정된 JSON 데이터 로드
    json_path = os.path.join(os.path.dirname(__file__), 'battery_data_corrected.json')
    
    try:
        with open(json_path, 'r', encoding='utf-8') as f:
            battery_data = json.load(f)
        
        # HTML 템플릿 (수정된 데이터 사용)
        html_template = '''<!DOCTYPE html>
<html lang="ko">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>🔋 배터리 열화 분석 대시보드 (수정된 데이터)</title>
    <script src="https://cdn.plot.ly/plotly-2.24.1.min.js"></script>
    <script src="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/js/all.min.js"></script>
    <link href="https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@300;400;500;700&display=swap" rel="stylesheet">
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: 'Noto Sans KR', sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            color: #333;
        }

        .container {
            max-width: 1400px;
            margin: 0 auto;
            padding: 20px;
        }

        .header {
            text-align: center;
            margin-bottom: 30px;
            background: rgba(255, 255, 255, 0.95);
            padding: 30px;
            border-radius: 20px;
            box-shadow: 0 10px 30px rgba(0, 0, 0, 0.1);
        }

        .header h1 {
            font-size: 2.5em;
            color: #2c3e50;
            margin-bottom: 10px;
        }

        .header p {
            font-size: 1.2em;
            color: #7f8c8d;
        }

        .data-note {
            background: #fff3cd;
            border: 1px solid #ffeaa7;
            color: #856404;
            padding: 15px;
            border-radius: 10px;
            margin-bottom: 20px;
            text-align: center;
        }

        .data-note i {
            margin-right: 8px;
        }

        .test-info {
            background: rgba(255, 255, 255, 0.95);
            padding: 20px;
            border-radius: 15px;
            margin-bottom: 30px;
            box-shadow: 0 5px 15px rgba(0, 0, 0, 0.1);
        }

        .test-info h3 {
            color: #2c3e50;
            margin-bottom: 15px;
            font-size: 1.3em;
        }

        .test-info ul {
            list-style: none;
            padding: 0;
        }

        .test-info li {
            padding: 8px 0;
            border-bottom: 1px solid #ecf0f1;
            display: flex;
            justify-content: space-between;
        }

        .test-info li:last-child {
            border-bottom: none;
        }

        .test-info .label {
            font-weight: 500;
            color: #34495e;
        }

        .test-info .value {
            color: #e74c3c;
            font-weight: 600;
        }

        .stats-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }

        .stat-card {
            background: rgba(255, 255, 255, 0.95);
            padding: 25px;
            border-radius: 15px;
            text-align: center;
            box-shadow: 0 5px 15px rgba(0, 0, 0, 0.1);
            transition: transform 0.3s ease;
        }

        .stat-card:hover {
            transform: translateY(-5px);
        }

        .stat-card i {
            font-size: 2.5em;
            margin-bottom: 15px;
            color: #3498db;
        }

        .stat-card h3 {
            font-size: 1.1em;
            color: #2c3e50;
            margin-bottom: 10px;
        }

        .stat-card .value {
            font-size: 1.8em;
            font-weight: 700;
            color: #e74c3c;
        }

        .stat-card .description {
            font-size: 0.9em;
            color: #7f8c8d;
            margin-top: 10px;
            line-height: 1.4;
        }

        .chart-container {
            background: rgba(255, 255, 255, 0.95);
            margin-bottom: 30px;
            padding: 25px;
            border-radius: 15px;
            box-shadow: 0 5px 15px rgba(0, 0, 0, 0.1);
        }

        .chart-title {
            font-size: 1.5em;
            color: #2c3e50;
            margin-bottom: 10px;
            text-align: center;
            border-bottom: 2px solid #3498db;
            padding-bottom: 10px;
        }

        .chart-description {
            background: #f8f9fa;
            padding: 15px;
            border-radius: 10px;
            margin-bottom: 20px;
            border-left: 4px solid #3498db;
        }

        .chart-description h4 {
            color: #2c3e50;
            margin-bottom: 10px;
            font-size: 1.1em;
        }

        .chart-description p {
            color: #555;
            line-height: 1.6;
            margin-bottom: 8px;
        }

        .chart-description ul {
            color: #555;
            padding-left: 20px;
            line-height: 1.6;
        }

        .chart-description li {
            margin-bottom: 5px;
        }

        .chart-grid {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 30px;
            margin-bottom: 30px;
        }

        .full-width {
            grid-column: 1 / -1;
        }

        .controls {
            background: rgba(255, 255, 255, 0.95);
            padding: 20px;
            border-radius: 15px;
            margin-bottom: 20px;
            box-shadow: 0 5px 15px rgba(0, 0, 0, 0.1);
        }

        .controls h3 {
            color: #2c3e50;
            margin-bottom: 15px;
        }

        .cycle-selector {
            display: flex;
            flex-wrap: wrap;
            gap: 10px;
            margin-bottom: 15px;
        }

        .cycle-checkbox {
            display: flex;
            align-items: center;
            gap: 5px;
            padding: 8px 12px;
            background: #ecf0f1;
            border-radius: 20px;
            cursor: pointer;
            transition: background 0.3s ease;
        }

        .cycle-checkbox:hover {
            background: #d5dbdb;
        }

        .cycle-checkbox input[type="checkbox"] {
            margin: 0;
        }

        .cycle-checkbox.checked {
            background: #3498db;
            color: white;
        }

        .data-table {
            background: rgba(255, 255, 255, 0.95);
            padding: 25px;
            border-radius: 15px;
            box-shadow: 0 5px 15px rgba(0, 0, 0, 0.1);
            overflow-x: auto;
        }

        .data-table h3 {
            color: #2c3e50;
            margin-bottom: 20px;
            text-align: center;
        }

        table {
            width: 100%;
            border-collapse: collapse;
            margin-top: 20px;
        }

        th, td {
            padding: 12px;
            text-align: center;
            border-bottom: 1px solid #ddd;
        }

        th {
            background: #3498db;
            color: white;
            font-weight: 500;
        }

        tr:hover {
            background: #f5f5f5;
        }

        .analysis-summary {
            background: rgba(255, 255, 255, 0.95);
            padding: 25px;
            border-radius: 15px;
            margin-bottom: 30px;
            box-shadow: 0 5px 15px rgba(0, 0, 0, 0.1);
        }

        .analysis-summary h3 {
            color: #2c3e50;
            margin-bottom: 20px;
            text-align: center;
            font-size: 1.4em;
        }

        .summary-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
            gap: 20px;
        }

        .summary-item {
            background: #f8f9fa;
            padding: 20px;
            border-radius: 10px;
            border-left: 4px solid #e74c3c;
        }

        .summary-item h4 {
            color: #2c3e50;
            margin-bottom: 10px;
            font-size: 1.1em;
        }

        .summary-item p {
            color: #555;
            line-height: 1.6;
        }

        @media (max-width: 768px) {
            .chart-grid {
                grid-template-columns: 1fr;
            }
            
            .stats-grid {
                grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
            }
            
            .header h1 {
                font-size: 2em;
            }
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🔋 배터리 열화 분석 대시보드</h1>
            <p>2C 충방전 조건에서의 배터리 성능 분석 (수정된 데이터)</p>
        </div>

        <!-- 데이터 수정 안내 -->
        <div class="data-note">
            <i class="fas fa-info-circle"></i>
            <strong>데이터 수정 안내:</strong> 9번째 사이클은 진행 도중 정지되어 분석에서 제외되었습니다. 현재 분석은 완전한 8개 사이클을 기준으로 합니다.
        </div>

        <!-- 테스트 조건 정보 -->
        <div class="test-info">
            <h3>📋 테스트 조건 및 환경</h3>
            <ul>
                <li><span class="label">테스트 조건:</span> <span class="value">2C 충방전</span></li>
                <li><span class="label">완전한 사이클 수:</span> <span class="value">8회</span></li>
                <li><span class="label">제외된 사이클:</span> <span class="value">9회 (진행 도중 정지)</span></li>
                <li><span class="label">초기 용량:</span> <span class="value">4,709.2 mAh</span></li>
                <li><span class="label">최종 용량:</span> <span class="value">1,504.0 mAh</span></li>
                <li><span class="label">용량 손실률:</span> <span class="value">68.06%</span></li>
                <li><span class="label">평균 전압:</span> <span class="value">3.434 V</span></li>
                <li><span class="label">온도 조건:</span> <span class="value">상온 (온도 데이터 없음)</span></li>
            </ul>
        </div>

        <div id="dashboard">
            <!-- 요약 통계 -->
            <div class="stats-grid" id="statsGrid">
                <!-- 동적으로 생성됨 -->
            </div>

            <!-- 분석 요약 -->
            <div class="analysis-summary">
                <h3>📊 분석 결과 요약</h3>
                <div class="summary-grid">
                    <div class="summary-item">
                        <h4>🔋 용량 열화 특성</h4>
                        <p>2C 고율 충방전 조건에서 8개 완전한 사이클 동안 68.06%의 심각한 용량 손실이 관찰되었습니다. 9번째 사이클이 진행 도중 정지된 것은 배터리의 극심한 열화 상태를 나타냅니다.</p>
                    </div>
                    <div class="summary-item">
                        <h4>⚡ 전압 특성</h4>
                        <p>사이클이 진행될수록 평균 전압이 감소하는 경향을 보이며, 이는 내부 저항 증가와 전극 활성 물질의 열화를 나타냅니다.</p>
                    </div>
                    <div class="summary-item">
                        <h4>🌡️ 온도 영향</h4>
                        <p>온도 데이터가 기록되지 않았으나, 고율 충방전 시 발생하는 발열이 배터리 열화를 가속화시켜 9번째 사이클에서 정지된 것으로 추정됩니다.</p>
                    </div>
                    <div class="summary-item">
                        <h4>💡 개선 방안</h4>
                        <p>배터리 수명 연장을 위해서는 충방전 전류를 낮추거나, 온도 관리 시스템 도입, 그리고 적절한 SOC 범위 제한이 필요합니다. 2C 조건은 배터리 수명에 매우 가혹한 조건입니다.</p>
                    </div>
                </div>
            </div>

            <!-- 용량 열화 분석 -->
            <div class="chart-container full-width">
                <div class="chart-title">📉 용량 열화 분석</div>
                <div class="chart-description">
                    <h4>용량 열화란?</h4>
                    <p>배터리의 용량 열화는 충방전 사이클을 반복하면서 배터리가 저장할 수 있는 에너지의 양이 점진적으로 감소하는 현상입니다.</p>
                    <ul>
                        <li><strong>방전 용량 (파란선):</strong> 각 사이클에서 실제로 방출된 전기량을 나타냅니다.</li>
                        <li><strong>용량 유지율 (주황선):</strong> 초기 용량 대비 현재 용량의 비율을 백분율로 표시합니다.</li>
                        <li><strong>분석 의미:</strong> 급격한 용량 감소는 전극 활성 물질의 손실이나 전해질 분해를 의미할 수 있습니다.</li>
                        <li><strong>주의사항:</strong> 9번째 사이클은 진행 도중 정지되어 제외되었습니다.</li>
                    </ul>
                </div>
                <div id="capacityChart"></div>
            </div>

            <!-- 전압 및 온도 분석 -->
            <div class="chart-grid">
                <div class="chart-container">
                    <div class="chart-title">⚡ 전압 분석</div>
                    <div class="chart-description">
                        <h4>전압 특성 분석</h4>
                        <p>배터리의 평균 방전 전압 변화를 통해 내부 상태를 파악할 수 있습니다.</p>
                        <ul>
                            <li><strong>전압 강하:</strong> 내부 저항 증가나 전극 활성 물질 손실을 나타냅니다.</li>
                            <li><strong>안정성:</strong> 전압 변화의 일관성은 배터리의 안정성을 보여줍니다.</li>
                        </ul>
                    </div>
                    <div id="voltageChart"></div>
                </div>
                <div class="chart-container">
                    <div class="chart-title">🌡️ 온도 분석</div>
                    <div class="chart-description">
                        <h4>온도 영향 분석</h4>
                        <p>온도는 배터리 성능과 수명에 중요한 영향을 미칩니다.</p>
                        <ul>
                            <li><strong>고온:</strong> 전해질 분해와 전극 손상을 가속화합니다.</li>
                            <li><strong>저온:</strong> 이온 전도도 감소로 성능 저하를 일으킵니다.</li>
                            <li><strong>현재 데이터:</strong> 온도 센서 데이터가 기록되지 않았습니다.</li>
                        </ul>
                    </div>
                    <div id="temperatureChart"></div>
                </div>
            </div>

            <!-- 에너지 효율 분석 -->
            <div class="chart-container full-width">
                <div class="chart-title">🔋 에너지 효율 분석</div>
                <div class="chart-description">
                    <h4>에너지 효율이란?</h4>
                    <p>에너지 효율은 배터리가 저장하고 방출할 수 있는 실제 에너지량을 나타냅니다.</p>
                    <ul>
                        <li><strong>Wh (와트시):</strong> 전력과 시간의 곱으로 실제 에너지량을 나타냅니다.</li>
                        <li><strong>효율 저하:</strong> 에너지량 감소는 전극 활성 물질의 손실을 의미합니다.</li>
                        <li><strong>열화 지표:</strong> 에너지 효율 변화는 배터리 열화의 중요한 지표입니다.</li>
                    </ul>
                </div>
                <div id="energyChart"></div>
            </div>

            <!-- 전압 프로파일 분석 -->
            <div class="chart-container full-width">
                <div class="chart-title">📊 사이클별 전압 프로파일</div>
                <div class="chart-description">
                    <h4>전압 프로파일 분석</h4>
                    <p>SOC(State of Charge)에 따른 전압 변화 곡선을 통해 배터리의 내부 상태를 상세히 분석할 수 있습니다.</p>
                    <ul>
                        <li><strong>SOC (State of Charge):</strong> 배터리의 충전 상태를 백분율로 나타냅니다 (0% = 완전 방전, 100% = 완전 충전).</li>
                        <li><strong>전압 곡선:</strong> 각 사이클의 전압 프로파일을 비교하여 열화 정도를 파악할 수 있습니다.</li>
                        <li><strong>분석 방법:</strong> 아래에서 비교할 사이클을 선택하여 전압 특성 변화를 관찰하세요.</li>
                    </ul>
                </div>
                <div class="controls">
                    <h3>분석할 사이클을 선택하세요:</h3>
                    <div class="cycle-selector" id="cycleSelector">
                        <!-- 동적으로 생성됨 -->
                    </div>
                </div>
                <div id="voltageProfileChart"></div>
            </div>

            <!-- 데이터 테이블 -->
            <div class="data-table">
                <h3>📋 사이클별 상세 데이터 (완전한 사이클만)</h3>
                <div class="chart-description">
                    <h4>데이터 해석 가이드</h4>
                    <ul>
                        <li><strong>방전 용량:</strong> 해당 사이클에서 실제로 방출된 전기량 (mAh)</li>
                        <li><strong>용량 유지율:</strong> 초기 용량 대비 현재 용량의 비율 (%)</li>
                        <li><strong>평균 전압:</strong> 방전 과정에서의 평균 전압 (V)</li>
                        <li><strong>평균 전류:</strong> 방전 과정에서의 평균 전류 (mA)</li>
                        <li><strong>평균 온도:</strong> 방전 과정에서의 평균 온도 (℃) - 현재 데이터 없음</li>
                        <li><strong>에너지:</strong> 방출된 총 에너지량 (Wh)</li>
                        <li><strong>참고:</strong> 9번째 사이클은 진행 도중 정지되어 제외됨</li>
                    </ul>
                </div>
                <div id="dataTable">
                    <!-- 동적으로 생성됨 -->
                </div>
            </div>
        </div>
    </div>

    <script>
        // 배터리 데이터 (JSON에서 직접 포함)
        const batteryData = {battery_data_json};

        let selectedCycles = [];

        // 대시보드 초기화
        function initializeDashboard() {
            createSummaryStats();
            createCapacityChart();
            createVoltageChart();
            createTemperatureChart();
            createEnergyChart();
            createCycleSelector();
            createVoltageProfileChart();
            createDataTable();
        }

        // 요약 통계 생성
        function createSummaryStats() {
            const stats = batteryData.summary_stats;
            const statsGrid = document.getElementById('statsGrid');
            
            const statsConfig = [
                { 
                    icon: 'fas fa-sync-alt', 
                    title: '완전한 사이클 수', 
                    value: stats.total_cycles, 
                    unit: '회',
                    description: '완전히 완료된 충방전 사이클 수'
                },
                { 
                    icon: 'fas fa-battery-full', 
                    title: '초기 용량', 
                    value: stats.initial_capacity_mah.toFixed(1), 
                    unit: 'mAh',
                    description: '첫 번째 사이클에서의 방전 용량'
                },
                { 
                    icon: 'fas fa-battery-quarter', 
                    title: '최종 용량', 
                    value: stats.final_capacity_mah.toFixed(1), 
                    unit: 'mAh',
                    description: '마지막 완전한 사이클의 방전 용량'
                },
                { 
                    icon: 'fas fa-arrow-down', 
                    title: '용량 손실', 
                    value: stats.capacity_loss_mah.toFixed(1), 
                    unit: 'mAh',
                    description: '초기 대비 감소한 용량'
                },
                { 
                    icon: 'fas fa-percentage', 
                    title: '용량 손실률', 
                    value: stats.capacity_loss_percent.toFixed(2), 
                    unit: '%',
                    description: '초기 용량 대비 손실 비율'
                },
                { 
                    icon: 'fas fa-bolt', 
                    title: '평균 전압', 
                    value: stats.avg_voltage_v.toFixed(3), 
                    unit: 'V',
                    description: '완전한 사이클들의 평균 방전 전압'
                },
                { 
                    icon: 'fas fa-thermometer-half', 
                    title: '최대 온도', 
                    value: stats.max_temp_c ? stats.max_temp_c.toFixed(1) : 'N/A', 
                    unit: '℃',
                    description: '측정된 최고 온도'
                },
                { 
                    icon: 'fas fa-thermometer-quarter', 
                    title: '최소 온도', 
                    value: stats.min_temp_c ? stats.min_temp_c.toFixed(1) : 'N/A', 
                    unit: '℃',
                    description: '측정된 최저 온도'
                }
            ];

            statsGrid.innerHTML = statsConfig.map(stat => `
                <div class="stat-card">
                    <i class="${stat.icon}"></i>
                    <h3>${stat.title}</h3>
                    <div class="value">${stat.value} ${stat.unit}</div>
                    <div class="description">${stat.description}</div>
                </div>
            `).join('');
        }

        // 용량 열화 차트
        function createCapacityChart() {
            const cycleData = batteryData.cycle_data;
            
            const trace1 = {
                x: cycleData.map(d => d.cycle),
                y: cycleData.map(d => d.discharge_capacity_mah),
                type: 'scatter',
                mode: 'lines+markers',
                name: '방전 용량 (mAh)',
                line: { color: '#1f77b4', width: 3 },
                marker: { size: 6 }
            };

            const trace2 = {
                x: cycleData.map(d => d.cycle),
                y: cycleData.map(d => d.capacity_retention_percent),
                type: 'scatter',
                mode: 'lines+markers',
                name: '용량 유지율 (%)',
                yaxis: 'y2',
                line: { color: '#ff7f0e', width: 3 },
                marker: { size: 6 }
            };

            const layout = {
                title: '배터리 용량 열화 분석 (완전한 사이클만)',
                xaxis: { title: '사이클 수' },
                yaxis: { title: '방전 용량 (mAh)', side: 'left' },
                yaxis2: { title: '용량 유지율 (%)', side: 'right', overlaying: 'y' },
                hovermode: 'x unified',
                template: 'plotly_white',
                height: 500
            };

            Plotly.newPlot('capacityChart', [trace1, trace2], layout);
        }

        // 전압 분석 차트
        function createVoltageChart() {
            const cycleData = batteryData.cycle_data;
            
            const trace = {
                x: cycleData.map(d => d.cycle),
                y: cycleData.map(d => d.avg_voltage_v),
                type: 'scatter',
                mode: 'lines+markers',
                name: '평균 전압 (V)',
                line: { color: '#2ca02c', width: 3 },
                marker: { size: 6 }
            };

            const layout = {
                title: '사이클별 평균 전압 변화 (완전한 사이클만)',
                xaxis: { title: '사이클 수' },
                yaxis: { title: '평균 전압 (V)' },
                hovermode: 'x unified',
                template: 'plotly_white',
                height: 400
            };

            Plotly.newPlot('voltageChart', [trace], layout);
        }

        // 온도 분석 차트
        function createTemperatureChart() {
            const cycleData = batteryData.cycle_data.filter(d => d.avg_temp_c !== null && d.avg_temp_c !== 0);
            
            if (cycleData.length === 0) {
                document.getElementById('temperatureChart').innerHTML = '<p style="text-align: center; color: #7f8c8d; padding: 50px; font-size: 1.1em;">🌡️ 온도 데이터가 기록되지 않았습니다.<br><br>고율 충방전 시 온도 모니터링이 중요하나,<br>현재 데이터에서는 온도 정보를 확인할 수 없습니다.<br><br>9번째 사이클이 정지된 것은 과열 때문일 가능성이 높습니다.</p>';
                return;
            }
            
            const trace = {
                x: cycleData.map(d => d.cycle),
                y: cycleData.map(d => d.avg_temp_c),
                type: 'scatter',
                mode: 'lines+markers',
                name: '평균 온도 (℃)',
                line: { color: '#d62728', width: 3 },
                marker: { size: 6 }
            };

            const layout = {
                title: '사이클별 평균 온도 변화',
                xaxis: { title: '사이클 수' },
                yaxis: { title: '평균 온도 (℃)' },
                hovermode: 'x unified',
                template: 'plotly_white',
                height: 400
            };

            Plotly.newPlot('temperatureChart', [trace], layout);
        }

        // 에너지 효율 차트
        function createEnergyChart() {
            const cycleData = batteryData.cycle_data;
            
            const trace = {
                x: cycleData.map(d => d.cycle),
                y: cycleData.map(d => d.energy_wh),
                type: 'scatter',
                mode: 'lines+markers',
                name: '에너지 (Wh)',
                line: { color: '#9467bd', width: 3 },
                marker: { size: 6 }
            };

            const layout = {
                title: '사이클별 에너지 변화 (완전한 사이클만)',
                xaxis: { title: '사이클 수' },
                yaxis: { title: '에너지 (Wh)' },
                hovermode: 'x unified',
                template: 'plotly_white',
                height: 400
            };

            Plotly.newPlot('energyChart', [trace], layout);
        }

        // 사이클 선택기 생성
        function createCycleSelector() {
            const availableCycles = batteryData.voltage_profiles.map(p => p.cycle);
            const selector = document.getElementById('cycleSelector');
            
            selectedCycles = availableCycles.slice(0, 5); // 처음 5개 선택
            
            selector.innerHTML = availableCycles.map(cycle => `
                <label class="cycle-checkbox ${selectedCycles.includes(cycle) ? 'checked' : ''}">
                    <input type="checkbox" value="${cycle}" ${selectedCycles.includes(cycle) ? 'checked' : ''} 
                           onchange="toggleCycle(${cycle})">
                    사이클 ${cycle}
                </label>
            `).join('');
        }

        // 사이클 토글
        function toggleCycle(cycle) {
            if (selectedCycles.includes(cycle)) {
                selectedCycles = selectedCycles.filter(c => c !== cycle);
            } else {
                selectedCycles.push(cycle);
            }
            
            // 체크박스 스타일 업데이트
            const checkbox = document.querySelector(`input[value="${cycle}"]`);
            const label = checkbox.parentElement;
            if (selectedCycles.includes(cycle)) {
                label.classList.add('checked');
            } else {
                label.classList.remove('checked');
            }
            
            createVoltageProfileChart();
        }

        // 전압 프로파일 차트
        function createVoltageProfileChart() {
            const colors = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd', '#8c564b', '#e377c2', '#7f7f7f'];
            const traces = [];
            
            selectedCycles.forEach((cycle, index) => {
                const profile = batteryData.voltage_profiles.find(p => p.cycle === cycle);
                if (profile) {
                    traces.push({
                        x: profile.soc,
                        y: profile.voltage,
                        type: 'scatter',
                        mode: 'lines',
                        name: `사이클 ${cycle}`,
                        line: { color: colors[index % colors.length], width: 2 }
                    });
                }
            });

            const layout = {
                title: '사이클별 전압 프로파일 (SOC vs 전압) - 완전한 사이클만',
                xaxis: { title: 'SOC (%)' },
                yaxis: { title: '전압 (V)' },
                hovermode: 'x unified',
                template: 'plotly_white',
                height: 500
            };

            Plotly.newPlot('voltageProfileChart', traces, layout);
        }

        // 데이터 테이블 생성
        function createDataTable() {
            const cycleData = batteryData.cycle_data;
            const table = document.getElementById('dataTable');
            
            table.innerHTML = `
                <table>
                    <thead>
                        <tr>
                            <th>사이클</th>
                            <th>방전 용량 (mAh)</th>
                            <th>용량 유지율 (%)</th>
                            <th>평균 전압 (V)</th>
                            <th>평균 전류 (mA)</th>
                            <th>평균 온도 (℃)</th>
                            <th>에너지 (Wh)</th>
                        </tr>
                    </thead>
                    <tbody>
                        ${cycleData.map(d => `
                            <tr>
                                <td>${d.cycle}</td>
                                <td>${d.discharge_capacity_mah.toFixed(1)}</td>
                                <td>${d.capacity_retention_percent.toFixed(2)}</td>
                                <td>${d.avg_voltage_v.toFixed(3)}</td>
                                <td>${d.avg_current_ma.toFixed(1)}</td>
                                <td>${d.avg_temp_c ? d.avg_temp_c.toFixed(1) : 'N/A'}</td>
                                <td>${d.energy_wh.toFixed(3)}</td>
                            </tr>
                        `).join('')}
                    </tbody>
                </table>
            `;
        }

        // 페이지 로드 시 대시보드 초기화
        window.addEventListener('load', initializeDashboard);
    </script>
</body>
</html>'''
        
        # JSON 데이터를 HTML에 삽입
        battery_data_json = json.dumps(battery_data, ensure_ascii=False, indent=2)
        html_content = html_template.replace('{battery_data_json}', battery_data_json)
        
        # 수정된 HTML 파일 생성
        output_path = os.path.join(os.path.dirname(__file__), '배터리_분석_대시보드_최종.html')
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        print(f"9번째 사이클을 제외한 최종 HTML 대시보드 생성 완료: {output_path}")
        return True
        
    except Exception as e:
        print(f"최종 대시보드 생성 중 오류 발생: {str(e)}")
        return False

if __name__ == "__main__":
    create_corrected_dashboard()
