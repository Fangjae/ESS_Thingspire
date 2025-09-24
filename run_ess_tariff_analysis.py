"""
ESS 전력요금 절감 분석 실행 스크립트
계절별 시간대별 전력요금 구조를 반영한 종합 분석
"""

import sys
import os
from ess_tariff_analysis import ESSTariffAnalyzer

def main():
    """메인 실행 함수"""
    print("🚀 ESS 전력요금 절감 분석 시스템")
    print("=" * 60)
    print("📊 계절별 시간대별 전력요금 구조 기반 ESS 경제성 분석")
    print("=" * 60)
    
    # 데이터 파일 경로 확인
    data_file = None
    if len(sys.argv) > 1:
        data_file = sys.argv[1]
        if not os.path.exists(data_file):
            print(f"❌ 데이터 파일을 찾을 수 없습니다: {data_file}")
            return
    else:
        # 기본 데이터 파일들 확인
        default_files = [
            "accura_data_last2days_2025-09-15.xlsx",
            "../accura_data_last2days_2025-09-15.xlsx",
            "../../accura_data_last2days_2025-09-15.xlsx"
        ]
        
        for file_path in default_files:
            if os.path.exists(file_path):
                data_file = file_path
                break
        
        if not data_file:
            print("❌ 데이터 파일을 찾을 수 없습니다.")
            print("사용법: python run_ess_tariff_analysis.py [데이터파일경로]")
            return
    
    print(f"📁 데이터 파일: {data_file}")
    print()
    
    # ESS 전력요금 분석기 생성 및 실행
    analyzer = ESSTariffAnalyzer(data_file)
    
    try:
        # 분석 실행
        success = analyzer.run_analysis()
        
        if success:
            print("\n" + "=" * 60)
            print("✅ ESS 전력요금 절감 분석 완료!")
            print("=" * 60)
            print()
            print("📁 생성된 파일들:")
            print("   📊 ess_tariff_dashboard.html - 전력요금 절감 대시보드")
            print("   📈 ess_tariff_analysis.png - 전력요금 구조 분석 차트")
            print("   📉 ess_daily_operation.png - 일별 운영 패턴 차트")
            print("   📋 ess_tariff_analysis.csv - 상세 분석 결과")
            print("   📄 ESS_전력요금_절감_보고서.md - 종합 분석 보고서")
            print()
            print("🌐 대시보드 실행:")
            print("   웹 브라우저에서 'ess_tariff_dashboard.html' 파일을 열어보세요!")
            print()
            
            # 주요 결과 요약
            if 'economic_benefits' in analyzer.analysis_results:
                economic_data = analyzer.analysis_results['economic_benefits']
                total_annual_savings = economic_data['annual_savings_won'].sum()
                ess_cost = analyzer.ess_params['capacity_kwh'] * 14000000
                payback_period = ess_cost / total_annual_savings
                
                print("💰 주요 결과 요약:")
                print(f"   💵 연간 총 절감액: {total_annual_savings:,}원")
                print(f"   🔋 ESS 투자비용: {ess_cost:,}원")
                print(f"   ⏰ 투자회수기간: {payback_period:.1f}년")
                print(f"   📊 10년 NPV: {total_annual_savings * 10 - ess_cost:,}원")
                print()
                
                # 계절별 상세 결과
                print("🌍 계절별 절감액:")
                for _, row in economic_data.iterrows():
                    season_name = {
                        'summer': '여름철',
                        'spring_autumn': '봄·가을철', 
                        'winter': '겨울철'
                    }[row['season']]
                    print(f"   {season_name}: {row['annual_savings_won']:,}원")
                print()
            
            print("🎯 권장사항:")
            print("   1. 경부하 시간대(22:00~08:00)에 ESS 충전")
            print("   2. 최대부하 시간대에 ESS 방전으로 전력요금 절감")
            print("   3. 계절별 부하 패턴에 맞춘 운영 전략 수립")
            print("   4. ESS 효율성 향상을 위한 정기 점검")
            print()
            print("📞 추가 문의사항이 있으시면 분석 보고서를 참조하세요.")
            
        else:
            print("\n❌ 분석 실행 중 오류가 발생했습니다.")
            print("데이터 파일 형식과 내용을 확인해주세요.")
            
    except Exception as e:
        print(f"\n❌ 예상치 못한 오류가 발생했습니다: {e}")
        print("시스템 관리자에게 문의하세요.")

if __name__ == "__main__":
    main()



