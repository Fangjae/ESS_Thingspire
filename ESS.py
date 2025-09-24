# 파일: dr_ess_analysis.py
# 사용법: python dr_ess_analysis.py /path/to/accura_data_last2days_2025-09-12.xlsx
import sys
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

fn = sys.argv[1] if len(sys.argv) > 1 else "accura_data_last2days_2025-09-12.xlsx"

# 1) 파일에서 오직 시간 컬럼과 총유효전력 컬럼만 읽기 (빠름)
usecols = ['_time', 'active_power_total']   # 파일에 맞춰 컬럼명 바꾸세요
df = pd.read_excel(fn, usecols=usecols, parse_dates=['_time'])
df = df.rename(columns={'_time':'time','active_power_total':'load'}).dropna(subset=['time','load'])
df = df.set_index('time').sort_index()
df['load'] = pd.to_numeric(df['load'],errors='coerce')
df = df.dropna(subset=['load'])

# 2) 안정적 분석을 위해 1분 간격으로 리샘플(평균) — 고해상도이면 시간이 줄어듬
df_1min = df.resample('1T').mean().interpolate()

# 3) 기본 통계 및 피크 탐색
summary = {
    'start': str(df_1min.index[0]),
    'end': str(df_1min.index[-1]),
    'hours': round((df_1min.index[-1] - df_1min.index[0]).total_seconds()/3600,3),
    'mean_kW': round(df_1min['load'].mean(),3),
    'max_kW': round(df_1min['load'].max(),3),
    'min_kW': round(df_1min['load'].min(),3)
}
daily = df_1min['load'].resample('D').agg(['max','mean']).rename(columns={'max':'daily_peak_kW','mean':'daily_mean_kW'})

top_peaks = df_1min['load'].nlargest(20).reset_index().rename(columns={'load':'kW'})

# 4) ESS 용량 산정(간단한 방식)
#    - 목표: 전체 기간의 절대 피크(peak_val)를 기준으로 5%,10%,20% 피크 절감 시
peak_val = df_1min['load'].max()
targets = [0.05,0.10,0.20]  # 절감 비율

results = []
dt_h = 1/60.0  # 1분 타임스텝 -> 시간 단위
for tp in targets:
    target_level = peak_val*(1-tp)
    excess = (df_1min['load'] - target_level).clip(lower=0)
    energy_kwh = excess.sum()*dt_h            # kWh: 시간적분
    peak_power_kw = excess.max()              # kW: 최대 순간 공급 필요치
    minutes_over = int((excess>0).sum())
    results.append({
        'reduce_pct': int(tp*100),
        'target_kW': round(target_level,3),
        'energy_needed_kWh': round(energy_kwh,3),
        'peak_power_needed_kW': round(peak_power_kw,3),
        'minutes_over_target': minutes_over
    })

ess_df = pd.DataFrame(results)
# 배터리 스펙 산정 (DoD, round-trip efficiency 고려)
DoD = 0.9
eta_rt = 0.9
ess_df['spec_capacity_kWh'] = (ess_df['energy_needed_kWh']/(DoD*eta_rt)).round(3)
ess_df['spec_peak_power_kW'] = ess_df['peak_power_needed_kW']

# 5) 결과 저장 및 그래프
df_1min.to_csv("load_1min_resampled.csv")
daily.to_csv("daily_summary.csv")
top_peaks.to_csv("top_peaks.csv")
ess_df.to_csv("ess_requirements.csv", index=False)

# 간단 플롯 — 전체 시계열(포인트 수 작으면) + 피크 주변 강조
plt.figure(figsize=(12,4))
plt.plot(df_1min.index, df_1min['load'], label='Load (1-min)')
plt.axhline(peak_val, linestyle=':', label=f'Peak: {peak_val:.2f} kW')
plt.title('Load time series (1-min resampled)')
plt.ylabel('kW'); plt.xlabel('Time'); plt.legend(); plt.tight_layout()
plt.savefig("load_timeseries.png", dpi=150)

# ESS 막대 그래프
plt.figure(figsize=(7,3))
plt.bar(ess_df['reduce_pct'].astype(str)+"%", ess_df['energy_needed_kWh'])
plt.title('ESS energy required (kWh) by peak reduction scenario')
plt.ylabel('kWh'); plt.tight_layout()
plt.savefig("ess_energy_needed.png", dpi=150)

# 출력 요약
print("SUMMARY:", summary)
print("\nDaily peaks:\n", daily.round(3))
print("\nTop peaks sample (top 10):\n", top_peaks.head(10).to_string(index=False))
print("\nESS Requirements:\n", ess_df.to_string(index=False))
print("\nSaved: load_1min_resampled.csv, daily_summary.csv, top_peaks.csv, ess_requirements.csv, *.png")
