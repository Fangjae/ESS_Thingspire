"""
ESS 전력요금 절감 분석 시스템
계절별 시간대별 전력요금 구조를 반영한 ESS 경제성 분석
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

# 한글 폰트 설정
plt.rcParams['font.family'] = 'DejaVu Sans'
plt.rcParams['axes.unicode_minus'] = False

class ESSTariffAnalyzer:
    """ESS 전력요금 절감 분석 클래스"""
    
    def __init__(self, data_file=None):
        """
        ESS 전력요금 분석기 초기화
        
        Args:
            data_file (str): 데이터 파일 경로
        """
        self.data_file = data_file or "accura_data_last2days_2025-09-15.xlsx"
        self.df = None
        self.df_1min = None
        
        # 계절별 시간대별 전력요금 구조 정의
        self.tariff_structure = {
            'summer': {  # 여름철 (6월 1일 ~ 8월 31일)
                'light_load': {'hours': [(22, 8)], 'price': 60.7},  # 경부하: 22:00~08:00
                'medium_load': {'hours': [(8, 11), (12, 13), (18, 22)], 'price': 95.0},  # 중간부하
                'peak_load': {'hours': [(11, 12), (13, 18)], 'price': 143.3}  # 최대부하
            },
            'spring_autumn': {  # 봄·가을철 (3월 1일 ~ 5월 31일, 9월 1일 ~ 10월 31일)
                'light_load': {'hours': [(22, 8)], 'price': 60.7},
                'medium_load': {'hours': [(8, 11), (12, 13), (18, 22)], 'price': 95.0},
                'peak_load': {'hours': [(11, 12), (13, 18)], 'price': 143.3}
            },
            'winter': {  # 겨울철 (11월 1일 ~ 익년 2월말일)
                'light_load': {'hours': [(22, 8)], 'price': 60.7},
                'medium_load': {'hours': [(8, 9), (12, 16), (19, 22)], 'price': 95.0},
                'peak_load': {'hours': [(9, 12), (16, 19)], 'price': 143.3}
            }
        }
        
        # ESS 파라미터
        self.ess_params = {
            'capacity_kwh': 200,  # ESS 용량 (kWh)
            'max_charge_kw': 100,  # 최대 충전 전력 (kW)
            'max_discharge_kw': 100,  # 최대 방전 전력 (kW)
            'charge_efficiency': 0.95,  # 충전 효율
            'discharge_efficiency': 0.95,  # 방전 효율
            'min_soc': 0.2,  # 최소 SoC (20%)
            'max_soc': 0.9,  # 최대 SoC (90%)
            'initial_soc': 0.5  # 초기 SoC (50%)
        }
        
        self.analysis_results = {}
        
    def load_data(self):
        """데이터 로드 및 전처리"""
        print("📊 데이터 로딩 중...")
        
        try:
            # Excel 파일에서 필요한 컬럼만 읽기
            usecols = ['_time', 'active_power_total']
            self.df = pd.read_excel(self.data_file, usecols=usecols, parse_dates=['_time'])
            
            # 컬럼명 정리
            self.df = self.df.rename(columns={
                '_time': 'time',
                'active_power_total': 'load'
            }).dropna(subset=['time', 'load'])
            
            # 시간 인덱스 설정
            self.df = self.df.set_index('time').sort_index()
            self.df['load'] = pd.to_numeric(self.df['load'], errors='coerce')
            self.df = self.df.dropna(subset=['load'])
            
            print(f"✅ 데이터 로드 완료: {len(self.df)}개 레코드")
            print(f"   기간: {self.df.index[0]} ~ {self.df.index[-1]}")
            
        except Exception as e:
            print(f"❌ 데이터 로드 실패: {e}")
            return False
            
        return True
    
    def resample_data(self, freq='1T'):
        """데이터 리샘플링"""
        print(f"🔄 데이터 리샘플링 ({freq})...")
        
        # 1분 간격으로 리샘플링
        self.df_1min = self.df.resample(freq).mean().interpolate()
        
        # 시간대 정보 추가
        self.df_1min['hour'] = self.df_1min.index.hour
        self.df_1min['date'] = self.df_1min.index.date
        
        print(f"✅ 리샘플링 완료: {len(self.df_1min)}개 포인트")
        
    def get_tariff_period(self, hour):
        """시간대별 전력요금 구간 반환"""
        if 22 <= hour or hour < 8:
            return 'light_load'
        elif (8 <= hour < 11) or (12 <= hour < 13) or (18 <= hour < 22):
            return 'medium_load'
        else:
            return 'peak_load'
    
    def get_tariff_price(self, hour, season='spring_autumn'):
        """시간대별 전력요금 반환"""
        period = self.get_tariff_period(hour)
        return self.tariff_structure[season][period]['price']
    
    def calculate_ess_operation(self, season='spring_autumn'):
        """ESS 운영 시뮬레이션"""
        print(f"🔋 ESS 운영 시뮬레이션 ({season})...")
        
        # 결과 저장용 DataFrame
        results = []
        
        # 일별로 분석
        for date in self.df_1min['date'].unique():
            daily_data = self.df_1min[self.df_1min['date'] == date].copy()
            
            # ESS 상태 초기화
            soc = self.ess_params['initial_soc'] * self.ess_params['capacity_kwh']  # kWh
            daily_charge_energy = 0
            daily_discharge_energy = 0
            daily_savings = 0
            
            for idx, row in daily_data.iterrows():
                hour = row['hour']
                load = row['load']
                tariff_price = self.get_tariff_price(hour, season)
                tariff_period = self.get_tariff_period(hour)
                
                # ESS 운영 전략
                if tariff_period == 'light_load':
                    # 경부하 시간: 충전
                    charge_power = min(
                        self.ess_params['max_charge_kw'],
                        (self.ess_params['max_soc'] * self.ess_params['capacity_kwh'] - soc) / (1/60)  # 1분당 충전 가능량
                    )
                    if charge_power > 0:
                        charge_energy = charge_power * (1/60) * self.ess_params['charge_efficiency']
                        soc += charge_energy
                        daily_charge_energy += charge_energy
                        
                elif tariff_period == 'peak_load':
                    # 최대부하 시간: 방전
                    discharge_power = min(
                        self.ess_params['max_discharge_kw'],
                        (soc - self.ess_params['min_soc'] * self.ess_params['capacity_kwh']) / (1/60)  # 1분당 방전 가능량
                    )
                    if discharge_power > 0:
                        discharge_energy = discharge_power * (1/60) / self.ess_params['discharge_efficiency']
                        soc -= discharge_energy
                        daily_discharge_energy += discharge_energy
                        
                        # 전력요금 절감 계산
                        savings = discharge_energy * tariff_price
                        daily_savings += savings
                
                results.append({
                    'datetime': idx,
                    'hour': hour,
                    'load': load,
                    'tariff_period': tariff_period,
                    'tariff_price': tariff_price,
                    'soc': soc,
                    'charge_energy': daily_charge_energy,
                    'discharge_energy': daily_discharge_energy,
                    'savings': daily_savings
                })
        
        results_df = pd.DataFrame(results)
        self.analysis_results[f'{season}_operation'] = results_df
        
        print(f"✅ ESS 운영 시뮬레이션 완료 ({season})")
        return results_df
    
    def calculate_economic_benefits(self):
        """경제성 분석"""
        print("💰 경제성 분석...")
        
        economic_results = []
        
        for season in ['summer', 'spring_autumn', 'winter']:
            if f'{season}_operation' not in self.analysis_results:
                continue
                
            operation_data = self.analysis_results[f'{season}_operation']
            
            # 일별 집계
            daily_summary = operation_data.groupby(operation_data['datetime'].dt.date).agg({
                'charge_energy': 'sum',
                'discharge_energy': 'sum',
                'savings': 'sum'
            }).reset_index()
            
            # 계절별 통계
            total_charge = daily_summary['charge_energy'].sum()
            total_discharge = daily_summary['discharge_energy'].sum()
            total_savings = daily_summary['savings'].sum()
            avg_daily_savings = daily_summary['savings'].mean()
            
            # 연간 추정 (계절별 가중치 적용)
            season_days = {'summer': 92, 'spring_autumn': 184, 'winter': 89}
            annual_savings = avg_daily_savings * season_days[season]
            
            economic_results.append({
                'season': season,
                'total_charge_kwh': round(total_charge, 2),
                'total_discharge_kwh': round(total_discharge, 2),
                'total_savings_won': round(total_savings, 2),
                'avg_daily_savings_won': round(avg_daily_savings, 2),
                'annual_savings_won': round(annual_savings, 2),
                'efficiency': round(total_discharge / total_charge * 100, 2) if total_charge > 0 else 0
            })
        
        economic_df = pd.DataFrame(economic_results)
        self.analysis_results['economic_benefits'] = economic_df
        
        print("✅ 경제성 분석 완료")
        print(economic_df.to_string(index=False))
        
        return economic_df
    
    def create_visualizations(self):
        """시각화 생성"""
        print("📊 시각화 생성...")
        
        # 스타일 설정
        plt.style.use('default')
        sns.set_palette("husl")
        
        # 1. 전력요금 구조 시각화
        fig, axes = plt.subplots(2, 2, figsize=(16, 12))
        fig.suptitle('ESS 전력요금 절감 분석', fontsize=16, fontweight='bold')
        
        # 전력요금 구조 차트
        seasons = ['summer', 'spring_autumn', 'winter']
        season_names = ['여름철', '봄·가을철', '겨울철']
        periods = ['light_load', 'medium_load', 'peak_load']
        period_names = ['경부하', '중간부하', '최대부하']
        
        # 시간대별 전력요금 구조
        hours = list(range(24))
        colors = ['#2ecc71', '#f39c12', '#e74c3c']  # 경부하, 중간부하, 최대부하
        
        for i, season in enumerate(seasons):
            ax = axes[0, i]
            prices = [self.get_tariff_price(h, season) for h in hours]
            periods_hour = [self.get_tariff_period(h) for h in hours]
            
            # 시간대별 색상 적용
            for j, period in enumerate(periods):
                period_hours = [h for h in hours if periods_hour[h] == period]
                period_prices = [prices[h] for h in period_hours]
                ax.bar(period_hours, period_prices, color=colors[j], alpha=0.7, 
                      label=period_names[j] if i == 0 else "")
            
            ax.set_title(f'{season_names[i]} 전력요금 구조')
            ax.set_xlabel('시간')
            ax.set_ylabel('전력요금 (원/kWh)')
            ax.set_xticks(range(0, 24, 2))
            ax.grid(True, alpha=0.3)
            if i == 0:
                ax.legend()
        
        # 경제성 분석 차트
        if 'economic_benefits' in self.analysis_results:
            economic_data = self.analysis_results['economic_benefits']
            
            # 계절별 절감액
            ax = axes[1, 0]
            bars = ax.bar(season_names, economic_data['annual_savings_won'], 
                         color=['#e74c3c', '#f39c12', '#3498db'])
            ax.set_title('계절별 연간 절감액')
            ax.set_ylabel('절감액 (원)')
            ax.grid(True, alpha=0.3)
            
            # 값 표시
            for bar, value in zip(bars, economic_data['annual_savings_won']):
                ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 1000,
                       f'{value:,.0f}원', ha='center', va='bottom')
            
            # 효율성 분석
            ax = axes[1, 1]
            bars = ax.bar(season_names, economic_data['efficiency'], 
                         color=['#e74c3c', '#f39c12', '#3498db'])
            ax.set_title('계절별 ESS 효율성')
            ax.set_ylabel('효율성 (%)')
            ax.grid(True, alpha=0.3)
            
            # 값 표시
            for bar, value in zip(bars, economic_data['efficiency']):
                ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.5,
                       f'{value:.1f}%', ha='center', va='bottom')
        
        plt.tight_layout()
        plt.savefig('ESS/ess_tariff_analysis.png', dpi=300, bbox_inches='tight')
        plt.close()
        
        # 2. 일별 운영 패턴 분석
        if 'spring_autumn_operation' in self.analysis_results:
            fig, axes = plt.subplots(2, 1, figsize=(15, 10))
            
            operation_data = self.analysis_results['spring_autumn_operation']
            
            # 첫 번째 날 데이터만 사용
            first_date = operation_data['datetime'].dt.date.iloc[0]
            daily_data = operation_data[operation_data['datetime'].dt.date == first_date]
            
            # 시간대별 부하 및 SoC
            ax1 = axes[0]
            ax1_twin = ax1.twinx()
            
            ax1.plot(daily_data['datetime'], daily_data['load'], 'b-', label='부하 (kW)', linewidth=2)
            ax1_twin.plot(daily_data['datetime'], daily_data['soc'], 'r-', label='SoC (kWh)', linewidth=2)
            
            ax1.set_title('일별 부하 및 ESS SoC 변화')
            ax1.set_ylabel('부하 (kW)', color='b')
            ax1_twin.set_ylabel('SoC (kWh)', color='r')
            ax1.grid(True, alpha=0.3)
            
            # 시간대별 색상 구분
            for i, row in daily_data.iterrows():
                if row['tariff_period'] == 'light_load':
                    ax1.axvspan(row['datetime'], row['datetime'] + timedelta(minutes=1), 
                               alpha=0.3, color='green')
                elif row['tariff_period'] == 'peak_load':
                    ax1.axvspan(row['datetime'], row['datetime'] + timedelta(minutes=1), 
                               alpha=0.3, color='red')
            
            # 시간대별 전력요금
            ax2 = axes[1]
            ax2.bar(daily_data['datetime'], daily_data['tariff_price'], 
                   color=[colors[periods.index(p)] for p in daily_data['tariff_period']], 
                   alpha=0.7, width=0.02)
            ax2.set_title('시간대별 전력요금')
            ax2.set_xlabel('시간')
            ax2.set_ylabel('전력요금 (원/kWh)')
            ax2.grid(True, alpha=0.3)
            
            plt.tight_layout()
            plt.savefig('ESS/ess_daily_operation.png', dpi=300, bbox_inches='tight')
            plt.close()
        
        print("✅ 시각화 생성 완료")
        print("   - ess_tariff_analysis.png")
        print("   - ess_daily_operation.png")
        
    def generate_report(self):
        """분석 보고서 생성"""
        report = f"""# ESS 전력요금 절감 분석 보고서

