import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd

# --- THEME COLORS ---
NEON_RED = "#FF416C"
NEON_ORANGE = "#FF4B2B"
BG_COLOR = "#120c18"

def load_custom_css():
    """Load Midnight Magma theme with Glassmorphism"""
    st.markdown(f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Montserrat:wght@400;600;700&family=Roboto+Mono:wght@400;500&display=swap');
    
    /* Midnight Magma Background */
    .stApp {{
        background: linear-gradient(135deg, #120c18 0%, #220f26 50%, #1a0f20 100%);
        font-family: 'Montserrat', sans-serif;
    }}
    
    /* Hiding Streamlit Branding */
    #MainMenu {{visibility: hidden;}}
    footer {{visibility: hidden;}}
    /*header {{visibility: hidden;}} */
    
    /* Sidebar Glassmorphism */
    [data-testid="stSidebar"] {{
        background: rgba(18, 12, 24, 0.95);
        backdrop-filter: blur(20px);
        border-right: 1px solid rgba(255, 65, 108, 0.1);
    }}
    
    /* Neon Text Gradient */
    .neon-text {{
        background: linear-gradient(45deg, {NEON_RED}, {NEON_ORANGE});
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-weight: 700;
    }}
    
    /* Metric Cards (Glass) */
    .metric-card {{
        background: rgba(255, 255, 255, 0.03);
        border: 1px solid rgba(255, 255, 255, 0.05);
        border-radius: 20px;
        padding: 20px;
        box-shadow: 0 10px 30px rgba(0, 0, 0, 0.2);
        backdrop-filter: blur(10px);
        transition: transform 0.3s ease;
    }}
    .metric-card:hover {{
        transform: translateY(-5px);
        border-color: {NEON_RED};
        box-shadow: 0 10px 40px rgba(255, 65, 108, 0.2);
    }}
    
    .metric-value {{
        font-family: 'Roboto Mono', monospace;
        font-size: 2rem;
        font-weight: 600;
        color: white;
        text-shadow: 0 0 10px rgba(255, 65, 108, 0.5);
    }}
    
    .metric-label {{
        font-size: 0.9rem;
        color: rgba(255, 255, 255, 0.6);
        text-transform: uppercase;
        letter-spacing: 1px;
    }}
    
    /* Custom Button Style */
    .stButton>button {{
        background: linear-gradient(90deg, {NEON_RED} 0%, {NEON_ORANGE} 100%);
        color: white;
        border: none;
        border-radius: 12px;
        padding: 0.6rem 1.2rem;
        font-weight: 600;
        letter-spacing: 0.5px;
        transition: all 0.3s ease;
    }}
    .stButton>button:hover {{
        box-shadow: 0 0 20px rgba(255, 65, 108, 0.6);
        transform: scale(1.02);
    }}

    /* Tabs Styling */
    .stTabs [data-baseweb="tab-list"] {{
        background: rgba(255, 255, 255, 0.03);
        border-radius: 15px;
        padding: 5px;
        gap: 10px;
    }}
    .stTabs [data-baseweb="tab"] {{
        background: transparent;
        color: rgba(255,255,255,0.7);
        border-radius: 10px;
    }}
    .stTabs [data-baseweb="tab"][aria-selected="true"] {{
        background: linear-gradient(45deg, {NEON_RED}, {NEON_ORANGE});
        color: white;
        font-weight: bold;
    }}
    
    /* Expander Styling */
    .streamlit-expanderHeader {{
        background-color: rgba(255,255,255,0.02);
        color: white;
        border-radius: 10px;
    }}
    </style>
    """, unsafe_allow_html=True)

def metric_card(label, value, icon="⚡"):
    """
    Renders a custom HTML card using the Midnight Magma theme.
    """
    st.markdown(f"""
    <div class="metric-card">
        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 10px;">
            <div class="metric-label">{label}</div>
            <div style="font-size: 1.5rem; color: #FF416C;">{icon}</div>
        </div>
        <div class="metric-value">{value}</div>
    </div>
    """, unsafe_allow_html=True)

def plot_calories_area(df: pd.DataFrame):
    """Plotly Area Chart for calorie trends (Midnight Magma Edition)"""
    if df.empty:
        fig = go.Figure()
        fig.add_annotation(text="No data available", xref="paper", yref="paper", x=0.5, y=0.5, showarrow=False, font=dict(color="white"))
        fig.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
        return fig
    
    daily_stats = df.groupby('date')['calories'].sum().reset_index()
    
    fig = px.area(daily_stats, x='date', y='calories')
    
    fig.update_traces(
        line_color=NEON_RED,
        fillcolor='rgba(255, 65, 108, 0.2)'
    )
    
    fig.update_layout(
        title="<b>🔥 Calorie Burn Timeline</b>",
        title_font_color="white",
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font_family="Montserrat",
        font_color="white",
        xaxis=dict(showgrid=False),
        yaxis=dict(gridcolor="rgba(255,255,255,0.1)"),
        margin=dict(t=50, l=0, r=0, b=0)
    )
    return fig

def plot_radar_balance(df: pd.DataFrame):
    """Plotly Radar Chart for training balance"""
    if df.empty: return go.Figure()
    
    radar_data = df.groupby('activity_type')['duration'].sum().reset_index()
    
    fig = px.line_polar(radar_data, r='duration', theta='activity_type', line_close=True)
    
    fig.update_traces(
        fill='toself', 
        line_color=NEON_ORANGE,
        fillcolor='rgba(255, 75, 43, 0.3)'
    )
    
    fig.update_layout(
        polar=dict(
            bgcolor="rgba(255,255,255,0.02)",
            radialaxis=dict(visible=True, range=[0, radar_data['duration'].max()*1.2], linecolor="rgba(255,255,255,0.2)"),
            angularaxis=dict(linecolor="rgba(255,255,255,0.2)")
        ),
        paper_bgcolor='rgba(0,0,0,0)',
        font_color="white",
        font_family="Montserrat",
        margin=dict(t=20, b=20)
    )
    return fig

def display_lottie(url, height=200):
    import requests
    from streamlit_lottie import st_lottie
    try:
        r = requests.get(url)
        if r.status_code == 200:
            st_lottie(r.json(), height=height, key="lottie")
    except:
        pass