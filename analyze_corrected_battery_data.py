import pandas as pd
import numpy as np
import json
import os
from datetime import datetime

def analyze_corrected_battery_data():
    """첫 번째(SEI 형성)와 마지막(정지된) 사이클을 제외한 배터리 데이터 분석"""
    
    # CSV 파일 경로
    csv_path = r"C:\Users\thingspire\Desktop\박창재\Cursor AI\ESS\배터리 자료\2C 충방전_수정본.csv"
    
    try:
        # 인코딩 문제 해결을 위해 여러 인코딩 시도
        encodings = ['utf-8', 'cp949', 'euc-kr', 'latin-1']
        df = None
        
        for encoding in encodings:
            try:
                df = pd.read_csv(csv_path, encoding=encoding)
                print(f"데이터 로드 성공! (인코딩: {encoding})")
                break
            except UnicodeDecodeError:
                continue
        
        if df is None:
            print("데이터 로드 실패: 인코딩 문제")
            return False
        
        print(f"데이터 크기: {df.shape}")
        print(f"컬럼명: {df.columns.tolist()}")
        
        # 데이터 전처리
        numeric_columns = ['StepNo', 'StepTime(sec)', 'TotTime(sec)', 'Voltage(V)', 'Current(mA)', 
                          'Capacity(mAh)', 'Power(mW)', 'wattHour(Wh)', 'CurCycle', 'TotCycle',
                          'Avg. Crt', 'Avg. Vtg', 'Capa. Sum(mAh)', 'Char. Cap.(mAh)', 
                          'Dischar. Cap.(mAh)', 'WattHour. Sum(Wh)', 'Char. WattHour(Wh)', 
                          'DisChar. WattHour(Wh)', 'CV Time(sec)']
        
        for col in numeric_columns:
            if col in df.columns:
                df[col] = pd.to_numeric(df[col], errors='coerce')
        
        # 사이클 정보 확인
        available_cycles = sorted(df['CurCycle'].unique())
        print(f"사용 가능한 사이클: {available_cycles}")
        
        # 첫 번째 사이클(SEI 형성)과 마지막 사이클(정지된) 제외
        # 첫 번째 사이클: SEI 층 형성을 위한 특수 케이스
        # 마지막 사이클: 진행 도중 정지된 불완전한 사이클
        first_cycle = available_cycles[0]
        last_cycle = available_cycles[-1]
        
        print(f"제외할 사이클: 첫 번째 사이클 {first_cycle} (SEI 형성), 마지막 사이클 {last_cycle} (진행 도중 정지)")
        
        # 분석할 사이클만 선택 (2번째부터 마지막-1번째까지)
        analysis_cycles = available_cycles[1:-1]
        print(f"분석할 사이클: {analysis_cycles}")
        
        # 분석할 사이클 데이터만 필터링
        df_analysis = df[df['CurCycle'].isin(analysis_cycles)]
        
        # 사이클별 데이터 집계
        cycle_stats = []
        
        for cycle in analysis_cycles:
            cycle_df = df_analysis[df_analysis['CurCycle'] == cycle]
            
            # 충전/방전 구분
            charge_data = cycle_df[cycle_df['Current(mA)'] > 0]
            discharge_data = cycle_df[cycle_df['Current(mA)'] < 0]
            
            if len(discharge_data) > 0:
                # 기본 통계
                discharge_capacity = abs(discharge_data['Capacity(mAh)'].max() - discharge_data['Capacity(mAh)'].min())
                avg_voltage = discharge_data['Voltage(V)'].mean()
                avg_current = abs(discharge_data['Current(mA)'].mean())
                max_voltage = discharge_data['Voltage(V)'].max()
                min_voltage = discharge_data['Voltage(V)'].min()
                energy_wh = discharge_data['wattHour(Wh)'].max() - discharge_data['wattHour(Wh)'].min()
                
                # 전력 통계
                avg_power = discharge_data['Power(mW)'].mean()
                max_power = discharge_data['Power(mW)'].max()
                min_power = discharge_data['Power(mW)'].min()
                
                # 시간 통계
                total_time = discharge_data['TotTime(sec)'].max() - discharge_data['TotTime(sec)'].min()
                step_time = discharge_data['StepTime(sec)'].sum()
                
                # 추가 통계 (새로운 컬럼들)
                avg_crt = discharge_data['Avg. Crt'].mean() if 'Avg. Crt' in discharge_data.columns else None
                avg_vtg = discharge_data['Avg. Vtg'].mean() if 'Avg. Vtg' in discharge_data.columns else None
                capa_sum = discharge_data['Capa. Sum(mAh)'].max() - discharge_data['Capa. Sum(mAh)'].min() if 'Capa. Sum(mAh)' in discharge_data.columns else None
                char_cap = discharge_data['Char. Cap.(mAh)'].max() - discharge_data['Char. Cap.(mAh)'].min() if 'Char. Cap.(mAh)' in discharge_data.columns else None
                dischar_cap = discharge_data['Dischar. Cap.(mAh)'].max() - discharge_data['Dischar. Cap.(mAh)'].min() if 'Dischar. Cap.(mAh)' in discharge_data.columns else None
                wh_sum = discharge_data['WattHour. Sum(Wh)'].max() - discharge_data['WattHour. Sum(Wh)'].min() if 'WattHour. Sum(Wh)' in discharge_data.columns else None
                char_wh = discharge_data['Char. WattHour(Wh)'].max() - discharge_data['Char. WattHour(Wh)'].min() if 'Char. WattHour(Wh)' in discharge_data.columns else None
                dischar_wh = discharge_data['DisChar. WattHour(Wh)'].max() - discharge_data['DisChar. WattHour(Wh)'].min() if 'DisChar. WattHour(Wh)' in discharge_data.columns else None
                cv_time = discharge_data['CV Time(sec)'].sum() if 'CV Time(sec)' in discharge_data.columns else None
                
                cycle_stats.append({
                    'cycle': int(cycle),
                    'discharge_capacity_mah': float(discharge_capacity),
                    'avg_voltage_v': float(avg_voltage),
                    'max_voltage_v': float(max_voltage),
                    'min_voltage_v': float(min_voltage),
                    'avg_current_ma': float(avg_current),
                    'energy_wh': float(energy_wh),
                    'avg_power_mw': float(avg_power),
                    'max_power_mw': float(max_power),
                    'min_power_mw': float(min_power),
                    'total_time_sec': float(total_time),
                    'step_time_sec': float(step_time),
                    'avg_crt_ma': float(avg_crt) if not pd.isna(avg_crt) else None,
                    'avg_vtg_v': float(avg_vtg) if not pd.isna(avg_vtg) else None,
                    'capa_sum_mah': float(capa_sum) if not pd.isna(capa_sum) else None,
                    'char_cap_mah': float(char_cap) if not pd.isna(char_cap) else None,
                    'dischar_cap_mah': float(dischar_cap) if not pd.isna(dischar_cap) else None,
                    'wh_sum_wh': float(wh_sum) if not pd.isna(wh_sum) else None,
                    'char_wh_wh': float(char_wh) if not pd.isna(char_wh) else None,
                    'dischar_wh_wh': float(dischar_wh) if not pd.isna(dischar_wh) else None,
                    'cv_time_sec': float(cv_time) if not pd.isna(cv_time) else None
                })
        
        cycle_data = pd.DataFrame(cycle_stats)
        
        if len(cycle_data) > 0:
            # 용량 유지율 계산 (첫 번째 분석 사이클 대비)
            initial_capacity = cycle_data['discharge_capacity_mah'].iloc[0]
            cycle_data['capacity_retention_percent'] = (cycle_data['discharge_capacity_mah'] / initial_capacity) * 100
            
            # 저항 계산 (전압 강하 기반)
            cycle_data['internal_resistance_mohm'] = (
                (cycle_data['avg_voltage_v'].iloc[0] - cycle_data['avg_voltage_v']) / 
                (cycle_data['avg_current_ma'] / 1000) * 1000
            )
            
            # 효율 계산
            cycle_data['efficiency_percent'] = (cycle_data['energy_wh'] / cycle_data['energy_wh'].iloc[0]) * 100
        
        # 요약 통계 계산
        summary_stats = {}
        if len(cycle_data) > 0:
            initial_capacity = cycle_data['discharge_capacity_mah'].iloc[0]
            final_capacity = cycle_data['discharge_capacity_mah'].iloc[-1]
            capacity_loss = initial_capacity - final_capacity
            capacity_loss_percent = (capacity_loss / initial_capacity) * 100
            
            summary_stats = {
                'total_cycles': len(cycle_data),
                'excluded_first_cycle': int(first_cycle),
                'excluded_last_cycle': int(last_cycle),
                'analysis_cycles': [int(c) for c in analysis_cycles],
                'initial_capacity_mah': float(initial_capacity),
                'final_capacity_mah': float(final_capacity),
                'capacity_loss_mah': float(capacity_loss),
                'capacity_loss_percent': float(capacity_loss_percent),
                'avg_voltage_v': float(cycle_data['avg_voltage_v'].mean()),
                'max_voltage_v': float(cycle_data['max_voltage_v'].max()),
                'min_voltage_v': float(cycle_data['min_voltage_v'].min()),
                'avg_current_ma': float(cycle_data['avg_current_ma'].mean()),
                'avg_power_mw': float(cycle_data['avg_power_mw'].mean()),
                'total_energy_wh': float(cycle_data['energy_wh'].sum()),
                'avg_efficiency_percent': float(cycle_data['efficiency_percent'].mean()),
                'total_test_time_hours': float(cycle_data['total_time_sec'].sum() / 3600)
            }
        
        # 전압 프로파일 데이터 준비 (분석 사이클 중 처음 5개)
        voltage_profiles = []
        available_cycles_for_profile = analysis_cycles[:5]
        
        for cycle in available_cycles_for_profile:
            cycle_df = df_analysis[df_analysis['CurCycle'] == cycle]
            discharge_data = cycle_df[cycle_df['Current(mA)'] < 0]
            
            if len(discharge_data) > 0:
                # SOC 계산 (용량 기반)
                capacity_range = discharge_data['Capacity(mAh)'].max() - discharge_data['Capacity(mAh)'].min()
                soc = ((discharge_data['Capacity(mAh)'] - discharge_data['Capacity(mAh)'].min()) / capacity_range) * 100
                
                voltage_profiles.append({
                    'cycle': int(cycle),
                    'soc': soc.tolist(),
                    'voltage': discharge_data['Voltage(V)'].tolist(),
                    'current': discharge_data['Current(mA)'].tolist(),
                    'power': discharge_data['Power(mW)'].tolist()
                })
        
        # 전력 프로파일 데이터
        power_profiles = []
        for cycle in available_cycles_for_profile:
            cycle_df = df_analysis[df_analysis['CurCycle'] == cycle]
            discharge_data = cycle_df[cycle_df['Current(mA)'] < 0]
            
            if len(discharge_data) > 0:
                capacity_range = discharge_data['Capacity(mAh)'].max() - discharge_data['Capacity(mAh)'].min()
                soc = ((discharge_data['Capacity(mAh)'] - discharge_data['Capacity(mAh)'].min()) / capacity_range) * 100
                
                power_profiles.append({
                    'cycle': int(cycle),
                    'soc': soc.tolist(),
                    'power': discharge_data['Power(mW)'].tolist(),
                    'current': discharge_data['Current(mA)'].tolist()
                })
        
        # JSON 데이터 구성
        json_data = {
            'summary_stats': summary_stats,
            'cycle_data': cycle_data.to_dict('records'),
            'voltage_profiles': voltage_profiles,
            'power_profiles': power_profiles,
            'generated_at': datetime.now().isoformat(),
            'note': '첫 번째 사이클(SEI 형성)과 마지막 사이클(정지된)을 제외한 정확한 분석',
            'exclusion_reason': {
                'first_cycle': 'SEI 층 형성을 위한 특수 케이스 (과충방전, 천천히 진행)',
                'last_cycle': '진행 도중 정지된 불완전한 사이클'
            },
            'columns_analyzed': list(df.columns)
        }
        
        # JSON 파일로 저장
        output_path = os.path.join(os.path.dirname(__file__), 'battery_data_corrected_analysis.json')
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(json_data, f, ensure_ascii=False, indent=2)
        
        print(f"수정된 데이터 분석 완료! JSON 파일 저장: {output_path}")
        print(f"총 {len(cycle_data)} 개의 정상 사이클 데이터 처리됨")
        print(f"분석된 컬럼 수: {len(df.columns)}")
        print(f"분석된 사이클: {analysis_cycles}")
        print(f"제외된 사이클: 첫 번째 {first_cycle} (SEI 형성), 마지막 {last_cycle} (정지)")
        
        return True
        
    except Exception as e:
        print(f"데이터 분석 중 오류 발생: {str(e)}")
        return False

if __name__ == "__main__":
    analyze_corrected_battery_data()