## 📊 분석 개요
- **분석 기간**: {self.df_1min.index[0].strftime('%Y-%m-%d')} ~ {self.df_1min.index[-1].strftime('%Y-%m-%d')}
- **ESS 용량**: {self.ess_params['capacity_kwh']} kWh
- **최대 충전/방전**: {self.ess_params['max_charge_kw']} kW

## ⚡ 전력요금 구조

### 계절별 시간대별 전력요금 (원/kWh)

| 계절 | 경부하 (22:00~08:00) | 중간부하 | 최대부하 |
|------|---------------------|----------|----------|
| 여름철 | 60.7 | 95.0 | 143.3 |
| 봄·가을철 | 60.7 | 95.0 | 143.3 |
| 겨울철 | 60.7 | 95.0 | 143.3 |

## 🔋 ESS 운영 전략

### 충전 전략
- **충전 시간**: 경부하 시간대 (22:00~08:00)
- **충전 요금**: 60.7원/kWh
- **충전 효율**: {self.ess_params['charge_efficiency']*100}%

### 방전 전략
- **방전 시간**: 최대부하 시간대
- **절감 요금**: 143.3원/kWh
- **방전 효율**: {self.ess_params['discharge_efficiency']*100}%

## 💰 경제성 분석 결과

"""
        
        if 'economic_benefits' in self.analysis_results:
            economic_data = self.analysis_results['economic_benefits']
            
            report += "| 계절 | 총 충전량 (kWh) | 총 방전량 (kWh) | 총 절감액 (원) | 일평균 절감액 (원) | 연간 절감액 (원) | 효율성 (%) |\n"
            report += "|------|----------------|----------------|---------------|------------------|----------------|----------|\n"
            
            for _, row in economic_data.iterrows():
                season_name = {'summer': '여름철', 'spring_autumn': '봄·가을철', 'winter': '겨울철'}[row['season']]
                report += f"| {season_name} | {row['total_charge_kwh']} | {row['total_discharge_kwh']} | {row['total_savings_won']:,} | {row['avg_daily_savings_won']:,} | {row['annual_savings_won']:,} | {row['efficiency']} |\n"
            
            # 총 연간 절감액 계산
            total_annual_savings = economic_data['annual_savings_won'].sum()
            report += f"\n### 📈 총 연간 절감액: {total_annual_savings:,}원\n"
            
            # ESS 투자비용 대비 회수기간
            ess_cost = self.ess_params['capacity_kwh'] * 14000000  # kWh당 1,400만원
            payback_period = ess_cost / total_annual_savings
            report += f"### 💡 투자회수기간: {payback_period:.1f}년\n"
        
        report += f"""
