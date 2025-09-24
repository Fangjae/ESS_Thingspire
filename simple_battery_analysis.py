import pandas as pd
import numpy as np
import json
import os

def analyze_battery_file(file_path, filename):
    """단일 배터리 파일 분석"""
    print(f"📁 분석 중: {filename}")
    
    try:
        # Excel 파일 읽기 (헤더를 자동으로 찾기)
        df = pd.read_excel(file_path, header=None)
        
        # 실제 데이터가 시작되는 행 찾기
        data_start_row = None
        for i, row in df.iterrows():
            if any('CurCycle' in str(cell) or 'Cycle' in str(cell) for cell in row if pd.notna(cell)):
                data_start_row = i
                break
        
        if data_start_row is not None:
            # 헤더를 data_start_row로 설정하고 다시 읽기
            df = pd.read_excel(file_path, header=data_start_row)
            print(f"  📊 데이터 크기: {df.shape}")
            print(f"  📋 컬럼: {list(df.columns)}")
            
            # 파일명에서 조건 파싱
            if 'Temp_1C_' in filename:
                rate = '1'
            elif 'Temp_0.2C_' in filename:
                rate = '0.2'
            else:
                rate = 'unknown'
            
            if '-10degC' in filename:
                temp = '-10'
            elif '20degC' in filename:
                temp = '20'
            elif '60degC' in filename:
                temp = '60'
            else:
                temp = 'unknown'
            
            # 기본 통계 계산
            summary = {
                'filename': filename,
                'rate': rate,
                'temp': temp,
                'total_rows': len(df),
                'columns': list(df.columns)
            }
            
            # 사이클 정보가 있다면
            cycle_cols = [col for col in df.columns if 'Cycle' in str(col)]
            if cycle_cols:
                cycle_col = cycle_cols[0]
                cycles = df[cycle_col].dropna().unique()
                summary['total_cycles'] = len(cycles)
                summary['cycle_range'] = f"{min(cycles)}-{max(cycles)}" if len(cycles) > 0 else "N/A"
            
            # 용량 정보가 있다면
            capacity_cols = [col for col in df.columns if 'Cap' in str(col) and 'mAh' in str(col)]
            if capacity_cols:
                capacity_col = capacity_cols[0]
                capacities = df[capacity_col].dropna()
                if len(capacities) > 0:
                    summary['max_capacity'] = capacities.max()
                    summary['min_capacity'] = capacities.min()
                    summary['avg_capacity'] = capacities.mean()
            
            # 전압 정보가 있다면
            voltage_cols = [col for col in df.columns if 'Voltage' in str(col) or 'V)' in str(col)]
            if voltage_cols:
                voltage_col = voltage_cols[0]
                voltages = df[voltage_col].dropna()
                if len(voltages) > 0:
                    summary['max_voltage'] = voltages.max()
                    summary['min_voltage'] = voltages.min()
                    summary['avg_voltage'] = voltages.mean()
            
            # 전류 정보가 있다면
            current_cols = [col for col in df.columns if 'Current' in str(col) or 'mA)' in str(col)]
            if current_cols:
                current_col = current_cols[0]
                currents = df[current_col].dropna()
                if len(currents) > 0:
                    summary['max_current'] = currents.max()
                    summary['min_current'] = currents.min()
                    summary['avg_current'] = currents.mean()
            
            print(f"  ✅ 완료: {rate}C_{temp}C")
            return summary
            
        else:
            print(f"  ⚠️ 데이터 헤더를 찾을 수 없음")
            return None
            
    except Exception as e:
        print(f"  ❌ 오류: {str(e)}")
        return None

