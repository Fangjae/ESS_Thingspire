import json
import os

def create_corrected_comprehensive_dashboard():
    """첫 번째(SEI 형성)와 마지막(정지된) 사이클을 제외한 정확한 HTML 대시보드 생성"""
    
    # 수정된 JSON 데이터 로드
    json_path = os.path.join(os.path.dirname(__file__), 'battery_data_corrected_analysis.json')
    
    try:
        with open(json_path, 'r', encoding='utf-8') as f:
            battery_data = json.load(f)
        
        # HTML 템플릿 (수정된 분석)
        html_template = '''<!DOCTYPE html>
<html lang="ko">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>🔋 배터리 정확한 분석 대시보드</title>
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
            max-width: 1600px;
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

        .data-info {
            background: #e8f5e8;
            border: 1px solid #4caf50;
            color: #2e7d32;
            padding: 15px;
            border-radius: 10px;
            margin-bottom: 20px;
            text-align: center;
        }

        .data-info i {
            margin-right: 8px;
        }

        .exclusion-info {
            background: #fff3cd;
            border: 1px solid #ffeaa7;
            color: #856404;
            padding: 20px;
            border-radius: 10px;
            margin-bottom: 20px;
        }

        .exclusion-info h4 {
            color: #856404;
            margin-bottom: 15px;
            font-size: 1.2em;
        }

        .exclusion-info ul {
            list-style: none;
            padding: 0;
        }

        .exclusion-info li {
            padding: 8px 0;
            border-bottom: 1px solid #ffeaa7;
            display: flex;
            justify-content: space-between;
        }

        .exclusion-info li:last-child {
            border-bottom: none;
        }

        .exclusion-info .label {
            font-weight: 500;
            color: #856404;
        }

        .exclusion-info .value {
            color: #d32f2f;
            font-weight: 600;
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

        .chart-grid-3 {
            display: grid;
            grid-template-columns: 1fr 1fr 1fr;
            gap: 20px;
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
            font-size: 0.9em;
        }

        th, td {
            padding: 8px;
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
            .chart-grid, .chart-grid-3 {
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
            <h1>🔋 배터리 정확한 분석 대시보드</h1>
            <p>2C 충방전 조건에서의 정확한 배터리 성능 분석</p>
        </div>

        <!-- 데이터 정보 -->
        <div class="data-info">
            <i class="fas fa-info-circle"></i>
            <strong>정확한 분석:</strong> SEI 형성 사이클과 정지된 사이클을 제외한 7개 정상 사이클 분석
        </div>

        <!-- 제외된 사이클 정보 -->
        <div class="exclusion-info">
            <h4>🚫 분석에서 제외된 사이클</h4>
            <ul>
                <li><span class="label">첫 번째 사이클 (사이클 1):</span> <span class="value">SEI 층 형성을 위한 특수 케이스</span></li>
                <li><span class="label">제외 이유:</span> <span class="value">과충방전, 천천히 진행되는 특수한 조건</span></li>
                <li><span class="label">마지막 사이클 (사이클 9):</span> <span class="value">진행 도중 정지된 불완전한 사이클</span></li>
                <li><span class="label">제외 이유:</span> <span class="value">배터리 극한 상태로 인한 조기 정지</span></li>
            </ul>
        </div>

        <!-- 테스트 조건 정보 -->
        <div class="test-info">
            <h3>📋 정확한 테스트 조건 및 환경</h3>
            <ul>
                <li><span class="label">테스트 조건:</span> <span class="value">2C 충방전</span></li>
                <li><span class="label">분석 사이클 수:</span> <span class="value">7회 (사이클 2-8)</span></li>
                <li><span class="label">제외된 사이클:</span> <span class="value">사이클 1 (SEI 형성), 사이클 9 (정지)</span></li>
                <li><span class="label">초기 용량 (사이클 2):</span> <span class="value">4,671.9 mAh</span></li>
                <li><span class="label">최종 용량 (사이클 8):</span> <span class="value">1,504.0 mAh</span></li>
                <li><span class="label">용량 손실률:</span> <span class="value">67.8%</span></li>
                <li><span class="label">평균 전압:</span> <span class="value">3.387 V</span></li>
                <li><span class="label">총 테스트 시간:</span> <span class="value">약 15.4시간</span></li>
            </ul>
        </div>

        <div id="dashboard">
            <!-- 요약 통계 -->
            <div class="stats-grid" id="statsGrid">
                <!-- 동적으로 생성됨 -->
            </div>

            <!-- 분석 요약 -->
            <div class="analysis-summary">
                <h3>📊 정확한 분석 결과 요약</h3>
                <div class="summary-grid">
                    <div class="summary-item">
                        <h4>🔋 정확한 용량 열화 특성</h4>
                        <p>SEI 형성과 정지 사이클을 제외한 7개 정상 사이클에서 67.8%의 용량 손실이 관찰되었습니다. 이는 실제 배터리 성능 열화를 정확히 반영합니다.</p>
                    </div>
                    <div class="summary-item">
                        <h4>⚡ 전압 및 전력 특성</h4>
                        <p>정상 사이클들에서의 전압과 전력 특성을 분석하여 배터리의 실제 성능 변화를 파악했습니다.</p>
                    </div>
                    <div class="summary-item">
                        <h4>⏱️ 시간 및 효율 분석</h4>
                        <p>정상 사이클들의 시간 특성과 효율을 분석하여 배터리 열화에 따른 성능 변화를 정량적으로 평가했습니다.</p>
                    </div>
                    <div class="summary-item">
                        <h4>📈 신뢰할 수 있는 데이터</h4>
                        <p>특수 케이스와 불완전한 사이클을 제외하여 배터리의 실제 성능을 정확히 평가할 수 있는 신뢰할 수 있는 데이터입니다.</p>
                    </div>
                </div>
            </div>

            <!-- 용량 열화 분석 -->
            <div class="chart-container full-width">
                <div class="chart-title">📉 정확한 용량 열화 분석</div>
                <div class="chart-description">
                    <h4>정확한 용량 열화의 다차원 분석</h4>
                    <p>SEI 형성과 정지 사이클을 제외한 정상 사이클들에서의 용량 열화를 분석합니다.</p>
                    <ul>
                        <li><strong>방전 용량 (파란선):</strong> 각 정상 사이클에서 실제로 방출된 전기량</li>
                        <li><strong>용량 유지율 (주황선):</strong> 첫 번째 정상 사이클(사이클 2) 대비 현재 용량의 비율</li>
                        <li><strong>효율 (보라선):</strong> 에너지 효율의 변화 추이</li>
                        <li><strong>분석 의미:</strong> 실제 배터리 성능 열화를 정확히 반영한 분석</li>
                    </ul>
                </div>
                <div id="capacityChart"></div>
            </div>

            <!-- 전압 및 전력 분석 -->
            <div class="chart-grid">
                <div class="chart-container">
                    <div class="chart-title">⚡ 전압 특성 분석</div>
                    <div class="chart-description">
                        <h4>정상 사이클의 전압 특성</h4>
                        <ul>
                            <li><strong>평균 전압:</strong> 각 정상 사이클의 평균 방전 전압</li>
                            <li><strong>최대/최소 전압:</strong> 전압 범위의 변화</li>
                            <li><strong>전압 안정성:</strong> 사이클별 전압 일관성</li>
                        </ul>
                    </div>
                    <div id="voltageChart"></div>
                </div>
                <div class="chart-container">
                    <div class="chart-title">🔌 전력 특성 분석</div>
                    <div class="chart-description">
                        <h4>정상 사이클의 전력 특성</h4>
                        <ul>
                            <li><strong>평균 전력:</strong> 각 정상 사이클의 평균 전력</li>
                            <li><strong>최대/최소 전력:</strong> 전력 범위의 변화</li>
                            <li><strong>전력 효율:</strong> 전력 출력의 안정성</li>
                        </ul>
                    </div>
                    <div id="powerChart"></div>
                </div>
            </div>

            <!-- 시간 및 효율 분석 -->
            <div class="chart-grid">
                <div class="chart-container">
                    <div class="chart-title">⏱️ 시간 특성 분석</div>
                    <div class="chart-description">
                        <h4>정상 사이클의 시간 특성</h4>
                        <ul>
                            <li><strong>총 시간:</strong> 각 정상 사이클의 총 소요 시간</li>
                            <li><strong>단계 시간:</strong> 단계별 소요 시간</li>
                            <li><strong>시간 효율:</strong> 시간 대비 성능</li>
                        </ul>
                    </div>
                    <div id="timeChart"></div>
                </div>
                <div class="chart-container">
                    <div class="chart-title">📊 효율 분석</div>
                    <div class="chart-description">
                        <h4>정상 사이클의 효율 특성</h4>
                        <ul>
                            <li><strong>에너지 효율:</strong> 에너지 출력 효율</li>
                            <li><strong>용량 효율:</strong> 용량 활용 효율</li>
                            <li><strong>전력 효율:</strong> 전력 변환 효율</li>
                        </ul>
                    </div>
                    <div id="efficiencyChart"></div>
                </div>
            </div>

            <!-- 전압 프로파일 분석 -->
            <div class="chart-container full-width">
                <div class="chart-title">📊 정상 사이클별 전압 프로파일</div>
                <div class="chart-description">
                    <h4>정상 사이클의 전압 프로파일 분석</h4>
                    <p>SOC(State of Charge)에 따른 전압 변화 곡선을 통해 정상 사이클들의 내부 상태를 분석합니다.</p>
                    <ul>
                        <li><strong>SOC (State of Charge):</strong> 배터리의 충전 상태를 백분율로 나타냅니다</li>
                        <li><strong>전압 곡선:</strong> 각 정상 사이클의 전압 프로파일을 비교하여 열화 정도를 파악</li>
                        <li><strong>분석 방법:</strong> 아래에서 비교할 사이클을 선택하여 전압 특성 변화를 관찰</li>
                    </ul>
                </div>
                <div class="controls">
                    <h3>분석할 정상 사이클을 선택하세요:</h3>
                    <div class="cycle-selector" id="cycleSelector">
                        <!-- 동적으로 생성됨 -->
                    </div>
                </div>
                <div id="voltageProfileChart"></div>
            </div>

            <!-- 전력 프로파일 분석 -->
            <div class="chart-container full-width">
                <div class="chart-title">🔌 정상 사이클별 전력 프로파일</div>
                <div class="chart-description">
                    <h4>정상 사이클의 전력 프로파일 분석</h4>
                    <p>SOC에 따른 전력 변화 곡선을 통해 정상 사이클들의 전력 특성을 분석합니다.</p>
                    <ul>
                        <li><strong>전력 곡선:</strong> 각 정상 사이클의 전력 프로파일을 비교</li>
                        <li><strong>전력 안정성:</strong> 전력 출력의 일관성 분석</li>
                        <li><strong>효율 변화:</strong> 사이클별 전력 효율 변화</li>
                    </ul>
                </div>
                <div id="powerProfileChart"></div>
            </div>

            <!-- 데이터 테이블 -->
            <div class="data-table">
                <h3>📋 정상 사이클별 상세 데이터</h3>
                <div class="chart-description">
                    <h4>정확한 데이터 해석 가이드</h4>
                    <ul>
                        <li><strong>기본 특성:</strong> 용량, 전압, 전류, 전력, 에너지</li>
                        <li><strong>전압 범위:</strong> 최대/최소 전압, 평균 전압</li>
                        <li><strong>전력 특성:</strong> 평균/최대/최소 전력</li>
                        <li><strong>시간 특성:</strong> 총 시간, 단계 시간</li>
                        <li><strong>효율 지표:</strong> 용량 유지율, 에너지 효율</li>
                        <li><strong>참고:</strong> 사이클 1(SEI 형성)과 사이클 9(정지)는 제외됨</li>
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
            createPowerChart();
            createTimeChart();
            createEfficiencyChart();
            createCycleSelector();
            createVoltageProfileChart();
            createPowerProfileChart();
            createDataTable();
        }

        // 요약 통계 생성
        function createSummaryStats() {
            const stats = batteryData.summary_stats;
            const statsGrid = document.getElementById('statsGrid');
            
            const statsConfig = [
                { 
                    icon: 'fas fa-sync-alt', 
                    title: '정상 사이클 수', 
                    value: stats.total_cycles, 
                    unit: '회',
                    description: '분석에 사용된 정상 사이클 수'
                },
                { 
                    icon: 'fas fa-battery-full', 
                    title: '초기 용량 (사이클 2)', 
                    value: stats.initial_capacity_mah.toFixed(1), 
                    unit: 'mAh',
                    description: '첫 번째 정상 사이클의 방전 용량'
                },
                { 
                    icon: 'fas fa-battery-quarter', 
                    title: '최종 용량 (사이클 8)', 
                    value: stats.final_capacity_mah.toFixed(1), 
                    unit: 'mAh',
                    description: '마지막 정상 사이클의 방전 용량'
                },
                { 
                    icon: 'fas fa-arrow-down', 
                    title: '용량 손실률', 
                    value: stats.capacity_loss_percent.toFixed(2), 
                    unit: '%',
                    description: '정상 사이클에서의 용량 손실 비율'
                },
                { 
                    icon: 'fas fa-bolt', 
                    title: '평균 전압', 
                    value: stats.avg_voltage_v.toFixed(3), 
                    unit: 'V',
                    description: '정상 사이클들의 평균 방전 전압'
                },
                { 
                    icon: 'fas fa-plug', 
                    title: '평균 전력', 
                    value: stats.avg_power_mw.toFixed(1), 
                    unit: 'mW',
                    description: '정상 사이클들의 평균 전력'
                },
                { 
                    icon: 'fas fa-chart-line', 
                    title: '평균 효율', 
                    value: stats.avg_efficiency_percent.toFixed(2), 
                    unit: '%',
                    description: '정상 사이클들의 평균 효율'
                },
                { 
                    icon: 'fas fa-clock', 
                    title: '총 테스트 시간', 
                    value: stats.total_test_time_hours.toFixed(1), 
                    unit: '시간',
                    description: '정상 사이클들의 총 소요 시간'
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

            const trace3 = {
                x: cycleData.map(d => d.cycle),
                y: cycleData.map(d => d.efficiency_percent),
                type: 'scatter',
                mode: 'lines+markers',
                name: '효율 (%)',
                yaxis: 'y3',
                line: { color: '#9467bd', width: 3 },
                marker: { size: 6 }
            };

            const layout = {
                title: '정상 사이클의 용량 열화 및 효율 분석',
                xaxis: { title: '사이클 수' },
                yaxis: { title: '방전 용량 (mAh)', side: 'left' },
                yaxis2: { title: '용량 유지율 (%)', side: 'right', overlaying: 'y' },
                yaxis3: { title: '효율 (%)', side: 'right', overlaying: 'y', position: 0.85 },
                hovermode: 'x unified',
                template: 'plotly_white',
                height: 500
            };

            Plotly.newPlot('capacityChart', [trace1, trace2, trace3], layout);
        }

        // 전압 분석 차트
        function createVoltageChart() {
            const cycleData = batteryData.cycle_data;
            
            const trace1 = {
                x: cycleData.map(d => d.cycle),
                y: cycleData.map(d => d.avg_voltage_v),
                type: 'scatter',
                mode: 'lines+markers',
                name: '평균 전압 (V)',
                line: { color: '#2ca02c', width: 3 },
                marker: { size: 6 }
            };

            const trace2 = {
                x: cycleData.map(d => d.cycle),
                y: cycleData.map(d => d.max_voltage_v),
                type: 'scatter',
                mode: 'lines+markers',
                name: '최대 전압 (V)',
                line: { color: '#d62728', width: 2 },
                marker: { size: 4 }
            };

            const trace3 = {
                x: cycleData.map(d => d.cycle),
                y: cycleData.map(d => d.min_voltage_v),
                type: 'scatter',
                mode: 'lines+markers',
                name: '최소 전압 (V)',
                line: { color: '#ff7f0e', width: 2 },
                marker: { size: 4 }
            };

            const layout = {
                title: '정상 사이클의 전압 특성 분석',
                xaxis: { title: '사이클 수' },
                yaxis: { title: '전압 (V)' },
                hovermode: 'x unified',
                template: 'plotly_white',
                height: 400
            };

            Plotly.newPlot('voltageChart', [trace1, trace2, trace3], layout);
        }

        // 전력 분석 차트
        function createPowerChart() {
            const cycleData = batteryData.cycle_data;
            
            const trace1 = {
                x: cycleData.map(d => d.cycle),
                y: cycleData.map(d => d.avg_power_mw),
                type: 'scatter',
                mode: 'lines+markers',
                name: '평균 전력 (mW)',
                line: { color: '#9467bd', width: 3 },
                marker: { size: 6 }
            };

            const trace2 = {
                x: cycleData.map(d => d.cycle),
                y: cycleData.map(d => d.max_power_mw),
                type: 'scatter',
                mode: 'lines+markers',
                name: '최대 전력 (mW)',
                line: { color: '#e377c2', width: 2 },
                marker: { size: 4 }
            };

            const trace3 = {
                x: cycleData.map(d => d.cycle),
                y: cycleData.map(d => d.min_power_mw),
                type: 'scatter',
                mode: 'lines+markers',
                name: '최소 전력 (mW)',
                line: { color: '#8c564b', width: 2 },
                marker: { size: 4 }
            };

            const layout = {
                title: '정상 사이클의 전력 특성 분석',
                xaxis: { title: '사이클 수' },
                yaxis: { title: '전력 (mW)' },
                hovermode: 'x unified',
                template: 'plotly_white',
                height: 400
            };

            Plotly.newPlot('powerChart', [trace1, trace2, trace3], layout);
        }

        // 시간 분석 차트
        function createTimeChart() {
            const cycleData = batteryData.cycle_data;
            
            const trace1 = {
                x: cycleData.map(d => d.cycle),
                y: cycleData.map(d => d.total_time_sec / 60),
                type: 'scatter',
                mode: 'lines+markers',
                name: '총 시간 (분)',
                line: { color: '#17becf', width: 3 },
                marker: { size: 6 }
            };

            const trace2 = {
                x: cycleData.map(d => d.cycle),
                y: cycleData.map(d => d.step_time_sec / 60),
                type: 'scatter',
                mode: 'lines+markers',
                name: '단계 시간 (분)',
                line: { color: '#bcbd22', width: 3 },
                marker: { size: 6 }
            };

            const layout = {
                title: '정상 사이클의 시간 특성 분석',
                xaxis: { title: '사이클 수' },
                yaxis: { title: '시간 (분)' },
                hovermode: 'x unified',
                template: 'plotly_white',
                height: 400
            };

            Plotly.newPlot('timeChart', [trace1, trace2], layout);
        }

        // 효율 분석 차트
        function createEfficiencyChart() {
            const cycleData = batteryData.cycle_data;
            
            const trace1 = {
                x: cycleData.map(d => d.cycle),
                y: cycleData.map(d => d.efficiency_percent),
                type: 'scatter',
                mode: 'lines+markers',
                name: '에너지 효율 (%)',
                line: { color: '#ff7f0e', width: 3 },
                marker: { size: 6 }
            };

            const trace2 = {
                x: cycleData.map(d => d.cycle),
                y: cycleData.map(d => d.capacity_retention_percent),
                type: 'scatter',
                mode: 'lines+markers',
                name: '용량 유지율 (%)',
                line: { color: '#2ca02c', width: 3 },
                marker: { size: 6 }
            };

            const layout = {
                title: '정상 사이클의 효율 분석',
                xaxis: { title: '사이클 수' },
                yaxis: { title: '효율 (%)' },
                hovermode: 'x unified',
                template: 'plotly_white',
                height: 400
            };

            Plotly.newPlot('efficiencyChart', [trace1, trace2], layout);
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
            createPowerProfileChart();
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
                title: '정상 사이클별 전압 프로파일 (SOC vs 전압)',
                xaxis: { title: 'SOC (%)' },
                yaxis: { title: '전압 (V)' },
                hovermode: 'x unified',
                template: 'plotly_white',
                height: 500
            };

            Plotly.newPlot('voltageProfileChart', traces, layout);
        }

        // 전력 프로파일 차트
        function createPowerProfileChart() {
            const colors = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd', '#8c564b', '#e377c2', '#7f7f7f'];
            const traces = [];
            
            selectedCycles.forEach((cycle, index) => {
                const profile = batteryData.power_profiles.find(p => p.cycle === cycle);
                if (profile) {
                    traces.push({
                        x: profile.soc,
                        y: profile.power,
                        type: 'scatter',
                        mode: 'lines',
                        name: `사이클 ${cycle}`,
                        line: { color: colors[index % colors.length], width: 2 }
                    });
                }
            });

            const layout = {
                title: '정상 사이클별 전력 프로파일 (SOC vs 전력)',
                xaxis: { title: 'SOC (%)' },
                yaxis: { title: '전력 (mW)' },
                hovermode: 'x unified',
                template: 'plotly_white',
                height: 500
            };

            Plotly.newPlot('powerProfileChart', traces, layout);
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
                            <th>최대 전압 (V)</th>
                            <th>최소 전압 (V)</th>
                            <th>평균 전류 (mA)</th>
                            <th>평균 전력 (mW)</th>
                            <th>최대 전력 (mW)</th>
                            <th>최소 전력 (mW)</th>
                            <th>에너지 (Wh)</th>
                            <th>총 시간 (분)</th>
                            <th>효율 (%)</th>
                        </tr>
                    </thead>
                    <tbody>
                        ${cycleData.map(d => `
                            <tr>
                                <td>${d.cycle}</td>
                                <td>${d.discharge_capacity_mah.toFixed(1)}</td>
                                <td>${d.capacity_retention_percent.toFixed(2)}</td>
                                <td>${d.avg_voltage_v.toFixed(3)}</td>
                                <td>${d.max_voltage_v.toFixed(3)}</td>
                                <td>${d.min_voltage_v.toFixed(3)}</td>
                                <td>${d.avg_current_ma.toFixed(1)}</td>
                                <td>${d.avg_power_mw.toFixed(1)}</td>
                                <td>${d.max_power_mw.toFixed(1)}</td>
                                <td>${d.min_power_mw.toFixed(1)}</td>
                                <td>${d.energy_wh.toFixed(3)}</td>
                                <td>${(d.total_time_sec / 60).toFixed(1)}</td>
                                <td>${d.efficiency_percent.toFixed(2)}</td>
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
        output_path = os.path.join(os.path.dirname(__file__), '배터리_정확한_분석_대시보드.html')
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        print(f"정확한 분석 HTML 대시보드 생성 완료: {output_path}")
        return True
        
    except Exception as e:
        print(f"정확한 대시보드 생성 중 오류 발생: {str(e)}")
        return False

if __name__ == "__main__":
    create_corrected_comprehensive_dashboard()