## 🎯 최적화 권장사항

### 1. 운영 전략
- **충전**: 경부하 시간대(22:00~08:00)에 최대 충전
- **방전**: 최대부하 시간대에 최대 방전
- **SoC 관리**: 20%~90% 범위 내에서 운영

### 2. 계절별 최적화
- **여름철**: 냉방 부하 증가로 최대부하 시간대 확대
- **겨울철**: 난방 부하로 인한 최대부하 시간대 조정
- **봄·가을철**: 상대적으로 안정적인 부하 패턴

### 3. 경제성 개선 방안
- ESS 용량 최적화
- 충방전 효율 향상
- 전력요금 구조 변화 대응

## 📊 생성된 파일
- `ess_tariff_dashboard.html`: 전력요금 절감 대시보드
- `ess_tariff_analysis.png`: 전력요금 구조 분석 차트
- `ess_daily_operation.png`: 일별 운영 패턴 차트
- `ess_tariff_analysis.csv`: 상세 분석 결과

---
*보고서 생성일: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*
"""
        
        with open('ESS/ESS_전력요금_절감_보고서.md', 'w', encoding='utf-8') as f:
            f.write(report)
    
    def save_results(self):
        """결과 저장"""
        print("💾 결과 저장...")
        
        try:
            # 경제성 분석 결과 저장
            if 'economic_benefits' in self.analysis_results:
                economic_df = self.analysis_results['economic_benefits']
                economic_df.to_csv('ESS/ess_tariff_analysis.csv', index=False, encoding='utf-8-sig')
            
            # 운영 데이터 저장 (봄·가을철만)
            if 'spring_autumn_operation' in self.analysis_results:
                operation_df = self.analysis_results['spring_autumn_operation']
                operation_df.to_csv('ESS/ess_operation_data.csv', index=False, encoding='utf-8-sig')
            
            # 분석 보고서 생성
            self.generate_report()
            
            print("✅ 결과 저장 완료")
            print("   - ess_tariff_analysis.csv")
            print("   - ess_operation_data.csv")
            print("   - ESS_전력요금_절감_보고서.md")
            
        except Exception as e:
            print(f"❌ 결과 저장 실패: {e}")
    
    def run_analysis(self):
        """전체 분석 실행"""
        print("🚀 ESS 전력요금 절감 분석 시작")
        print("=" * 50)
        
        # 데이터 로드
        if not self.load_data():
            return False
            
        # 데이터 리샘플링
        self.resample_data()
        
        # 계절별 ESS 운영 시뮬레이션
        for season in ['summer', 'spring_autumn', 'winter']:
            self.calculate_ess_operation(season)
        
        # 경제성 분석
        self.calculate_economic_benefits()
        
        # 시각화 생성
        self.create_visualizations()
        
        # 결과 저장
        self.save_results()
        
        print("\n✅ ESS 전력요금 절감 분석 완료!")
        print("📁 결과 파일들이 ESS 폴더에 저장되었습니다.")
        
        return True

def main():
    """메인 실행 함수"""
    import sys
    
    # 명령행 인수에서 파일 경로 받기
    data_file = sys.argv[1] if len(sys.argv) > 1 else None
    
    # ESS 전력요금 분석기 생성 및 실행
    analyzer = ESSTariffAnalyzer(data_file)
    analyzer.run_analysis()

if __name__ == "__main__":
    main()

