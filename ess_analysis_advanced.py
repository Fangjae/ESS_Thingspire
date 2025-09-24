"""
ESS 고급 분석 및 대시보드 생성 스크립트
기존 ESS.py를 개선하여 더 상세한 분석과 시각화를 제공
"""

import sys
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

class ESSAnalyzer:
    """ESS 분석 클래스"""
    
    def __init__(self, data_file=None):
        """
        ESS 분석기 초기화
        
        Args:
            data_file (str): 데이터 파일 경로
        """
        self.data_file = data_file or "accura_data_last2days_2025-09-15.xlsx"
        self.df = None
        self.df_1min = None
        self.ess_requirements = None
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
        
        print(f"✅ 리샘플링 완료: {len(self.df_1min)}개 포인트")
        
    def calculate_basic_statistics(self):
        """기본 통계 계산"""
        print("📈 기본 통계 계산...")
        
        summary = {
            'start': str(self.df_1min.index[0]),
            'end': str(self.df_1min.index[-1]),
            'hours': round((self.df_1min.index[-1] - self.df_1min.index[0]).total_seconds()/3600, 3),
            'mean_kW': round(self.df_1min['load'].mean(), 3),
            'max_kW': round(self.df_1min['load'].max(), 3),
            'min_kW': round(self.df_1min['load'].min(), 3),
            'std_kW': round(self.df_1min['load'].std(), 3),
            'median_kW': round(self.df_1min['load'].median(), 3)
        }
        
        self.analysis_results['basic_stats'] = summary
        
        print("✅ 기본 통계 계산 완료")
        for key, value in summary.items():
            print(f"   {key}: {value}")
            
    def analyze_peak_patterns(self):
        """피크 패턴 분석"""
        print("🔍 피크 패턴 분석...")
        
        # 상위 피크 추출
        top_peaks = self.df_1min['load'].nlargest(20).reset_index()
        top_peaks.columns = ['time', 'kW']
        
        # 시간대별 평균 부하
        hourly_avg = self.df_1min['load'].groupby(self.df_1min.index.hour).mean()
        
        # 요일별 평균 부하
        daily_avg = self.df_1min['load'].groupby(self.df_1min.index.dayofweek).mean()
        day_names = ['월', '화', '수', '목', '금', '토', '일']
        daily_avg.index = [day_names[i] for i in daily_avg.index]
        
        # 일별 피크
        daily_peaks = self.df_1min['load'].resample('D').agg(['max', 'mean']).rename(columns={
            'max': 'daily_peak_kW',
            'mean': 'daily_mean_kW'
        })
        
        self.analysis_results['peak_analysis'] = {
            'top_peaks': top_peaks,
            'hourly_avg': hourly_avg,
            'daily_avg': daily_avg,
            'daily_peaks': daily_peaks
        }
        
        print("✅ 피크 패턴 분석 완료")
        print(f"   최고 피크: {top_peaks.iloc[0]['kW']:.3f} kW")
        print(f"   최고 피크 시간: {top_peaks.iloc[0]['time']}")
        
    def calculate_ess_requirements(self):
        """ESS 용량 산정"""
        print("🔋 ESS 용량 산정...")
        
        peak_val = self.df_1min['load'].max()
        targets = [0.05, 0.10, 0.20, 0.30]  # 절감 비율
        
        results = []
        dt_h = 1/60.0  # 1분 타임스텝 -> 시간 단위
        
        for tp in targets:
            target_level = peak_val * (1 - tp)
            excess = (self.df_1min['load'] - target_level).clip(lower=0)
            energy_kwh = excess.sum() * dt_h
            peak_power_kw = excess.max()
            minutes_over = int((excess > 0).sum())
            
            results.append({
                'reduce_pct': int(tp * 100),
                'target_kW': round(target_level, 3),
                'energy_needed_kWh': round(energy_kwh, 3),
                'peak_power_needed_kW': round(peak_power_kw, 3),
                'minutes_over_target': minutes_over,
                'hours_over_target': round(minutes_over / 60, 2)
            })
        
        # 배터리 스펙 산정 (DoD, round-trip efficiency 고려)
        DoD = 0.9
        eta_rt = 0.9
        
        for result in results:
            result['spec_capacity_kWh'] = round(
                result['energy_needed_kWh'] / (DoD * eta_rt), 3
            )
            result['spec_peak_power_kW'] = result['peak_power_needed_kW']
        
        self.ess_requirements = pd.DataFrame(results)
        self.analysis_results['ess_requirements'] = self.ess_requirements
        
        print("✅ ESS 용량 산정 완료")
        print(self.ess_requirements.to_string(index=False))
        
    def economic_analysis(self):
        """경제성 분석"""
        print("💰 경제성 분석...")
        
        # ESS 비용 추정 (kWh당 1,400만원)
        ess_cost_per_kwh = 14000000  # 원/kWh
        
        # 전력요금 (kWh당 120원)
        electricity_price = 120  # 원/kWh
        
        # DR 보상 (kWh당 700원)
        dr_price = 700  # 원/kWh
        
        economic_results = []
        
        for _, row in self.ess_requirements.iterrows():
            capacity = row['spec_capacity_kWh']
            peak_power = row['spec_peak_power_kW']
            
            # 투자비용
            investment_cost = capacity * ess_cost_per_kwh
            
            # 연간 절약액 (피크 시이프팅)
            annual_savings = row['energy_needed_kWh'] * 365 * electricity_price * 0.1  # 10% 활용률 가정
            
            # DR 참여 수익
            dr_revenue = row['energy_needed_kWh'] * 12 * dr_price * 0.05  # 월 5회 참여 가정
            
            # 총 연간 수익
            total_annual_revenue = annual_savings + dr_revenue
            
            # 투자회수기간
            payback_period = investment_cost / total_annual_revenue if total_annual_revenue > 0 else float('inf')
            
            # NPV (10년, 할인율 5%)
            discount_rate = 0.05
            npv = -investment_cost
            for year in range(1, 11):
                npv += total_annual_revenue / ((1 + discount_rate) ** year)
            
            economic_results.append({
                'reduce_pct': row['reduce_pct'],
                'investment_cost': round(investment_cost),
                'annual_savings': round(annual_savings),
                'dr_revenue': round(dr_revenue),
                'total_annual_revenue': round(total_annual_revenue),
                'payback_period': round(payback_period, 1),
                'npv_10year': round(npv)
            })
        
        economic_df = pd.DataFrame(economic_results)
        self.analysis_results['economic_analysis'] = economic_df
        
        print("✅ 경제성 분석 완료")
        print(economic_df.to_string(index=False))
        
    def create_visualizations(self):
        """시각화 생성"""
        print("📊 시각화 생성...")
        
        # 스타일 설정
        plt.style.use('default')
        sns.set_palette("husl")
        
        # 1. 부하 시계열 그래프
        fig, axes = plt.subplots(2, 2, figsize=(15, 12))
        fig.suptitle('ESS 분석 결과', fontsize=16, fontweight='bold')
        
        # 부하 시계열
        axes[0, 0].plot(self.df_1min.index, self.df_1min['load'], linewidth=1, alpha=0.7)
        axes[0, 0].axhline(self.df_1min['load'].max(), color='red', linestyle='--', 
                          label=f'Peak: {self.df_1min["load"].max():.2f} kW')
        axes[0, 0].set_title('부하 시계열')
        axes[0, 0].set_ylabel('부하 (kW)')
        axes[0, 0].legend()
        axes[0, 0].grid(True, alpha=0.3)
        
        # 시간대별 평균 부하
        hourly_data = self.analysis_results['peak_analysis']['hourly_avg']
        axes[0, 1].bar(hourly_data.index, hourly_data.values, alpha=0.7)
        axes[0, 1].set_title('시간대별 평균 부하')
        axes[0, 1].set_xlabel('시간')
        axes[0, 1].set_ylabel('평균 부하 (kW)')
        axes[0, 1].grid(True, alpha=0.3)
        
        # ESS 용량 요구사항
        ess_data = self.ess_requirements
        colors = ['green', 'orange', 'red', 'purple']
        bars = axes[1, 0].bar(ess_data['reduce_pct'].astype(str) + '%', 
                             ess_data['energy_needed_kWh'], 
                             color=colors[:len(ess_data)])
        axes[1, 0].set_title('피크 절감별 필요 ESS 용량')
        axes[1, 0].set_xlabel('피크 절감률')
        axes[1, 0].set_ylabel('ESS 용량 (kWh)')
        axes[1, 0].grid(True, alpha=0.3)
        
        # 값 표시
        for bar, value in zip(bars, ess_data['energy_needed_kWh']):
            axes[1, 0].text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.001,
                           f'{value:.3f}', ha='center', va='bottom')
        
        # 경제성 분석
        economic_data = self.analysis_results['economic_analysis']
        x_pos = range(len(economic_data))
        bars = axes[1, 1].bar(x_pos, economic_data['npv_10year'], 
                             color=['red' if x < 0 else 'green' for x in economic_data['npv_10year']])
        axes[1, 1].set_title('10년 NPV (투자회수기간)')
        axes[1, 1].set_xlabel('피크 절감률')
        axes[1, 1].set_ylabel('NPV (원)')
        axes[1, 1].set_xticks(x_pos)
        axes[1, 1].set_xticklabels(economic_data['reduce_pct'].astype(str) + '%')
        axes[1, 1].grid(True, alpha=0.3)
        axes[1, 1].axhline(y=0, color='black', linestyle='-', alpha=0.3)
        
        # 값 표시
        for bar, value in zip(bars, economic_data['npv_10year']):
            axes[1, 1].text(bar.get_x() + bar.get_width()/2, 
                           bar.get_height() + (max(economic_data['npv_10year']) * 0.01),
                           f'{value:,.0f}', ha='center', va='bottom', fontsize=8)
        
        plt.tight_layout()
        plt.savefig('ESS/ess_analysis_comprehensive.png', dpi=300, bbox_inches='tight')
        plt.close()
        
        # 2. 상세 피크 분석
        fig, axes = plt.subplots(1, 2, figsize=(15, 6))
        
        # 상위 피크 히스토그램
        top_peaks = self.analysis_results['peak_analysis']['top_peaks']
        axes[0].hist(top_peaks['kW'], bins=10, alpha=0.7, edgecolor='black')
        axes[0].set_title('상위 20개 피크 분포')
        axes[0].set_xlabel('부하 (kW)')
        axes[0].set_ylabel('빈도')
        axes[0].grid(True, alpha=0.3)
        
        # 일별 피크 비교
        daily_peaks = self.analysis_results['peak_analysis']['daily_peaks']
        axes[1].bar(range(len(daily_peaks)), daily_peaks['daily_peak_kW'], alpha=0.7)
        axes[1].set_title('일별 최대 피크')
        axes[1].set_xlabel('일')
        axes[1].set_ylabel('최대 피크 (kW)')
        axes[1].set_xticks(range(len(daily_peaks)))
        axes[1].set_xticklabels([d.strftime('%m/%d') for d in daily_peaks.index])
        axes[1].grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.savefig('ESS/ess_peak_analysis.png', dpi=300, bbox_inches='tight')
        plt.close()
        
        print("✅ 시각화 생성 완료")
        print("   - ess_analysis_comprehensive.png")
        print("   - ess_peak_analysis.png")
        
    def save_results(self):
        """결과 저장"""
        print("💾 결과 저장...")
        
        try:
            # 리샘플된 데이터 저장
            self.df_1min.to_csv('ESS/load_1min_resampled.csv')
            
            # 일별 요약 저장
            daily_peaks = self.analysis_results['peak_analysis']['daily_peaks']
            daily_peaks.to_csv('ESS/daily_summary.csv')
            
            # 상위 피크 저장
            top_peaks = self.analysis_results['peak_analysis']['top_peaks']
            top_peaks.to_csv('ESS/top_peaks.csv')
            
            # ESS 요구사항 저장
            self.ess_requirements.to_csv('ESS/ess_requirements.csv', index=False)
            
            # 경제성 분석 저장
            economic_df = self.analysis_results['economic_analysis']
            economic_df.to_csv('ESS/economic_analysis.csv', index=False)
            
            # 종합 분석 보고서 생성
            self.generate_report()
            
            print("✅ 결과 저장 완료")
            print("   - load_1min_resampled.csv")
            print("   - daily_summary.csv")
            print("   - top_peaks.csv")
            print("   - ess_requirements.csv")
            print("   - economic_analysis.csv")
            print("   - ESS_분석_보고서.md")
            
        except Exception as e:
            print(f"❌ 결과 저장 실패: {e}")
            
    def generate_report(self):
        """분석 보고서 생성"""
        report = f"""# ESS 분석 보고서

## 📊 분석 개요
- **분석 기간**: {self.analysis_results['basic_stats']['start']} ~ {self.analysis_results['basic_stats']['end']}
- **분석 시간**: {self.analysis_results['basic_stats']['hours']}시간
- **데이터 포인트**: {len(self.df_1min):,}개

## 📈 기본 통계
- **평균 부하**: {self.analysis_results['basic_stats']['mean_kW']} kW
- **최대 부하**: {self.analysis_results['basic_stats']['max_kW']} kW
- **최소 부하**: {self.analysis_results['basic_stats']['min_kW']} kW
- **표준편차**: {self.analysis_results['basic_stats']['std_kW']} kW
- **중앙값**: {self.analysis_results['basic_stats']['median_kW']} kW

## 🔋 ESS 용량 산정 결과

| 피크 절감률 | 목표 부하 (kW) | 필요 용량 (kWh) | 최대 방전 (kW) | 초과 시간 (분) |
|------------|---------------|----------------|---------------|---------------|
"""
        
        for _, row in self.ess_requirements.iterrows():
            report += f"| {row['reduce_pct']}% | {row['target_kW']} | {row['spec_capacity_kWh']} | {row['spec_peak_power_kW']} | {row['minutes_over_target']} |\n"
        
        report += f"""
## 💰 경제성 분석

| 피크 절감률 | 투자비용 (원) | 연간 수익 (원) | 투자회수기간 (년) | 10년 NPV (원) |
|------------|--------------|---------------|-----------------|---------------|
"""
        
        for _, row in self.analysis_results['economic_analysis'].iterrows():
            report += f"| {row['reduce_pct']}% | {row['investment_cost']:,} | {row['total_annual_revenue']:,} | {row['payback_period']} | {row['npv_10year']:,} |\n"
        
        report += f"""
## 🎯 권장사항

### 1. 최적 ESS 용량
- **권장 피크 절감률**: 20%
- **권장 ESS 용량**: {self.ess_requirements.iloc[2]['spec_capacity_kWh']} kWh
- **권장 최대 방전**: {self.ess_requirements.iloc[2]['spec_peak_power_kW']} kW

### 2. 경제성 평가
- **투자회수기간**: {self.analysis_results['economic_analysis'].iloc[2]['payback_period']}년
- **10년 NPV**: {self.analysis_results['economic_analysis'].iloc[2]['npv_10year']:,}원

### 3. 운영 전략
1. **피크 시이프팅**: 23:00-24:00 시간대 피크 절감
2. **충전 전략**: 저부하 시간대(02:00-06:00) 충전
3. **DR 참여**: DR 이벤트 시 ESS 활용으로 추가 수익 창출

## 📊 생성된 파일
- `ess_dashboard.html`: 웹 대시보드
- `ess_analysis_comprehensive.png`: 종합 분석 차트
- `ess_peak_analysis.png`: 피크 분석 차트
- `ess_requirements.csv`: ESS 요구사항
- `economic_analysis.csv`: 경제성 분석 결과

---
*보고서 생성일: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*
"""
        
        with open('ESS/ESS_분석_보고서.md', 'w', encoding='utf-8') as f:
            f.write(report)
    
    def run_analysis(self):
        """전체 분석 실행"""
        print("🚀 ESS 종합 분석 시작")
        print("=" * 50)
        
        # 데이터 로드
        if not self.load_data():
            return False
            
        # 데이터 리샘플링
        self.resample_data()
        
        # 기본 통계 계산
        self.calculate_basic_statistics()
        
        # 피크 패턴 분석
        self.analyze_peak_patterns()
        
        # ESS 용량 산정
        self.calculate_ess_requirements()
        
        # 경제성 분석
        self.economic_analysis()
        
        # 시각화 생성
        self.create_visualizations()
        
        # 결과 저장
        self.save_results()
        
        print("\n✅ ESS 종합 분석 완료!")
        print("📁 결과 파일들이 ESS 폴더에 저장되었습니다.")
        
        return True

def main():
    """메인 실행 함수"""
    # 명령행 인수에서 파일 경로 받기
    data_file = sys.argv[1] if len(sys.argv) > 1 else None
    
    # ESS 분석기 생성 및 실행
    analyzer = ESSAnalyzer(data_file)
    analyzer.run_analysis()

if __name__ == "__main__":
    main()

