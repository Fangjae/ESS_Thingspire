import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import streamlit as st
import os
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

# 페이지 설정
st.set_page_config(
    page_title="배터리 열화 분석 대시보드",
    page_icon="🔋",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 한글 폰트 설정
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@300;400;500;700&display=swap');
html, body, [class*="css"] {
    font-family: 'Noto Sans KR', sans-serif;
}
</style>
""", unsafe_allow_html=True)

class BatteryAnalyzer:
    def __init__(self, csv_path):
        self.csv_path = csv_path
        self.df = None
        self.cycle_data = None
        
    def load_data(self):
        """CSV 데이터 로드"""
        try:
            # 인코딩 문제 해결을 위해 여러 인코딩 시도
            encodings = ['utf-8', 'cp949', 'euc-kr', 'latin-1']
            for encoding in encodings:
                try:
                    self.df = pd.read_csv(self.csv_path, encoding=encoding)
                    st.success(f"데이터 로드 성공! (인코딩: {encoding})")
                    break
                except UnicodeDecodeError:
                    continue
            
            if self.df is None:
                st.error("데이터 로드 실패: 인코딩 문제")
                return False
                
            # 데이터 전처리
            self.preprocess_data()
            return True
            
        except Exception as e:
            st.error(f"데이터 로드 중 오류 발생: {str(e)}")
            return False
    
    def preprocess_data(self):
        """데이터 전처리"""
        # 숫자 컬럼 변환
        numeric_columns = ['Voltage(V)', 'Current(mA)', 'Capacity(mAh)', 'Power(mW)', 
                          'wattHour(Wh)', 'Temp(℃)', 'CurCycle', 'TotCycle']
        
        for col in numeric_columns:
            if col in self.df.columns:
                self.df[col] = pd.to_numeric(self.df[col], errors='coerce')
        
        # 시간 컬럼 처리
        if 'StepTime(sec)' in self.df.columns:
            self.df['StepTime(sec)'] = pd.to_numeric(self.df['StepTime(sec)'], errors='coerce')
        if 'TotTime(sec)' in self.df.columns:
            self.df['TotTime(sec)'] = pd.to_numeric(self.df['TotTime(sec)'], errors='coerce')
        
        # 사이클별 데이터 집계
        self.aggregate_cycle_data()
    
    def aggregate_cycle_data(self):
        """사이클별 데이터 집계"""
        if 'CurCycle' not in self.df.columns:
            st.warning("CurCycle 컬럼을 찾을 수 없습니다.")
            return
        
        # 사이클별 집계
        cycle_stats = []
        
        for cycle in sorted(self.df['CurCycle'].unique()):
            if pd.isna(cycle):
                continue
                
            cycle_df = self.df[self.df['CurCycle'] == cycle]
            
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
                    'Cycle': int(cycle),
                    'Discharge_Capacity_mAh': discharge_capacity,
                    'Avg_Voltage_V': avg_voltage,
                    'Avg_Current_mA': avg_current,
                    'Avg_Temp_C': avg_temp,
                    'Energy_Wh': discharge_data['wattHour(Wh)'].max() - discharge_data['wattHour(Wh)'].min()
                })
        
        self.cycle_data = pd.DataFrame(cycle_stats)
        
        if len(self.cycle_data) > 0:
            # 용량 유지율 계산 (첫 번째 사이클 대비)
            initial_capacity = self.cycle_data['Discharge_Capacity_mAh'].iloc[0]
            self.cycle_data['Capacity_Retention_%'] = (self.cycle_data['Discharge_Capacity_mAh'] / initial_capacity) * 100
            
            # 저항 계산 (전압 강하 기반)
            self.cycle_data['Internal_Resistance_mOhm'] = (
                (self.cycle_data['Avg_Voltage_V'].iloc[0] - self.cycle_data['Avg_Voltage_V']) / 
                (self.cycle_data['Avg_Current_mA'] / 1000) * 1000
            )
    
    def create_capacity_degradation_chart(self):
        """용량 열화 차트"""
        if self.cycle_data is None or len(self.cycle_data) == 0:
            return None
        
        fig = go.Figure()
        
        # 용량 열화
        fig.add_trace(go.Scatter(
            x=self.cycle_data['Cycle'],
            y=self.cycle_data['Discharge_Capacity_mAh'],
            mode='lines+markers',
            name='방전 용량 (mAh)',
            line=dict(color='#1f77b4', width=3),
            marker=dict(size=6)
        ))
        
        # 용량 유지율 (보조 y축)
        fig.add_trace(go.Scatter(
            x=self.cycle_data['Cycle'],
            y=self.cycle_data['Capacity_Retention_%'],
            mode='lines+markers',
            name='용량 유지율 (%)',
            yaxis='y2',
            line=dict(color='#ff7f0e', width=3),
            marker=dict(size=6)
        ))
        
        fig.update_layout(
            title='배터리 용량 열화 분석',
            xaxis_title='사이클 수',
            yaxis=dict(title='방전 용량 (mAh)', side='left'),
            yaxis2=dict(title='용량 유지율 (%)', side='right', overlaying='y'),
            hovermode='x unified',
            template='plotly_white',
            height=500
        )
        
        return fig
    
    def create_voltage_analysis_chart(self):
        """전압 분석 차트"""
        if self.cycle_data is None or len(self.cycle_data) == 0:
            return None
        
        fig = go.Figure()
        
        fig.add_trace(go.Scatter(
            x=self.cycle_data['Cycle'],
            y=self.cycle_data['Avg_Voltage_V'],
            mode='lines+markers',
            name='평균 전압 (V)',
            line=dict(color='#2ca02c', width=3),
            marker=dict(size=6)
        ))
        
        fig.update_layout(
            title='사이클별 평균 전압 변화',
            xaxis_title='사이클 수',
            yaxis_title='평균 전압 (V)',
            hovermode='x unified',
            template='plotly_white',
            height=400
        )
        
        return fig
    
    def create_temperature_analysis_chart(self):
        """온도 분석 차트"""
        if self.cycle_data is None or len(self.cycle_data) == 0:
            return None
        
        if 'Avg_Temp_C' not in self.cycle_data.columns or self.cycle_data['Avg_Temp_C'].isna().all():
            return None
        
        fig = go.Figure()
        
        fig.add_trace(go.Scatter(
            x=self.cycle_data['Cycle'],
            y=self.cycle_data['Avg_Temp_C'],
            mode='lines+markers',
            name='평균 온도 (℃)',
            line=dict(color='#d62728', width=3),
            marker=dict(size=6)
        ))
        
        fig.update_layout(
            title='사이클별 평균 온도 변화',
            xaxis_title='사이클 수',
            yaxis_title='평균 온도 (℃)',
            hovermode='x unified',
            template='plotly_white',
            height=400
        )
        
        return fig
    
    def create_energy_efficiency_chart(self):
        """에너지 효율 분석 차트"""
        if self.cycle_data is None or len(self.cycle_data) == 0:
            return None
        
        fig = go.Figure()
        
        fig.add_trace(go.Scatter(
            x=self.cycle_data['Cycle'],
            y=self.cycle_data['Energy_Wh'],
            mode='lines+markers',
            name='에너지 (Wh)',
            line=dict(color='#9467bd', width=3),
            marker=dict(size=6)
        ))
        
        fig.update_layout(
            title='사이클별 에너지 변화',
            xaxis_title='사이클 수',
            yaxis_title='에너지 (Wh)',
            hovermode='x unified',
            template='plotly_white',
            height=400
        )
        
        return fig
    
    def create_cycle_voltage_profile(self, selected_cycles):
        """선택된 사이클의 전압 프로파일"""
        if self.df is None or len(self.df) == 0:
            return None
        
        fig = go.Figure()
        
        colors = px.colors.qualitative.Set1
        
        for i, cycle in enumerate(selected_cycles):
            cycle_df = self.df[self.df['CurCycle'] == cycle]
            discharge_data = cycle_df[cycle_df['Current(mA)'] < 0]
            
            if len(discharge_data) > 0:
                # SOC 계산 (용량 기반)
                capacity_range = discharge_data['Capacity(mAh)'].max() - discharge_data['Capacity(mAh)'].min()
                soc = ((discharge_data['Capacity(mAh)'] - discharge_data['Capacity(mAh)'].min()) / capacity_range) * 100
                
                fig.add_trace(go.Scatter(
                    x=soc,
                    y=discharge_data['Voltage(V)'],
                    mode='lines',
                    name=f'사이클 {cycle}',
                    line=dict(color=colors[i % len(colors)], width=2)
                ))
        
        fig.update_layout(
            title='사이클별 전압 프로파일 (SOC vs 전압)',
            xaxis_title='SOC (%)',
            yaxis_title='전압 (V)',
            hovermode='x unified',
            template='plotly_white',
            height=500
        )
        
        return fig
    
    def get_summary_stats(self):
        """요약 통계"""
        if self.cycle_data is None or len(self.cycle_data) == 0:
            return {}
        
        initial_capacity = self.cycle_data['Discharge_Capacity_mAh'].iloc[0]
        final_capacity = self.cycle_data['Discharge_Capacity_mAh'].iloc[-1]
        capacity_loss = initial_capacity - final_capacity
        capacity_loss_percent = (capacity_loss / initial_capacity) * 100
        
        total_cycles = len(self.cycle_data)
        
        stats = {
            '총 사이클 수': total_cycles,
            '초기 용량 (mAh)': f"{initial_capacity:.1f}",
            '최종 용량 (mAh)': f"{final_capacity:.1f}",
            '용량 손실 (mAh)': f"{capacity_loss:.1f}",
            '용량 손실률 (%)': f"{capacity_loss_percent:.2f}",
            '평균 전압 (V)': f"{self.cycle_data['Avg_Voltage_V'].mean():.3f}",
            '최대 온도 (℃)': f"{self.cycle_data['Avg_Temp_C'].max():.1f}" if 'Avg_Temp_C' in self.cycle_data.columns else "N/A",
            '최소 온도 (℃)': f"{self.cycle_data['Avg_Temp_C'].min():.1f}" if 'Avg_Temp_C' in self.cycle_data.columns else "N/A"
        }
        
        return stats

def main():
    st.title("🔋 배터리 열화 분석 대시보드")
    st.markdown("---")
    
    # 파일 경로 설정
    csv_path = r"C:\Users\thingspire\Desktop\박창재\Cursor AI\ESS\배터리 자료\cycle에 따른 열화\cycle에 따른 열화\11. 2C 충방전\2C 충방전.csv"
    
    # 데이터 로드
    analyzer = BatteryAnalyzer(csv_path)
    
    if not analyzer.load_data():
        st.error("데이터를 로드할 수 없습니다.")
        return
    
    # 사이드바
    st.sidebar.title("📊 분석 옵션")
    
    # 요약 통계
    st.sidebar.markdown("### 📈 요약 통계")
    summary_stats = analyzer.get_summary_stats()
    
    for key, value in summary_stats.items():
        st.sidebar.metric(key, value)
    
    # 메인 대시보드
    if analyzer.cycle_data is not None and len(analyzer.cycle_data) > 0:
        # 용량 열화 차트
        st.markdown("### 📉 용량 열화 분석")
        capacity_chart = analyzer.create_capacity_degradation_chart()
        if capacity_chart:
            st.plotly_chart(capacity_chart, use_container_width=True)
        
        # 2열 레이아웃
        col1, col2 = st.columns(2)
        
        with col1:
            # 전압 분석
            st.markdown("### ⚡ 전압 분석")
            voltage_chart = analyzer.create_voltage_analysis_chart()
            if voltage_chart:
                st.plotly_chart(voltage_chart, use_container_width=True)
        
        with col2:
            # 온도 분석
            st.markdown("### 🌡️ 온도 분석")
            temp_chart = analyzer.create_temperature_analysis_chart()
            if temp_chart:
                st.plotly_chart(temp_chart, use_container_width=True)
            else:
                st.info("온도 데이터가 없습니다.")
        
        # 에너지 효율 분석
        st.markdown("### 🔋 에너지 효율 분석")
        energy_chart = analyzer.create_energy_efficiency_chart()
        if energy_chart:
            st.plotly_chart(energy_chart, use_container_width=True)
        
        # 전압 프로파일 분석
        st.markdown("### 📊 사이클별 전압 프로파일")
        
        # 사이클 선택
        available_cycles = sorted(analyzer.cycle_data['Cycle'].unique())
        selected_cycles = st.multiselect(
            "분석할 사이클을 선택하세요:",
            available_cycles,
            default=available_cycles[:5] if len(available_cycles) >= 5 else available_cycles
        )
        
        if selected_cycles:
            profile_chart = analyzer.create_cycle_voltage_profile(selected_cycles)
            if profile_chart:
                st.plotly_chart(profile_chart, use_container_width=True)
        
        # 데이터 테이블
        st.markdown("### 📋 사이클별 상세 데이터")
        st.dataframe(analyzer.cycle_data, use_container_width=True)
        
    else:
        st.warning("사이클 데이터를 분석할 수 없습니다.")

if __name__ == "__main__":
    main()
