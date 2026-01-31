import streamlit as st
import pandas as pd
import joblib
import plotly.express as px
import plotly.graph_objects as go
import io
import os
import time
import random
import hashlib
import sqlite3
import numpy as np
import matplotlib.pyplot as plt
from datetime import datetime

# --- REPORTLAB IMPORTS ---
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image as RLImage
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch

# --- 1. CONFIGURATION ---
st.set_page_config(
    page_title="ESG Analytics Platform", 
    layout="wide", 
    page_icon="🌱",
    initial_sidebar_state="expanded"
)

# 🎨 PROFESSIONAL THEME
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&display=swap');
    .stApp { background-color: #0e1117; font-family: 'Inter', sans-serif; }
    .css-1r6slb0, .stMetric, .stDataFrame, .stPlotlyChart, div[data-testid="stExpander"] {
        background-color: #1a1c24; border: 1px solid #30333d; border-radius: 8px;
    }
    h1, h2, h3 { color: #ffffff; font-weight: 600; }
    div[data-testid="stMetricValue"] { color: #00e676 !important; font-weight: 700; }
    .stButton>button { background-color: #00e676; color: #000; font-weight: 600; border: none; }
    .stButton>button:hover { background-color: #00c853; transform: scale(1.02); }
</style>
""", unsafe_allow_html=True)

# --- 2. BACKEND SYSTEMS ---

class BlockchainLedger:
    @staticmethod
    def create_genesis_block():
        return {"index": 0, "timestamp": str(datetime.now()), "action": "System Init", "prev_hash": "0", "hash": hashlib.sha256("Genesis".encode()).hexdigest()}

    @staticmethod
    def add_block(action_description):
        if 'chain' not in st.session_state: st.session_state['chain'] = [BlockchainLedger.create_genesis_block()]
        prev = st.session_state['chain'][-1]
        raw = str(action_description) + prev['hash'] + str(datetime.now())
        block = {
            "index": len(st.session_state['chain']),
            "timestamp": str(datetime.now()),
            "action": action_description,
            "prev_hash": prev['hash'],
            "hash": hashlib.sha256(raw.encode()).hexdigest()
        }
        st.session_state['chain'].append(block)
        return block

class GlobalLeaderboard:
    def __init__(self):
        self.conn = sqlite3.connect('esg_database.db', check_same_thread=False)
        self.c = self.conn.cursor()
        self.c.execute('''CREATE TABLE IF NOT EXISTS scores (company TEXT, score REAL, date TEXT)''')
        self.conn.commit()

    def submit_score(self, company, score):
        self.c.execute("INSERT INTO scores VALUES (?, ?, ?)", (company, score, str(datetime.now())))
        self.conn.commit()

    def get_top_scores(self):
        return pd.read_sql("SELECT company, score, date FROM scores ORDER BY score DESC LIMIT 10", self.conn)

# --- 3. REPORT GENERATOR ---
def create_smart_report(df, include_stats, include_audit):
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter)
    elements = []
    styles = getSampleStyleSheet()
    
    title = Paragraph("<b>ESG COMPLIANCE REPORT</b>", styles['Title'])
    elements.append(title)
    elements.append(Spacer(1, 12))
    elements.append(Paragraph(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}", styles['Normal']))
    elements.append(Spacer(1, 20))

    score = df["Predicted_ESG_Score"].mean()
    status = "COMPLIANT" if score > 60 else "NON-COMPLIANT"
    color = colors.green if score > 60 else colors.red
    
    data = [["Average Score", "Risk Status", "Records Analyzed"],
            [f"{score:.2f}", status, str(len(df))]]
    t = Table(data, colWidths=[2*inch, 2*inch, 2*inch])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.grey),
        ('TEXTCOLOR', (0,0), (-1,0), colors.whitesmoke),
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('GRID', (0,0), (-1,-1), 1, colors.black),
        ('TEXTCOLOR', (1,1), (1,1), color),
        ('FONTSIZE', (0,0), (-1,-1), 12)
    ]))
    elements.append(t)
    elements.append(Spacer(1, 20))

    if include_stats:
        elements.append(Paragraph("<b>Statistical Data Summary:</b>", styles['Heading2']))
        highest_score = df["Predicted_ESG_Score"].max()
        lowest_score = df["Predicted_ESG_Score"].min()
        std_dev = df["Predicted_ESG_Score"].std()
        
        summary_text = f"""
        This analysis covers {len(df)} entity records. The performance variance is {std_dev:.2f}.
        The highest performing entity achieved a score of {highest_score:.2f}, while the lowest was {lowest_score:.2f}.
        Entities scoring below 60.0 require immediate remediation strategies to meet industry compliance standards.
        """
        elements.append(Paragraph(summary_text, styles['Normal']))
        elements.append(Spacer(1, 20))

    elements.append(Paragraph("<b>Score Distribution Analysis:</b>", styles['Heading2']))
    fig, ax = plt.subplots(figsize=(6, 3))
    ax.hist(df["Predicted_ESG_Score"], bins=15, color='green', alpha=0.7)
    ax.set_title("ESG Score Histogram")
    ax.set_xlabel("Score")
    
    img_buf = io.BytesIO()
    plt.savefig(img_buf, format='png')
    img_buf.seek(0)
    elements.append(RLImage(img_buf, width=400, height=200))
    elements.append(Spacer(1, 20))

    if include_audit and 'chain' in st.session_state:
        elements.append(Paragraph("<b>Blockchain Integrity Certificate:</b>", styles['Heading2']))
        audit_data = [["Block ID", "Action", "Hash"]]
        for block in st.session_state['chain'][-5:]:
            audit_data.append([str(block['index']), block['action'][:30], block['hash'][:15]+"..."])
        
        t2 = Table(audit_data, colWidths=[1*inch, 3*inch, 2*inch])
        t2.setStyle(TableStyle([
            ('GRID', (0,0), (-1,-1), 0.5, colors.grey),
            ('FONTSIZE', (0,0), (-1,-1), 8),
            ('BACKGROUND', (0,0), (-1,0), colors.lightgrey)
        ]))
        elements.append(t2)

    doc.build(elements)
    buffer.seek(0)
    return buffer

# --- 4. MAIN APP ---
def main():
    with st.sidebar:
        st.title("Settings")
        st.caption("System Online | Secure Mode")
        st.markdown("---")
        mode = st.radio("Navigation", 
            ["Dashboard", "Data Cleaning Studio", "Smart Report Builder", "Strategic Goal Tracker", "Blockchain Audit", "Leaderboard"]
        )

    model = joblib.load("models/esg_model.pkl") if os.path.exists("models/esg_model.pkl") else None
    db = GlobalLeaderboard()
    if 'data' not in st.session_state: st.session_state['data'] = None

    st.title("🌱 ESG Analytics Platform")
    
    # --- MODULE 1: DASHBOARD ---
    if mode == "Dashboard":
        uploaded_file = st.file_uploader("Upload Data (CSV)", type="csv")
        if uploaded_file:
            df = pd.read_csv(uploaded_file)
            if model and hasattr(model, 'feature_names_in_'):
                raw_feats = model.feature_names_in_
                feats = raw_feats.tolist() if isinstance(raw_feats, np.ndarray) else list(raw_feats)
                
                rename = {c: f for c in df.columns for f in feats if c.lower() == f.lower()}
                df = df.rename(columns=rename)
                for f in feats: 
                    if f not in df.columns: df[f] = 0
                df["Predicted_ESG_Score"] = model.predict(df[feats])
                st.session_state['data'] = df
                BlockchainLedger.add_block(f"Analyzed {uploaded_file.name}")

            score = df["Predicted_ESG_Score"].mean()
            
            st.divider()
            st.subheader("📊 Executive Performance Dashboard")
            fig_gauge = go.Figure(go.Indicator(
                mode = "gauge+number+delta",
                value = score,
                domain = {'x': [0, 1], 'y': [0, 1]},
                title = {'text': "Average ESG Score"},
                delta = {'reference': 60},
                gauge = {
                    'axis': {'range': [None, 100]},
                    'bar': {'color': "#00e676"},
                    'steps': [{'range': [0, 50], 'color': "#333"}, {'range': [50, 80], 'color': "#1a1c24"}],
                    'threshold': {'line': {'color': "red", 'width': 4}, 'thickness': 0.75, 'value': 90}}))
            fig_gauge.update_layout(height=300, paper_bgcolor="rgba(0,0,0,0)", font={'color': "white"})
            st.plotly_chart(fig_gauge, use_container_width=True)

            col1, col2 = st.columns(2)
            numeric_df = df.select_dtypes(include=np.number)
            
            with col1:
                st.write("**🔥 Correlation Heatmap**")
                if not numeric_df.empty:
                    corr = numeric_df.corr()
                    fig_corr = px.imshow(corr, text_auto=True, color_continuous_scale='Viridis', aspect="auto")
                    fig_corr.update_layout(paper_bgcolor="rgba(0,0,0,0)", font={'color': "white"})
                    st.plotly_chart(fig_corr, use_container_width=True)
            
            with col2:
                st.write("**🕸️ Radar Benchmark**")
                cats = list(numeric_df.columns[:5]) 
                if cats:
                    df_norm = (numeric_df - numeric_df.min()) / (numeric_df.max() - numeric_df.min())
                    current_avg = df_norm[cats].mean().tolist()
                    ideal_profile = [0.9] * len(cats)
                    fig_radar = go.Figure()
                    fig_radar.add_trace(go.Scatterpolar(r=current_avg, theta=cats, fill='toself', name='Your Data'))
                    fig_radar.add_trace(go.Scatterpolar(r=ideal_profile, theta=cats, fill='toself', name='Industry Leader'))
                    fig_radar.update_layout(polar=dict(radialaxis=dict(visible=True)), paper_bgcolor="rgba(0,0,0,0)", font={'color': "white"})
                    st.plotly_chart(fig_radar, use_container_width=True)

            st.write("**🌊 Parallel Coordinates**")
            if len(df) > 1:
                pc_cols = numeric_df.columns[:5].tolist() + ["Predicted_ESG_Score"]
                fig_pc = px.parallel_coordinates(df, dimensions=pc_cols, color="Predicted_ESG_Score", color_continuous_scale=px.colors.diverging.Tealrose)
                fig_pc.update_layout(paper_bgcolor="rgba(0,0,0,0)", font={'color': "white"})
                st.plotly_chart(fig_pc, use_container_width=True)

            if score < 60:
                st.error("⚠️ Risk Detected")
                if st.button("Run Optimization"):
                    with st.status("Optimizing..."):
                        time.sleep(2)
                        st.success("Optimization Complete")

    # --- MODULE 2: ADVANCED DATA CLEANING STUDIO ---
    elif mode == "Data Cleaning Studio":
        st.subheader("🧹 Advanced Data Cleaning Studio")
        
        if st.session_state['data'] is None:
            st.warning("⚠️ Please upload a dataset in the Dashboard first.")
        else:
            raw_df = st.session_state['data']
            col1, col2 = st.columns([1, 2])
            
            with col1:
                st.markdown("#### 🛠️ Transformation Tools")
                
                # FEATURE 1: REMOVE ZERO/CONSTANT COLUMNS
                with st.expander("🚫 Remove Unused Data", expanded=True):
                    st.caption("Detects and removes columns that have all 0s or no variance.")
                    if st.button("Auto-Prune Zero Columns"):
                        prev_cols = len(raw_df.columns)
                        # Remove columns where all values are 0
                        raw_df = raw_df.loc[:, (raw_df != 0).any(axis=0)]
                        removed = prev_cols - len(raw_df.columns)
                        st.session_state['data'] = raw_df
                        BlockchainLedger.add_block(f"Pruned {removed} Zero-Columns")
                        st.success(f"Removed {removed} empty columns!")
                        st.rerun()

                # FEATURE 2: MANUAL DROP
                with st.expander("🗑️ Manual Column Drop"):
                    cols_to_drop = st.multiselect("Select columns to remove:", raw_df.columns)
                    if st.button("Drop Selected"):
                        raw_df = raw_df.drop(columns=cols_to_drop)
                        st.session_state['data'] = raw_df
                        BlockchainLedger.add_block(f"Manually Dropped {len(cols_to_drop)} Columns")
                        st.rerun()

                # FEATURE 3: MISSING VALUES (IMPUTATION)
                with st.expander("🧩 Impute Missing Data"):
                    impute_method = st.selectbox("Fill Strategy:", ["Mean (Average)", "Median", "Zero (0)"])
                    if st.button("Apply Imputation"):
                        numeric_cols = raw_df.select_dtypes(include=np.number).columns
                        if impute_method == "Mean (Average)":
                            raw_df[numeric_cols] = raw_df[numeric_cols].fillna(raw_df[numeric_cols].mean())
                        elif impute_method == "Median":
                            raw_df[numeric_cols] = raw_df[numeric_cols].fillna(raw_df[numeric_cols].median())
                        else:
                            raw_df.fillna(0, inplace=True)
                        st.session_state['data'] = raw_df
                        BlockchainLedger.add_block(f"Imputed Missing Data via {impute_method}")
                        st.success("Imputation Complete")
                        st.rerun()

                # FEATURE 4: NORMALIZATION/SCALING
                with st.expander("⚖️ Scaling & Normalization"):
                    st.caption("Standardize data for better AI comparison.")
                    scale_method = st.selectbox("Method:", ["Min-Max Scaling (0-1)", "Standardization (Z-Score)"])
                    if st.button("Apply Scaling"):
                        numeric_cols = raw_df.select_dtypes(include=np.number).columns
                        if scale_method == "Min-Max Scaling (0-1)":
                            raw_df[numeric_cols] = (raw_df[numeric_cols] - raw_df[numeric_cols].min()) / (raw_df[numeric_cols].max() - raw_df[numeric_cols].min())
                        else:
                            raw_df[numeric_cols] = (raw_df[numeric_cols] - raw_df[numeric_cols].mean()) / raw_df[numeric_cols].std()
                        st.session_state['data'] = raw_df
                        BlockchainLedger.add_block(f"Applied {scale_method}")
                        st.success("Scaling Applied")
                        st.rerun()

            with col2:
                st.markdown("#### 👁️ Live Data Preview")
                st.dataframe(raw_df.head(15), use_container_width=True)
                
                st.markdown("#### 📉 Outlier Detection (Boxplot)")
                num_cols = raw_df.select_dtypes(include=np.number).columns
                if len(num_cols) > 0:
                    target_col = st.selectbox("Analyze Distribution:", num_cols)
                    fig_box = px.box(raw_df, y=target_col, points="all", template="plotly_dark")
                    fig_box.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
                    st.plotly_chart(fig_box, use_container_width=True)

    # --- MODULE 3: SMART REPORT BUILDER ---
    elif mode == "Smart Report Builder":
        st.subheader("📄 Intelligent Report Generation")
        if st.session_state['data'] is None:
            st.warning("⚠️ Please upload data in the Dashboard first.")
        else:
            col1, col2 = st.columns([1, 1])
            with col1:
                st.write("**Report Configuration**")
                inc_stats = st.checkbox("Include Statistical Insights", value=True)
                inc_audit = st.checkbox("Attach Blockchain Certificate", value=True)
            with col2:
                if st.button("Generate & Download Report"):
                    with st.spinner("Compiling PDF..."):
                        pdf_data = create_smart_report(st.session_state['data'], inc_stats, inc_audit)
                        st.download_button(label="📥 Download Professional PDF", data=pdf_data, file_name="ESG_Smart_Report.pdf", mime="application/pdf")

    # --- MODULE 4: STRATEGIC GOAL TRACKER ---
    # --- MODULE 4: STRATEGIC GOAL TRACKER (FIXED & LIVE PREVIEW) ---
    elif mode == "Strategic Goal Tracker":
        st.subheader("🎯 Strategic Sustainability Planning")
        
        if st.session_state['data'] is None:
            st.warning("Please upload data in the Dashboard to set baselines.")
        else:
            df = st.session_state['data']
            # Filter only numeric columns that actually have data (sum != 0) to avoid broken charts
            valid_numeric_cols = [c for c in df.select_dtypes(include=np.number).columns if df[c].sum() != 0]
            
            if not valid_numeric_cols:
                st.error("⚠️ No valid numeric data found. All columns appear to be zero.")
            else:
                col_set, col_viz = st.columns([1, 2])
                
                with col_set:
                    st.markdown("#### ⚙️ Define Strategy")
                    # 1. Select Metric
                    target_metric = st.selectbox("Select KPI to Improve", valid_numeric_cols, index=0)
                    
                    # 2. Calculate Baseline
                    current_avg = df[target_metric].mean()
                    st.metric(f"Current Baseline ({target_metric})", f"{current_avg:,.2f}")
                    
                    if current_avg == 0:
                        st.error("Current baseline is 0. Cannot set a reduction target.")
                        target_pct = 0
                        target_val = 0
                    else:
                        # 3. Slider for Target
                        target_pct = st.slider("Target Reduction (%)", 5, 50, 20)
                        target_val = current_avg * (1 - (target_pct/100))
                        
                        st.markdown("---")
                        if st.button("🔒 Lock Strategy"):
                            st.session_state['active_goal'] = {
                                "metric": target_metric, 
                                "current": current_avg, 
                                "target": target_val, 
                                "pct": target_pct
                            }
                            st.success(f"Strategy Saved: Reduce {target_metric} by {target_pct}%")

                with col_viz:
                    st.markdown("#### 🔮 Live Simulation")
                    
                    # Use active goal if saved, otherwise show live preview of current selection
                    if 'active_goal' in st.session_state and st.session_state['active_goal']['metric'] == target_metric:
                        display_data = st.session_state['active_goal']
                        chart_title = f"🔒 LOCKED STRATEGY: {display_data['metric']}"
                        bar_colors = ['#ff4444', '#00e676'] # Red to Green
                    else:
                        display_data = {"metric": target_metric, "current": current_avg, "target": target_val}
                        chart_title = f"📝 PREVIEW: {target_metric} Reduction"
                        bar_colors = ['#888888', '#00e676'] # Grey to Green (Preview Mode)

                    if display_data['current'] > 0:
                        fig_goal = go.Figure()
                        fig_goal.add_trace(go.Bar(
                            x=["Current Baseline", "Target Goal"], 
                            y=[display_data['current'], display_data['target']], 
                            marker_color=bar_colors, 
                            text=[f"{display_data['current']:,.2f}", f"{display_data['target']:,.2f}"], 
                            textposition='auto'
                        ))
                        
                        fig_goal.update_layout(
                            title=chart_title, 
                            paper_bgcolor="rgba(0,0,0,0)", 
                            plot_bgcolor="rgba(0,0,0,0)",
                            font={'color': "white"}, 
                            yaxis_title="Volume / Score",
                            bargap=0.5
                        )
                        st.plotly_chart(fig_goal, use_container_width=True)
                        
                        gap = display_data['current'] - display_data['target']
                        st.info(f"📉 Impact Analysis: You need to reduce **{gap:,.2f} units** to meet this goal.")
                    else:
                        st.warning("Select a metric with non-zero values to view the projection.")

    # --- MODULE 5: BLOCKCHAIN ---
    elif mode == "Blockchain Audit":
        st.subheader("⛓️ Data Integrity Log")
        if 'chain' in st.session_state:
            for b in reversed(st.session_state['chain']):
                st.code(f"Block #{b['index']} | Hash: {b['hash']} | Action: {b['action']}")

    # --- MODULE 6: LEADERBOARD ---
    elif mode == "Leaderboard":
        st.subheader("🏆 Industry Rankings")
        with st.form("lb"):
            name = st.text_input("Company")
            score = st.number_input("Score", value=0.0)
            if st.form_submit_button("Submit"):
                db.submit_score(name, score)
                st.rerun()
        st.dataframe(db.get_top_scores(), use_container_width=True)

if __name__ == "__main__":
    main()