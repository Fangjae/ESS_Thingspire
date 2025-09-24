import pandas as pd
import numpy as np
import json
import os
from datetime import datetime

def convert_battery_data_without_incomplete_cycle():
    """9번째 사이클을 제외한 배터리 CSV 데이터를 JSON으로 변환"""
    
    # CSV 파일 경로
    csv_path = r"C:\Users\thingspire\Desktop\박창재\Cursor AI\ESS\배터리 자료\cycle에 따른 열화\cycle에 따른 열화\11. 2C 충방전\2C 충방전.csv"
    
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
        
        # 데이터 전처리
        numeric_columns = ['Voltage(V)', 'Current(mA)', 'Capacity(mAh)', 'Power(mW)', 
                          'wattHour(Wh)', 'Temp(℃)', 'CurCycle', 'TotCycle']
        
        for col in numeric_columns:
            if col in df.columns:
                df[col] = pd.to_numeric(df[col], errors='coerce')
        
        # 시간 컬럼 처리
        if 'StepTime(sec)' in df.columns:
            df['StepTime(sec)'] = pd.to_numeric(df['StepTime(sec)'], errors='coerce')
        if 'TotTime(sec)' in df.columns:
            df['TotTime(sec)'] = pd.to_numeric(df['TotTime(sec)'], errors='coerce')
        
        # 9번째 사이클 제외 (진행 도중 정지된 사이클)
        print("9번째 사이클 제외 중...")
        df = df[df['CurCycle'] != 9]
        
        # 사이클별 데이터 집계
        cycle_stats = []
        
        for cycle in sorted(df['CurCycle'].unique()):
            if pd.isna(cycle):
                continue
                
            cycle_df = df[df['CurCycle'] == cycle]
            
            # 충전/방전 구분
            charge_data = cycle_df[cycle_df['Current(mA)'] > 0]
            discharge_data = cycle_df[cycle_df['Current(mA)'] < 0]
            
            if len(discharge_data) > 0:
                # 방전 용량 (음수이므로 절댓값)
                discharge_capacity = abs(discharge_data['Capacity(mAh)'].max() - discharge_data['Capacity(mAh)'].min())
                # 평균 전압
                avg_voltage = discharge_data['Voltage(V)'].mean()
                # 평균 전류
                avg_current = abs(discharge_data['Current(mA)'].mean())
                # 평균 온도
                avg_temp = discharge_data['Temp(℃)'].mean() if 'Temp(℃)' in discharge_data.columns else None
                
                cycle_stats.append({
                    'cycle': int(cycle),
                    'discharge_capacity_mah': float(discharge_capacity),
                    'avg_voltage_v': float(avg_voltage),
                    'avg_current_ma': float(avg_current),
                    'avg_temp_c': float(avg_temp) if not pd.isna(avg_temp) else None,
                    'energy_wh': float(discharge_data['wattHour(Wh)'].max() - discharge_data['wattHour(Wh)'].min())
                })
        
        cycle_data = pd.DataFrame(cycle_stats)
        
        if len(cycle_data) > 0:
            # 용량 유지율 계산 (첫 번째 사이클 대비)
            initial_capacity = cycle_data['discharge_capacity_mah'].iloc[0]
            cycle_data['capacity_retention_percent'] = (cycle_data['discharge_capacity_mah'] / initial_capacity) * 100
            
            # 저항 계산 (전압 강하 기반)
            cycle_data['internal_resistance_mohm'] = (
                (cycle_data['avg_voltage_v'].iloc[0] - cycle_data['avg_voltage_v']) / 
                (cycle_data['avg_current_ma'] / 1000) * 1000
            )
        
        # 요약 통계 계산
        summary_stats = {}
        if len(cycle_data) > 0:
            initial_capacity = cycle_data['discharge_capacity_mah'].iloc[0]
            final_capacity = cycle_data['discharge_capacity_mah'].iloc[-1]
            capacity_loss = initial_capacity - final_capacity
            capacity_loss_percent = (capacity_loss / initial_capacity) * 100
            
            summary_stats = {
                'total_cycles': len(cycle_data),
                'initial_capacity_mah': float(initial_capacity),
                'final_capacity_mah': float(final_capacity),
                'capacity_loss_mah': float(capacity_loss),
                'capacity_loss_percent': float(capacity_loss_percent),
                'avg_voltage_v': float(cycle_data['avg_voltage_v'].mean()),
                'max_temp_c': float(cycle_data['avg_temp_c'].max()) if 'avg_temp_c' in cycle_data.columns and not cycle_data['avg_temp_c'].isna().all() else None,
                'min_temp_c': float(cycle_data['avg_temp_c'].min()) if 'avg_temp_c' in cycle_data.columns and not cycle_data['avg_temp_c'].isna().all() else None
            }
        
        # 전압 프로파일 데이터 준비 (처음 5개 사이클, 9번째 제외)
        voltage_profiles = []
        available_cycles = sorted(cycle_data['cycle'].unique())[:5]
        
        for cycle in available_cycles:
            cycle_df = df[df['CurCycle'] == cycle]
            discharge_data = cycle_df[cycle_df['Current(mA)'] < 0]
            
            if len(discharge_data) > 0:
                # SOC 계산 (용량 기반)
                capacity_range = discharge_data['Capacity(mAh)'].max() - discharge_data['Capacity(mAh)'].min()
                soc = ((discharge_data['Capacity(mAh)'] - discharge_data['Capacity(mAh)'].min()) / capacity_range) * 100
                
                voltage_profiles.append({
                    'cycle': int(cycle),
                    'soc': soc.tolist(),
                    'voltage': discharge_data['Voltage(V)'].tolist()
                })
        
        # JSON 데이터 구성
        json_data = {
            'summary_stats': summary_stats,
            'cycle_data': cycle_data.to_dict('records'),
            'voltage_profiles': voltage_profiles,
            'generated_at': datetime.now().isoformat(),
            'note': '9번째 사이클은 진행 도중 정지되어 분석에서 제외됨'
        }
        
        # JSON 파일로 저장
        output_path = os.path.join(os.path.dirname(__file__), 'battery_data_corrected.json')
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(json_data, f, ensure_ascii=False, indent=2)
        
        print(f"수정된 데이터 변환 완료! JSON 파일 저장: {output_path}")
        print(f"총 {len(cycle_data)} 개의 완전한 사이클 데이터 처리됨 (9번째 사이클 제외)")
        print(f"분석된 사이클: {sorted(cycle_data['cycle'].unique())}")
        
        return True
        
    except Exception as e:
        print(f"데이터 변환 중 오류 발생: {str(e)}")
        return False

if __name__ == "__main__":
    convert_battery_data_without_incomplete_cycle()