def create_simple_dashboard(battery_data):
    """간단한 대시보드 생성"""
    print("🎨 대시보드 생성 중...")
    
    # 온도별, 속도별 그룹화
    temp_groups = {}
    rate_groups = {}
    
    for key, data in battery_data.items():
        temp = data['temp']
        rate = data['rate']
        
        if temp not in temp_groups:
            temp_groups[temp] = []
        temp_groups[temp].append(data)
        
        if rate not in rate_groups:
            rate_groups[rate] = []
        rate_groups[rate].append(data)
    
    # HTML 대시보드 생성
    html_content = f"""
<!DOCTYPE html>
<html lang="ko">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>배터리 성능 비교 대시보드</title>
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
            max-width: 1600px;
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
            grid-template-columns: repeat(auto-fit, minmax(400px, 1fr));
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
            height: 300px;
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
        .temp-hot {{ background: #f8d7da; color: #721c24; }}
        
        .rate-low {{ background: #fff3cd; color: #856404; }}
        .rate-high {{ background: #f8d7da; color: #721c24; }}
        
        .metric {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 15px 0;
            border-bottom: 1px solid #ecf0f1;
        }}
        
        .metric:last-child {{
            border-bottom: none;
        }}
        
        .metric-label {{
            font-weight: 500;
            color: #34495e;
        }}
        
        .metric-value {{
            font-weight: bold;
            font-size: 1.2em;
            color: #2c3e50;
        }}
        
        .alert {{
            background: #d1ecf1;
            border: 1px solid #bee5eb;
            color: #0c5460;
            padding: 15px;
            border-radius: 10px;
            margin: 15px 0;
        }}
        
        .footer {{
            background: #2c3e50;
            color: white;
            padding: 20px;
            text-align: center;
            font-size: 0.9em;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🔋 배터리 성능 비교 대시보드</h1>
            <p>온도와 충방전 속도별 배터리 성능 분석</p>
        </div>

        <div class="summary-stats">
            <div class="stat-card">
                <div class="stat-number">{len(battery_data)}</div>
                <div class="stat-label">분석된 조건</div>
            </div>
            <div class="stat-card">
                <div class="stat-number">{len(temp_groups)}</div>
                <div class="stat-label">온도 조건</div>
            </div>
            <div class="stat-card">
                <div class="stat-number">{len(rate_groups)}</div>
                <div class="stat-label">충방전 속도</div>
            </div>
            <div class="stat-card">
                <div class="stat-number">2024</div>
                <div class="stat-label">실험 연도</div>
            </div>
        </div>

        <div class="dashboard-grid">
            <!-- 온도별 성능 비교 -->
            <div class="card">
                <h3>🌡️ 온도별 성능 비교</h3>
                <div class="chart-container">
                    <canvas id="temperatureChart"></canvas>
                </div>
                <div class="alert">
                    <strong>📊 분석:</strong> 온도가 배터리 성능에 미치는 영향 분석
                </div>
            </div>

            <!-- 충방전 속도별 성능 비교 -->
            <div class="card">
                <h3>⚡ 충방전 속도별 성능 비교</h3>
                <div class="chart-container">
                    <canvas id="rateChart"></canvas>
                </div>
                <div class="alert">
                    <strong>📊 분석:</strong> 충방전 속도가 배터리 수명에 미치는 영향
                </div>
            </div>

            <!-- 상세 비교 테이블 -->
            <div class="card">
                <h3>📋 상세 성능 비교</h3>
                <table class="comparison-table">
                    <thead>
                        <tr>
                            <th>조건</th>
                            <th>온도(°C)</th>
                            <th>속도(C)</th>
                            <th>최대용량(mAh)</th>
                            <th>평균전압(V)</th>
                            <th>사이클수</th>
                        </tr>
                    </thead>
                    <tbody>
"""
    
    # 테이블 데이터 추가
    for key, data in battery_data.items():
        temp_class = ""
        if data['temp'] == '-10':
            temp_class = "temp-cold"
        elif data['temp'] == '20':
            temp_class = "temp-normal"
        elif data['temp'] == '60':
            temp_class = "temp-hot"
        
        rate_class = ""
        if data['rate'] == '0.2':
            rate_class = "rate-low"
        elif data['rate'] == '1':
            rate_class = "rate-high"
        
        max_capacity = data.get('max_capacity', 0)
        avg_voltage = data.get('avg_voltage', 0)
        total_cycles = data.get('total_cycles', 0)
        
        html_content += f"""
                        <tr class="{temp_class} {rate_class}">
                            <td>{key}</td>
                            <td>{data['temp']}</td>
                            <td>{data['rate']}</td>
                            <td>{max_capacity:.0f if max_capacity else 'N/A'}</td>
                            <td>{avg_voltage:.2f if avg_voltage else 'N/A'}</td>
                            <td>{total_cycles if total_cycles else 'N/A'}</td>
                        </tr>
"""
    
    html_content += """
                    </tbody>
                </table>
            </div>

            <!-- 성능 요약 -->
            <div class="card">
                <h3>📊 성능 요약</h3>
"""
    
    # 성능 요약 추가
    for key, data in battery_data.items():
        html_content += f"""
                <div class="metric">
                    <span class="metric-label">{key}</span>
                    <span class="metric-value">{data.get('max_capacity', 0):.0f}mAh</span>
                </div>
"""
    
    html_content += """
            </div>
        </div>

        <div class="footer">
            <p>🔋 배터리 성능 비교 분석 대시보드 | 생성일: 2025년 1월</p>
            <p>🔧 분석 도구: Python, Pandas | 📊 데이터: 온도/충방전속도별 배터리 실험 데이터</p>
        </div>
    </div>

    <script>
        // 온도별 성능 차트
        const tempCtx = document.getElementById('temperatureChart').getContext('2d');
        new Chart(tempCtx, {
            type: 'bar',
            data: {
                labels: ['-10°C', '20°C', '60°C'],
                datasets: [{
                    label: '최대 용량 (mAh)',
                    data: [
"""
    
    # 온도별 데이터 추가
    temp_data = {}
    for key, data in battery_data.items():
        temp = data['temp']
        if temp not in temp_data:
            temp_data[temp] = []
        temp_data[temp].append(data.get('max_capacity', 0))
    
    for temp in ['-10', '20', '60']:
        if temp in temp_data:
            avg_capacity = np.mean(temp_data[temp]) if temp_data[temp] else 0
            html_content += f"{avg_capacity:.0f},"
        else:
            html_content += "0,"
    
    html_content += """
                    ],
                    backgroundColor: ['#3498db', '#2ecc71', '#e74c3c'],
                    borderRadius: 5
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        display: false
                    }
                },
                scales: {
                    y: {
                        beginAtZero: true,
                        title: {
                            display: true,
                            text: '용량 (mAh)'
                        }
                    }
                }
            }
        });

        // 충방전 속도별 성능 차트
        const rateCtx = document.getElementById('rateChart').getContext('2d');
        new Chart(rateCtx, {
            type: 'bar',
            data: {
                labels: ['0.2C', '1C'],
                datasets: [{
                    label: '평균 용량 (mAh)',
                    data: [
"""
    
    # 충방전 속도별 데이터 추가
    rate_data = {}
    for key, data in battery_data.items():
        rate = data['rate']
        if rate not in rate_data:
            rate_data[rate] = []
        rate_data[rate].append(data.get('max_capacity', 0))
    
    for rate in ['0.2', '1']:
        if rate in rate_data:
            avg_capacity = np.mean(rate_data[rate]) if rate_data[rate] else 0
            html_content += f"{avg_capacity:.0f},"
        else:
            html_content += "0,"
    
    html_content += """
                    ],
                    backgroundColor: ['#f39c12', '#e74c3c'],
                    borderRadius: 5
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        display: false
                    }
                },
                scales: {
                    y: {
                        beginAtZero: true,
                        title: {
                            display: true,
                            text: '용량 (mAh)'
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
    print("🔋 배터리 성능 분석 시작...")
    
    data_folder = r"C:\Users\thingspire\Desktop\박창재\Cursor AI\ESS\배터리 자료\20240902_KG_Temp_1C_DCHG_60degC_LMH.018"
    
    # 샘플 파일들만 분석
    sample_files = [
        "20240902_KG_Temp_1C_DCHG_-10degC_LMH.001.xlsx",
        "20240902_KG_Temp_1C_DCHG_20degC_LMH.020.xlsx", 
        "20240902_KG_Temp_1C_DCHG_60degC_LMH.018.xlsx",
        "20240903_KG_Temp_0.2C_DCHG_-10degC_LMH.001.xlsx",
        "20240903_KG_Temp_0.2C_DCHG_20degC_LMH.020.xlsx",
        "20240903_KG_Temp_0.2C_DCHG_60degC_LMH.018.xlsx"
    ]
    
    battery_data = {}
    
    for filename in sample_files:
        file_path = os.path.join(data_folder, filename)
        if os.path.exists(file_path):
            result = analyze_battery_file(file_path, filename)
            if result:
                key = f"{result['rate']}C_{result['temp']}C"
                battery_data[key] = result
        else:
            print(f"❌ 파일 없음: {filename}")
    
    if battery_data:
        print(f"✅ {len(battery_data)}개 조건 분석 완료")
        
        # 대시보드 생성
        html_content = create_simple_dashboard(battery_data)
        
        # HTML 파일 저장
        output_path = r"C:\Users\thingspire\Desktop\박창재\Cursor AI\ESS\배터리_성능_비교_대시보드.html"
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        print(f"🎉 대시보드 생성 완료: {output_path}")
        
        # JSON 데이터도 저장
        json_path = r"C:\Users\thingspire\Desktop\박창재\Cursor AI\ESS\battery_simple_analysis.json"
        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump(battery_data, f, ensure_ascii=False, indent=2, default=str)
        
        print(f"💾 분석 데이터 저장: {json_path}")
        
        # 브라우저에서 열기
        import webbrowser
        webbrowser.open(output_path)
        
    else:
        print("❌ 분석할 데이터가 없습니다.")

if __name__ == "__main__":
    main()
