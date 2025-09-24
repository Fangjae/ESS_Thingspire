import pandas as pd
import numpy as np
import json
import os
import glob
from pathlib import Path

class BatteryPerformanceAnalyzer:
    """배터리 성능 분석 클래스"""
    
    def __init__(self, data_folder):
        self.data_folder = data_folder
        self.battery_data = {}
        self.performance_summary = {}
        
    def load_all_battery_data(self):
        """모든 배터리 데이터 파일 로드"""
        print("🔋 배터리 데이터 파일 로드 중...")
        
        # Excel 파일들 찾기
        excel_files = glob.glob(os.path.join(self.data_folder, "*.xlsx"))
        
        for file_path in excel_files:
            filename = os.path.basename(file_path)
            print(f"  📁 처리 중: {filename}")
            
            try:
                # 파일명에서 조건 파싱
                conditions = self.parse_filename(filename)
                
                # Excel 파일 읽기
                df = pd.read_excel(file_path)
                
                # 데이터 전처리
                processed_data = self.preprocess_data(df, conditions)
                
                # 데이터 저장
                key = f"{conditions['rate']}C_{conditions['temp']}C"
                self.battery_data[key] = {
                    'filename': filename,
                    'conditions': conditions,
                    'raw_data': df.to_dict(orient='records'),
                    'processed_data': processed_data
                }
                
                print(f"    ✅ 성공: {key}")
                
            except Exception as e:
                print(f"    ❌ 오류: {filename} - {str(e)}")
                
        print(f"📊 총 {len(self.battery_data)}개 파일 로드 완료")
        
    def parse_filename(self, filename):
        """파일명에서 실험 조건 파싱"""
        # 예: 20240902_KG_Temp_1C_DCHG_60degC_LMH.018.xlsx
        # 예: 20240903_KG_Temp_0.2C_DCHG_-10degC_LMH.001.xlsx
        
        conditions = {
            'date': filename.split('_')[0],
            'rate': None,
            'temp': None,
            'type': 'DCHG'  # 방전
        }
        
        # 충방전 속도 추출
        if 'Temp_1C_' in filename:
            conditions['rate'] = '1'
        elif 'Temp_0.2C_' in filename:
            conditions['rate'] = '0.2'
        else:
            # 다른 패턴 시도
            import re
            rate_match = re.search(r'Temp_([0-9.]+)C_', filename)
            if rate_match:
                conditions['rate'] = rate_match.group(1)
        
        # 온도 추출
        import re
        temp_match = re.search(r'([+-]?[0-9]+)degC', filename)
        if temp_match:
            conditions['temp'] = temp_match.group(1)
                
        return conditions
        
    def preprocess_data(self, df, conditions):
        """데이터 전처리 및 성능 지표 계산"""
        # 컬럼명 확인 및 정규화
        df_processed = df.copy()
        
        # 일반적인 컬럼명 매핑
        column_mapping = {
            'CurCycle': 'cycle',
            'Voltage(V)': 'voltage',
            'Current(mA)': 'current',
            'Capacity(mAh)': 'capacity',
            'Power(mW)': 'power',
            'wattHour(Wh)': 'energy',
            'Temp(℃)': 'temperature',
            'Dischar. Cap.(mAh)': 'discharge_capacity',
            'Char. Cap.(mAh)': 'charge_capacity',
            'StepTime(sec)': 'step_time',
            'TotTime(sec)': 'total_time'
        }
        
        # 컬럼명 정규화
        for old_col, new_col in column_mapping.items():
            if old_col in df_processed.columns:
                df_processed[new_col] = df_processed[old_col]
                
        # 사이클별 성능 지표 계산
        cycle_performance = []
        
        if 'cycle' in df_processed.columns:
            for cycle_num in sorted(df_processed['cycle'].unique()):
                cycle_df = df_processed[df_processed['cycle'] == cycle_num].copy()
                
                if not cycle_df.empty:
                    # 방전 용량 계산
                    discharge_capacity = cycle_df['discharge_capacity'].max() if 'discharge_capacity' in cycle_df.columns else 0
                    
                    # 전압 특성
                    avg_voltage = cycle_df['voltage'].mean() if 'voltage' in cycle_df.columns else 0
                    min_voltage = cycle_df['voltage'].min() if 'voltage' in cycle_df.columns else 0
                    max_voltage = cycle_df['voltage'].max() if 'voltage' in cycle_df.columns else 0
                    
                    # 전류 특성
                    avg_current = cycle_df['current'].mean() if 'current' in cycle_df.columns else 0
                    
                    # 에너지 특성
                    energy = cycle_df['energy'].max() if 'energy' in cycle_df.columns else 0
                    
                    # 온도 특성
                    avg_temp = cycle_df['temperature'].mean() if 'temperature' in cycle_df.columns else float(conditions['temp'])
                    
                    cycle_performance.append({
                        'cycle': cycle_num,
                        'discharge_capacity_mah': discharge_capacity,
                        'avg_voltage_v': avg_voltage,
                        'min_voltage_v': min_voltage,
                        'max_voltage_v': max_voltage,
                        'avg_current_ma': avg_current,
                        'energy_wh': energy,
                        'avg_temp_c': avg_temp,
                        'voltage_range_v': max_voltage - min_voltage
                    })
        
        # 전체 성능 요약
        if cycle_performance:
            initial_capacity = cycle_performance[0]['discharge_capacity_mah']
            final_capacity = cycle_performance[-1]['discharge_capacity_mah']
            
            summary = {
                'total_cycles': len(cycle_performance),
                'initial_capacity_mah': initial_capacity,
                'final_capacity_mah': final_capacity,
                'capacity_retention_percent': (final_capacity / initial_capacity * 100) if initial_capacity > 0 else 0,
                'capacity_loss_mah': initial_capacity - final_capacity,
                'capacity_loss_percent': ((initial_capacity - final_capacity) / initial_capacity * 100) if initial_capacity > 0 else 0,
                'avg_voltage_v': np.mean([c['avg_voltage_v'] for c in cycle_performance]),
                'avg_energy_wh': np.mean([c['energy_wh'] for c in cycle_performance]),
                'avg_temp_c': np.mean([c['avg_temp_c'] for c in cycle_performance])
            }
        else:
            summary = {}
            
        return {
            'cycle_performance': cycle_performance,
            'summary': summary
        }
        
    def calculate_performance_comparison(self):
        """성능 비교 분석"""
        print("📊 성능 비교 분석 중...")
        
        comparison_data = {
            'by_temperature': {},
            'by_rate': {},
            'combined_analysis': {}
        }
        
        # 온도별 분석
        temp_groups = {}
        rate_groups = {}
        
        for key, data in self.battery_data.items():
            conditions = data['conditions']
            summary = data['processed_data']['summary']
            
            temp = conditions['temp']
            rate = conditions['rate']
            
            # 온도별 그룹화
            if temp not in temp_groups:
                temp_groups[temp] = []
            temp_groups[temp].append({
                'rate': rate,
                'summary': summary,
                'key': key
            })
            
            # 충방전 속도별 그룹화
            if rate not in rate_groups:
                rate_groups[rate] = []
            rate_groups[rate].append({
                'temp': temp,
                'summary': summary,
                'key': key
            })
        
        # 온도별 성능 비교
        for temp, group_data in temp_groups.items():
            comparison_data['by_temperature'][temp] = {
                'rates': [d['rate'] for d in group_data],
                'capacity_retention': [d['summary'].get('capacity_retention_percent', 0) for d in group_data],
                'avg_voltage': [d['summary'].get('avg_voltage_v', 0) for d in group_data],
                'avg_energy': [d['summary'].get('avg_energy_wh', 0) for d in group_data]
            }
        
        # 충방전 속도별 성능 비교
        for rate, group_data in rate_groups.items():
            comparison_data['by_rate'][rate] = {
                'temperatures': [d['temp'] for d in group_data],
                'capacity_retention': [d['summary'].get('capacity_retention_percent', 0) for d in group_data],
                'avg_voltage': [d['summary'].get('avg_voltage_v', 0) for d in group_data],
                'avg_energy': [d['summary'].get('avg_energy_wh', 0) for d in group_data]
            }
        
        # 종합 분석
        all_conditions = []
        for key, data in self.battery_data.items():
            conditions = data['conditions']
            summary = data['processed_data']['summary']
            
            all_conditions.append({
                'rate': conditions['rate'],
                'temp': conditions['temp'],
                'capacity_retention': summary.get('capacity_retention_percent', 0),
                'capacity_loss': summary.get('capacity_loss_percent', 0),
                'avg_voltage': summary.get('avg_voltage_v', 0),
                'avg_energy': summary.get('avg_energy_wh', 0),
                'total_cycles': summary.get('total_cycles', 0)
            })
        
        comparison_data['combined_analysis'] = all_conditions
        
        self.performance_summary = comparison_data
        print("✅ 성능 비교 분석 완료")
        
    def save_analysis_results(self, output_path):
        """분석 결과 저장"""
        print("💾 분석 결과 저장 중...")
        
        # 모든 데이터를 JSON으로 저장
        full_data = {
            'battery_data': self.battery_data,
            'performance_summary': self.performance_summary,
            'analysis_info': {
                'total_files': len(self.battery_data),
                'temperatures': list(set([data['conditions']['temp'] for data in self.battery_data.values()])),
                'rates': list(set([data['conditions']['rate'] for data in self.battery_data.values()])),
                'analysis_date': pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S')
            }
        }
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(full_data, f, ensure_ascii=False, indent=2, default=str)
            
        print(f"✅ 분석 결과 저장 완료: {output_path}")

def main():
    """메인 실행 함수"""
    # 데이터 폴더 경로
    data_folder = r"C:\Users\thingspire\Desktop\박창재\Cursor AI\ESS\배터리 자료\20240902_KG_Temp_1C_DCHG_60degC_LMH.018"
    output_path = r"C:\Users\thingspire\Desktop\박창재\Cursor AI\ESS\battery_performance_analysis.json"
    
    # 분석기 초기화
    analyzer = BatteryPerformanceAnalyzer(data_folder)
    
    # 데이터 로드 및 분석
    analyzer.load_all_battery_data()
    analyzer.calculate_performance_comparison()
    analyzer.save_analysis_results(output_path)
    
    print("\n🎉 배터리 성능 분석 완료!")
    print(f"📁 분석된 파일 수: {len(analyzer.battery_data)}")
    print(f"💾 결과 파일: {output_path}")

if __name__ == "__main__":
    main()
