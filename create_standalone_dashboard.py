import json
import os

def create_standalone_dashboard():
    """JSON 데이터를 HTML에 직접 포함시켜 독립적인 대시보드 생성"""
    
    # JSON 데이터 로드
    json_path = os.path.join(os.path.dirname(__file__), 'battery_data.json')
    
    try:
        with open(json_path, 'r', encoding='utf-8') as f:
            battery_data = json.load(f)
        
        # HTML 템플릿
        html_template = '''<!DOCTYPE html>
<html lang="ko">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>🔋 배터리 열화 분석 대시보드</title>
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
            margin-bottom: 20px;
            text-align: center;
            border-bottom: 2px solid #3498db;
            padding-bottom: 10px;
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
            <p>2C 충방전 조건에서의 배터리 성능 분석</p>
        </div>

        <div id="dashboard">
            <!-- 요약 통계 -->
            <div class="stats-grid" id="statsGrid">
                <!-- 동적으로 생성됨 -->
            </div>

            <!-- 용량 열화 분석 -->
            <div class="chart-container full-width">
                <div class="chart-title">📉 용량 열화 분석</div>
                <div id="capacityChart"></div>
            </div>

            <!-- 전압 및 온도 분석 -->
            <div class="chart-grid">
                <div class="chart-container">
                    <div class="chart-title">⚡ 전압 분석</div>
                    <div id="voltageChart"></div>
                </div>
                <div class="chart-container">
                    <div class="chart-title">🌡️ 온도 분석</div>
                    <div id="temperatureChart"></div>
                </div>
            </div>

            <!-- 에너지 효율 분석 -->
            <div class="chart-container full-width">
                <div class="chart-title">🔋 에너지 효율 분석</div>
                <div id="energyChart"></div>
            </div>

            <!-- 전압 프로파일 분석 -->
            <div class="chart-container full-width">
                <div class="chart-title">📊 사이클별 전압 프로파일</div>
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
                <h3>📋 사이클별 상세 데이터</h3>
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
                {{ icon: 'fas fa-sync-alt', title: '총 사이클 수', value: stats.total_cycles, unit: '회' }},
                {{ icon: 'fas fa-battery-full', title: '초기 용량', value: stats.initial_capacity_mah.toFixed(1), unit: 'mAh' }},
                {{ icon: 'fas fa-battery-quarter', title: '최종 용량', value: stats.final_capacity_mah.toFixed(1), unit: 'mAh' }},
                {{ icon: 'fas fa-arrow-down', title: '용량 손실', value: stats.capacity_loss_mah.toFixed(1), unit: 'mAh' }},
                {{ icon: 'fas fa-percentage', title: '용량 손실률', value: stats.capacity_loss_percent.toFixed(2), unit: '%' }},
                {{ icon: 'fas fa-bolt', title: '평균 전압', value: stats.avg_voltage_v.toFixed(3), unit: 'V' }},
                {{ icon: 'fas fa-thermometer-half', title: '최대 온도', value: stats.max_temp_c ? stats.max_temp_c.toFixed(1) : 'N/A', unit: '℃' }},
                {{ icon: 'fas fa-thermometer-quarter', title: '최소 온도', value: stats.min_temp_c ? stats.min_temp_c.toFixed(1) : 'N/A', unit: '℃' }}
            ];

            statsGrid.innerHTML = statsConfig.map(stat => `
                <div class="stat-card">
                    <i class="${{stat.icon}}"></i>
                    <h3>${{stat.title}}</h3>
                    <div class="value">${{stat.value}} ${{stat.unit}}</div>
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
                line: {{ color: '#1f77b4', width: 3 }},
                marker: {{ size: 6 }}
            };

            const trace2 = {
                x: cycleData.map(d => d.cycle),
                y: cycleData.map(d => d.capacity_retention_percent),
                type: 'scatter',
                mode: 'lines+markers',
                name: '용량 유지율 (%)',
                yaxis: 'y2',
                line: {{ color: '#ff7f0e', width: 3 }},
                marker: {{ size: 6 }}
            };

            const layout = {
                title: '배터리 용량 열화 분석',
                xaxis: {{ title: '사이클 수' }},
                yaxis: {{ title: '방전 용량 (mAh)', side: 'left' }},
                yaxis2: {{ title: '용량 유지율 (%)', side: 'right', overlaying: 'y' }},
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
                line: {{ color: '#2ca02c', width: 3 }},
                marker: {{ size: 6 }}
            };

            const layout = {
                title: '사이클별 평균 전압 변화',
                xaxis: {{ title: '사이클 수' }},
                yaxis: {{ title: '평균 전압 (V)' }},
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
                document.getElementById('temperatureChart').innerHTML = '<p style="text-align: center; color: #7f8c8d; padding: 50px;">온도 데이터가 없습니다.</p>';
                return;
            }
            
            const trace = {
                x: cycleData.map(d => d.cycle),
                y: cycleData.map(d => d.avg_temp_c),
                type: 'scatter',
                mode: 'lines+markers',
                name: '평균 온도 (℃)',
                line: {{ color: '#d62728', width: 3 }},
                marker: {{ size: 6 }}
            };

            const layout = {
                title: '사이클별 평균 온도 변화',
                xaxis: {{ title: '사이클 수' }},
                yaxis: {{ title: '평균 온도 (℃)' }},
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
                line: {{ color: '#9467bd', width: 3 }},
                marker: {{ size: 6 }}
            };

            const layout = {
                title: '사이클별 에너지 변화',
                xaxis: {{ title: '사이클 수' }},
                yaxis: {{ title: '에너지 (Wh)' }},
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
                <label class="cycle-checkbox ${{selectedCycles.includes(cycle) ? 'checked' : ''}}">
                    <input type="checkbox" value="${{cycle}}" ${{selectedCycles.includes(cycle) ? 'checked' : ''}} 
                           onchange="toggleCycle(${{cycle}})">
                    사이클 ${{cycle}}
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
            const checkbox = document.querySelector(`input[value="${{cycle}}"]`);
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
                        name: `사이클 ${{cycle}}`,
                        line: {{ color: colors[index % colors.length], width: 2 }}
                    });
                }
            });

            const layout = {
                title: '사이클별 전압 프로파일 (SOC vs 전압)',
                xaxis: {{ title: 'SOC (%)' }},
                yaxis: {{ title: '전압 (V)' }},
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
                        ${{cycleData.map(d => `
                            <tr>
                                <td>${{d.cycle}}</td>
                                <td>${{d.discharge_capacity_mah.toFixed(1)}}</td>
                                <td>${{d.capacity_retention_percent.toFixed(2)}}</td>
                                <td>${{d.avg_voltage_v.toFixed(3)}}</td>
                                <td>${{d.avg_current_ma.toFixed(1)}}</td>
                                <td>${{d.avg_temp_c ? d.avg_temp_c.toFixed(1) : 'N/A'}}</td>
                                <td>${{d.energy_wh.toFixed(3)}}</td>
                            </tr>
                        `).join('')}}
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
        
        # 독립적인 HTML 파일 생성
        output_path = os.path.join(os.path.dirname(__file__), '배터리_분석_대시보드_독립.html')
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        print(f"독립적인 HTML 대시보드 생성 완료: {output_path}")
        return True
        
    except Exception as e:
        print(f"독립적인 대시보드 생성 중 오류 발생: {str(e)}")
        return False

if __name__ == "__main__":
    create_standalone_dashboard()
