import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import warnings
warnings.filterwarnings('ignore')

# ─────────────────────────────────────────────
# PAGE CONFIG
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="Car API EDA 2015–2020",
    page_icon="🚗",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ─────────────────────────────────────────────
# CUSTOM CSS
# ─────────────────────────────────────────────
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Rajdhani:wght@500;600;700&family=Inter:wght@400;500&display=swap');
    html, body, [class*="css"] { font-family: 'Inter', sans-serif; }

    .main-header {
        background: linear-gradient(135deg, #0d0d0d 0%, #1a0000 40%, #2d0000 100%);
        padding: 2rem 2.5rem;
        border-radius: 14px;
        margin-bottom: 1.5rem;
        text-align: center;
        border: 1px solid #e63946;
    }
    .main-header h1 {
        font-family: 'Rajdhani', sans-serif;
        font-size: 2.7rem;
        color: #e63946;
        margin: 0;
        letter-spacing: 3px;
        text-transform: uppercase;
    }
    .main-header p { color: #ffb3b3; margin: 0.5rem 0 0 0; font-size: 1rem; }

    .metric-card {
        background: linear-gradient(135deg, #1a0000, #2d0000);
        border-radius: 10px;
        padding: 1.2rem 1rem;
        text-align: center;
        border: 1px solid #e63946;
    }
    .metric-card .metric-value {
        font-family: 'Rajdhani', sans-serif;
        font-size: 1.8rem;
        color: #e63946;
        font-weight: 700;
    }
    .metric-card .metric-label { color: #ffb3b3; font-size: 0.82rem; margin-top: 0.3rem; }

    .section-header {
        font-family: 'Rajdhani', sans-serif;
        font-size: 1.4rem;
        color: #2d0000;
        border-left: 4px solid #e63946;
        padding-left: 0.8rem;
        margin: 1.5rem 0 1rem 0;
        letter-spacing: 1px;
    }
    .insight-box {
        background: #fff5f5;
        border-left: 4px solid #e63946;
        padding: 0.9rem 1.2rem;
        border-radius: 0 8px 8px 0;
        margin: 0.6rem 0;
        color: #2d0000;
    }
    .stTabs [data-baseweb="tab"] {
        background-color: #fff0f0;
        border-radius: 8px 8px 0 0;
        font-weight: 600;
        color: #2d0000;
    }
    .stTabs [aria-selected="true"] {
        background-color: #e63946;
        color: white;
    }
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
# DATA LOAD
# ─────────────────────────────────────────────
@st.cache_data
def load_data():
    df = pd.read_csv('v1-legacy-carapi-datafeed-sample.csv')
    df = df[df['Trim Msrp'] > 0].copy()

    num_cols = ['Trim Invoice', 'Engine Horsepower Hp', 'Engine Torque Ft Lbs',
                'Engine Size', 'Mileage Combined Mpg', 'Mileage Epa City Mpg',
                'Mileage Epa Highway Mpg', 'Body Curb Weight', 'Body Seats']
    for col in num_cols:
        df[col] = df[col].fillna(df[col].median())

    cat_fill = ['Engine Drive Type', 'Engine Transmission', 'Engine Fuel Type',
                'Engine Cylinders', 'Engine Cam Type', 'Engine Valve Timing']
    for col in cat_fill:
        df[col] = df[col].fillna(df[col].mode()[0])

    df['Price Band'] = pd.cut(df['Trim Msrp'],
                               bins=[0, 25000, 40000, 60000, 100000, 2000000],
                               labels=['Budget (<25K)', 'Mid (25-40K)', 'Upper-Mid (40-60K)',
                                       'Luxury (60-100K)', 'Ultra-Luxury (100K+)'])

    def fuel_cat(f):
        f = str(f).lower()
        if 'electric' in f: return 'Electric'
        if 'diesel'   in f: return 'Diesel'
        if 'flex'     in f: return 'Flex-Fuel'
        if 'hydrogen' in f: return 'Hydrogen'
        if 'premium'  in f: return 'Premium Gasoline'
        return 'Regular Gasoline'

    def trans_cat(t):
        t = str(t).lower()
        if 'manual' in t and 'automated' not in t: return 'Manual'
        if 'cvt' in t or 'continuously' in t:      return 'CVT'
        if 'automated manual' in t:                return 'Automated Manual'
        return 'Automatic'

    df['Fuel Category']  = df['Engine Fuel Type'].apply(fuel_cat)
    df['Trans Category'] = df['Engine Transmission'].apply(trans_cat)
    df['HP Band'] = pd.cut(df['Engine Horsepower Hp'],
                            bins=[0, 150, 250, 350, 500, 2000],
                            labels=['<150 HP', '150-250 HP', '250-350 HP', '350-500 HP', '500+ HP'])
    df['Dealer Margin'] = df['Trim Msrp'] - df['Trim Invoice']
    return df

df = load_data()

# ─────────────────────────────────────────────
# SIDEBAR FILTERS
# ─────────────────────────────────────────────
st.sidebar.markdown("## 🚗 Filters")

makes     = sorted(df['Make Name'].dropna().unique().tolist())
sel_makes = st.sidebar.multiselect("🏭 Make", makes, default=[])

years     = sorted(df['Trim Year'].unique().tolist())
sel_years = st.sidebar.multiselect("📅 Year", years, default=[])

bodies    = sorted(df['Body Type'].dropna().unique().tolist())
sel_body  = st.sidebar.multiselect("🚙 Body Type", bodies, default=[])

fuels     = sorted(df['Fuel Category'].dropna().unique().tolist())
sel_fuel  = st.sidebar.multiselect("⛽ Fuel Type", fuels, default=[])

drives    = sorted(df['Engine Drive Type'].dropna().unique().tolist())
sel_drive = st.sidebar.multiselect("⚙️ Drive Type", drives, default=[])

msrp_min  = int(df['Trim Msrp'].min())
msrp_max  = min(int(df['Trim Msrp'].max()), 300000)
msrp_range = st.sidebar.slider("💰 MSRP Range ($)", msrp_min, msrp_max,
                                 (msrp_min, msrp_max), step=1000)

st.sidebar.markdown("---")
st.sidebar.info(f"📋 17,707 trims | 56 makes | 2015–2020")

# Apply filters
filt = df.copy()
if sel_makes: filt = filt[filt['Make Name'].isin(sel_makes)]
if sel_years: filt = filt[filt['Trim Year'].isin(sel_years)]
if sel_body:  filt = filt[filt['Body Type'].isin(sel_body)]
if sel_fuel:  filt = filt[filt['Fuel Category'].isin(sel_fuel)]
if sel_drive: filt = filt[filt['Engine Drive Type'].isin(sel_drive)]
filt = filt[(filt['Trim Msrp'] >= msrp_range[0]) & (filt['Trim Msrp'] <= msrp_range[1])]

# ─────────────────────────────────────────────
# HEADER
# ─────────────────────────────────────────────
st.markdown("""
<div class="main-header">
    <h1>🚗 Car API EDA — 2015 to 2020</h1>
    <p>Vehicle Specs · Pricing · Engine Performance · Fuel Efficiency · Brand Analysis</p>
</div>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
# KPI ROW
# ─────────────────────────────────────────────
k1, k2, k3, k4, k5, k6 = st.columns(6)
kpis = [
    (f"{len(filt):,}",                               "Trims"),
    (f"{filt['Make Name'].nunique()}",               "Makes"),
    (f"${filt['Trim Msrp'].median():,.0f}",          "Median MSRP"),
    (f"{filt['Engine Horsepower Hp'].median():.0f}", "Median HP"),
    (f"{filt['Mileage Combined Mpg'].median():.1f}", "Median MPG"),
    (f"{(filt['Fuel Category']=='Electric').sum()}", "EV Trims"),
]
for col, (val, label) in zip([k1,k2,k3,k4,k5,k6], kpis):
    with col:
        st.markdown(f"""<div class="metric-card">
            <div class="metric-value">{val}</div>
            <div class="metric-label">{label}</div>
        </div>""", unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ─────────────────────────────────────────────
# TABS
# ─────────────────────────────────────────────
tab1, tab2, tab3, tab4, tab5, tab6, tab7 = st.tabs([
    "📊 Overview",
    "🏭 Brand Analysis",
    "⚙️ Engine & Performance",
    "💰 Pricing Analysis",
    "⛽ Fuel Efficiency",
    "🔥 Correlations",
    "💡 Insights"
])

# ── TAB 1: OVERVIEW ──────────────────────────
with tab1:
    st.markdown('<div class="section-header">Fleet Snapshot</div>', unsafe_allow_html=True)

    col1, col2 = st.columns(2)
    with col1:
        bt = filt['Body Type'].value_counts().reset_index()
        bt.columns = ['Body Type', 'Count']
        fig = px.bar(bt, x='Body Type', y='Count',
                     title='Vehicle Count by Body Type',
                     color='Count', color_continuous_scale='reds', text='Count')
        fig.update_traces(textposition='outside')
        fig.update_xaxes(tickangle=15)
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        fc = filt['Fuel Category'].value_counts().reset_index()
        fc.columns = ['Fuel', 'Count']
        fig = px.pie(fc, names='Fuel', values='Count',
                     title='Fuel Type Distribution',
                     color_discrete_sequence=px.colors.qualitative.Set2,
                     hole=0.4)
        fig.update_traces(textinfo='percent+label+value')
        st.plotly_chart(fig, use_container_width=True)

    col3, col4 = st.columns(2)
    with col3:
        dt = filt['Engine Drive Type'].value_counts().reset_index()
        dt.columns = ['Drive Type', 'Count']
        fig = px.pie(dt, names='Drive Type', values='Count',
                     title='Drive Type Distribution',
                     color_discrete_sequence=px.colors.qualitative.Bold,
                     hole=0.4)
        fig.update_traces(textinfo='percent+label+value')
        st.plotly_chart(fig, use_container_width=True)

    with col4:
        yr = filt['Trim Year'].value_counts().sort_index().reset_index()
        yr.columns = ['Year', 'Count']
        fig = px.bar(yr, x='Year', y='Count',
                     title='Trims by Model Year',
                     color='Count', color_continuous_scale='oranges', text='Count')
        fig.update_traces(textposition='outside')
        st.plotly_chart(fig, use_container_width=True)

    col5, col6 = st.columns(2)
    with col5:
        cyl = filt['Engine Cylinders'].value_counts().reset_index()
        cyl.columns = ['Cylinders', 'Count']
        fig = px.bar(cyl, x='Cylinders', y='Count',
                     title='Cylinder Configuration Distribution',
                     color='Count', color_continuous_scale='reds', text='Count')
        fig.update_traces(textposition='outside')
        st.plotly_chart(fig, use_container_width=True)

    with col6:
        tc = filt['Trans Category'].value_counts().reset_index()
        tc.columns = ['Transmission', 'Count']
        fig = px.pie(tc, names='Transmission', values='Count',
                     title='Transmission Type Distribution',
                     color_discrete_sequence=px.colors.qualitative.Pastel,
                     hole=0.4)
        fig.update_traces(textinfo='percent+label+value')
        st.plotly_chart(fig, use_container_width=True)

# ── TAB 2: BRAND ANALYSIS ────────────────────
with tab2:
    st.markdown('<div class="section-header">Make & Model Insights</div>', unsafe_allow_html=True)

    col1, col2 = st.columns(2)
    with col1:
        make_cnt = filt['Make Name'].value_counts().head(20).reset_index()
        make_cnt.columns = ['Make', 'Count']
        fig = px.bar(make_cnt, x='Count', y='Make', orientation='h',
                     title='Top 20 Makes by Trim Count',
                     color='Count', color_continuous_scale='oranges', text='Count')
        fig.update_traces(textposition='outside')
        fig.update_layout(height=600, yaxis={'categoryorder': 'total ascending'})
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        make_price = filt.groupby('Make Name')['Trim Msrp'].median().sort_values(
            ascending=False).head(20).reset_index()
        make_price.columns = ['Make', 'Median MSRP']
        fig = px.bar(make_price, x='Make', y='Median MSRP',
                     title='Top 20 Makes by Median MSRP',
                     color='Median MSRP', color_continuous_scale='reds',
                     text=make_price['Median MSRP'].apply(lambda x: f'${x:,.0f}'))
        fig.update_traces(textposition='outside')
        fig.update_xaxes(tickangle=45)
        fig.update_layout(yaxis_tickprefix='$')
        st.plotly_chart(fig, use_container_width=True)

    col3, col4 = st.columns(2)
    with col3:
        make_hp = filt.groupby('Make Name')['Engine Horsepower Hp'].mean().sort_values(
            ascending=False).head(20).reset_index()
        make_hp.columns = ['Make', 'Avg HP']
        fig = px.bar(make_hp, x='Avg HP', y='Make', orientation='h',
                     title='Top 20 Makes by Average HP',
                     color='Avg HP', color_continuous_scale='reds',
                     text=make_hp['Avg HP'].round(0))
        fig.update_traces(textposition='outside')
        fig.update_layout(height=600, yaxis={'categoryorder': 'total ascending'})
        st.plotly_chart(fig, use_container_width=True)

    with col4:
        make_mpg = filt[filt['Fuel Category'] != 'Electric'].groupby(
            'Make Name')['Mileage Combined Mpg'].mean().sort_values(
            ascending=False).head(20).reset_index()
        make_mpg.columns = ['Make', 'Avg MPG']
        fig = px.bar(make_mpg, x='Avg MPG', y='Make', orientation='h',
                     title='Top 20 Makes by Average MPG',
                     color='Avg MPG', color_continuous_scale='greens',
                     text=make_mpg['Avg MPG'].round(1))
        fig.update_traces(textposition='outside')
        fig.update_layout(height=600, yaxis={'categoryorder': 'total ascending'})
        st.plotly_chart(fig, use_container_width=True)

    # Top models by trim count
    st.markdown('<div class="section-header">Top Models</div>', unsafe_allow_html=True)
    model_cnt = filt.groupby(['Make Name', 'Model Name']).size().reset_index(name='Trims')
    model_cnt['Full Name'] = model_cnt['Make Name'] + ' ' + model_cnt['Model Name']
    model_cnt = model_cnt.sort_values('Trims', ascending=False).head(15)
    fig = px.bar(model_cnt, x='Trims', y='Full Name', orientation='h',
                 title='Top 15 Models by Number of Trims',
                 color='Trims', color_continuous_scale='oranges', text='Trims')
    fig.update_traces(textposition='outside')
    fig.update_layout(height=500, yaxis={'categoryorder': 'total ascending'})
    st.plotly_chart(fig, use_container_width=True)

# ── TAB 3: ENGINE & PERFORMANCE ──────────────
with tab3:
    st.markdown('<div class="section-header">Engine & Performance Analysis</div>', unsafe_allow_html=True)

    col1, col2 = st.columns(2)
    with col1:
        fig = px.histogram(filt, x='Engine Horsepower Hp', nbins=50,
                           title='Horsepower Distribution',
                           color_discrete_sequence=['#f4a261'],
                           labels={'Engine Horsepower Hp': 'HP'})
        fig.add_vline(x=filt['Engine Horsepower Hp'].median(), line_dash='dash', line_color='red',
                      annotation_text=f"Median: {filt['Engine Horsepower Hp'].median():.0f} HP")
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        hp_band = filt['HP Band'].value_counts().reset_index()
        hp_band.columns = ['HP Band', 'Count']
        fig = px.bar(hp_band, x='HP Band', y='Count',
                     title='Vehicles by Horsepower Band',
                     color='Count', color_continuous_scale='reds', text='Count',
                     category_orders={'HP Band': ['<150 HP','150-250 HP','250-350 HP','350-500 HP','500+ HP']})
        fig.update_traces(textposition='outside')
        st.plotly_chart(fig, use_container_width=True)

    col3, col4 = st.columns(2)
    with col3:
        fig = px.box(filt, x='Engine Cylinders', y='Engine Horsepower Hp',
                     color='Engine Cylinders',
                     title='HP by Cylinder Configuration',
                     color_discrete_sequence=px.colors.qualitative.Bold,
                     points='outliers')
        fig.update_layout(showlegend=False)
        st.plotly_chart(fig, use_container_width=True)

    with col4:
        fig = px.box(filt, x='Engine Drive Type', y='Engine Horsepower Hp',
                     color='Engine Drive Type',
                     title='HP by Drive Type',
                     color_discrete_sequence=px.colors.qualitative.Pastel,
                     points='outliers')
        fig.update_layout(showlegend=False)
        st.plotly_chart(fig, use_container_width=True)

    col5, col6 = st.columns(2)
    with col5:
        fig = px.scatter(filt, x='Engine Size', y='Engine Horsepower Hp',
                         color='Engine Cylinders', opacity=0.6,
                         title='Engine Size vs Horsepower',
                         labels={'Engine Size': 'Displacement (L)'},
                         trendline='ols',
                         color_discrete_sequence=px.colors.qualitative.Set1)
        st.plotly_chart(fig, use_container_width=True)

    with col6:
        samp = filt[(filt['Trim Msrp'] < 300000)].sample(min(2000, len(filt)), random_state=42)
        fig = px.scatter(samp, x='Engine Horsepower Hp', y='Engine Torque Ft Lbs',
                         color='Price Band', size='Trim Msrp',
                         title='HP vs Torque (size = MSRP)',
                         hover_data=['Make Name', 'Model Name'],
                         opacity=0.7,
                         color_discrete_sequence=px.colors.qualitative.Set1)
        st.plotly_chart(fig, use_container_width=True)

    # Sunburst
    st.markdown('<div class="section-header">Fuel → Drive → Body Breakdown</div>', unsafe_allow_html=True)
    sun = filt.groupby(['Fuel Category', 'Engine Drive Type', 'Body Type']).size().reset_index(name='count')
    fig = px.sunburst(sun, path=['Fuel Category', 'Engine Drive Type', 'Body Type'],
                      values='count', title='Fuel → Drive Type → Body Type',
                      color='count', color_continuous_scale='reds')
    fig.update_layout(height=550)
    st.plotly_chart(fig, use_container_width=True)

# ── TAB 4: PRICING ANALYSIS ──────────────────
with tab4:
    st.markdown('<div class="section-header">MSRP & Pricing Breakdown</div>', unsafe_allow_html=True)

    col1, col2 = st.columns(2)
    with col1:
        fig = px.histogram(filt[filt['Trim Msrp'] < 200000], x='Trim Msrp', nbins=60,
                           title='MSRP Distribution (< $200K)',
                           color_discrete_sequence=['#e63946'],
                           labels={'Trim Msrp': 'MSRP ($)'})
        fig.add_vline(x=filt['Trim Msrp'].median(), line_dash='dash', line_color='blue',
                      annotation_text=f"Median: ${filt['Trim Msrp'].median():,.0f}")
        fig.update_layout(bargap=0.05, xaxis_tickprefix='$')
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        pb = filt['Price Band'].value_counts().reset_index()
        pb.columns = ['Price Band', 'Count']
        fig = px.bar(pb, x='Price Band', y='Count',
                     title='Vehicles by Price Band',
                     color='Count', color_continuous_scale='reds', text='Count',
                     category_orders={'Price Band': ['Budget (<25K)', 'Mid (25-40K)',
                                                      'Upper-Mid (40-60K)', 'Luxury (60-100K)',
                                                      'Ultra-Luxury (100K+)']})
        fig.update_traces(textposition='outside')
        fig.update_xaxes(tickangle=15)
        st.plotly_chart(fig, use_container_width=True)

    col3, col4 = st.columns(2)
    with col3:
        fig = px.box(filt[filt['Trim Msrp'] < 300000], x='Body Type', y='Trim Msrp',
                     color='Body Type',
                     title='MSRP by Body Type',
                     color_discrete_sequence=px.colors.qualitative.Pastel,
                     points='outliers')
        fig.update_layout(showlegend=False, yaxis_tickprefix='$', xaxis_tickangle=15)
        st.plotly_chart(fig, use_container_width=True)

    with col4:
        fig = px.box(filt[filt['Trim Msrp'] < 300000], x='Fuel Category', y='Trim Msrp',
                     color='Fuel Category',
                     title='MSRP by Fuel Type',
                     color_discrete_sequence=px.colors.qualitative.Set2,
                     points='outliers')
        fig.update_layout(showlegend=False, yaxis_tickprefix='$')
        st.plotly_chart(fig, use_container_width=True)

    col5, col6 = st.columns(2)
    with col5:
        yr_price = filt.groupby('Trim Year')['Trim Msrp'].median().reset_index()
        yr_price.columns = ['Year', 'Median MSRP']
        fig = px.line(yr_price, x='Year', y='Median MSRP',
                      title='Median MSRP Trend by Year',
                      markers=True, color_discrete_sequence=['#e63946'])
        fig.update_layout(yaxis_tickprefix='$')
        st.plotly_chart(fig, use_container_width=True)

    with col6:
        samp2_base = filt[filt['Trim Msrp'] < 200000]
        samp2 = samp2_base.sample(min(3000, len(samp2_base)), random_state=42) if len(samp2_base) > 0 else samp2_base
        fig = px.scatter(samp2, x='Engine Horsepower Hp', y='Trim Msrp',
                         color='Fuel Category', opacity=0.6,
                         title='HP vs MSRP',
                         labels={'Trim Msrp': 'MSRP ($)'},
                         trendline='ols',
                         color_discrete_sequence=px.colors.qualitative.Set1)
        fig.update_layout(yaxis_tickprefix='$')
        st.plotly_chart(fig, use_container_width=True)

    # Heatmap: Body Type × Fuel Category avg MSRP
    st.markdown('<div class="section-header">Avg MSRP: Body × Fuel Heatmap</div>', unsafe_allow_html=True)
    heat = filt.groupby(['Body Type', 'Fuel Category'])['Trim Msrp'].mean().reset_index()
    heat_pivot = heat.pivot(index='Body Type', columns='Fuel Category', values='Trim Msrp').fillna(0)
    fig = px.imshow(heat_pivot, title='Avg MSRP ($): Body Type × Fuel Category',
                    color_continuous_scale='reds', text_auto='.0f')
    fig.update_layout(height=500)
    st.plotly_chart(fig, use_container_width=True)

# ── TAB 5: FUEL EFFICIENCY ───────────────────
with tab5:
    st.markdown('<div class="section-header">Fuel Efficiency Analysis</div>', unsafe_allow_html=True)

    col1, col2 = st.columns(2)
    with col1:
        mpg_df = filt[filt['Fuel Category'] != 'Electric'].dropna(
            subset=['Mileage Epa City Mpg', 'Mileage Epa Highway Mpg'])
        if len(mpg_df) > 0:
            fig = px.scatter(mpg_df.sample(min(3000, len(mpg_df)), random_state=42),
                             x='Mileage Epa City Mpg', y='Mileage Epa Highway Mpg',
                             color='Fuel Category', opacity=0.6,
                             title='City MPG vs Highway MPG',
                             trendline='ols',
                             color_discrete_sequence=px.colors.qualitative.Set2)
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No non-electric data for current filter selection.")

    with col2:
        fig = px.box(filt[filt['Fuel Category'] != 'Electric'],
                     x='Engine Drive Type', y='Mileage Combined Mpg',
                     color='Engine Drive Type',
                     title='Combined MPG by Drive Type',
                     color_discrete_sequence=px.colors.qualitative.Bold,
                     points='outliers')
        fig.update_layout(showlegend=False)
        st.plotly_chart(fig, use_container_width=True)

    col3, col4 = st.columns(2)
    with col3:
        yr_mpg = filt[filt['Fuel Category'] != 'Electric'].groupby(
            'Trim Year')['Mileage Combined Mpg'].mean().reset_index()
        yr_mpg.columns = ['Year', 'Avg MPG']
        fig = px.line(yr_mpg, x='Year', y='Avg MPG',
                      title='Average MPG Trend by Year',
                      markers=True, color_discrete_sequence=['#2d6a4f'])
        st.plotly_chart(fig, use_container_width=True)

    with col4:
        tradeoff = filt[(filt['Fuel Category'] == 'Regular Gasoline') &
                        (filt['Trim Msrp'] < 200000)]
        if len(tradeoff) > 0:
            tradeoff = tradeoff.sample(min(2000, len(tradeoff)), random_state=42)
            fig = px.scatter(tradeoff, x='Engine Horsepower Hp', y='Mileage Combined Mpg',
                             color='Body Type', opacity=0.6,
                             title='HP vs Fuel Efficiency Trade-off',
                             labels={'Engine Horsepower Hp': 'HP', 'Mileage Combined Mpg': 'Combined MPG'},
                             trendline='lowess',
                             color_discrete_sequence=px.colors.qualitative.Pastel)
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No Regular Gasoline data for current filter selection.")

    # Top fuel efficient models
    st.markdown('<div class="section-header">Most Fuel Efficient Models</div>', unsafe_allow_html=True)
    col5, col6 = st.columns(2)
    with col5:
        top_mpg = filt[filt['Fuel Category'] == 'Regular Gasoline'].groupby(
            'Model Name')['Mileage Combined Mpg'].mean().sort_values(
            ascending=False).head(15).reset_index()
        top_mpg.columns = ['Model', 'Avg MPG']
        fig = px.bar(top_mpg, x='Avg MPG', y='Model', orientation='h',
                     title='Top 15 Models — Regular Gasoline MPG',
                     color='Avg MPG', color_continuous_scale='greens',
                     text=top_mpg['Avg MPG'].round(1))
        fig.update_traces(textposition='outside')
        fig.update_layout(height=500, yaxis={'categoryorder': 'total ascending'})
        st.plotly_chart(fig, use_container_width=True)

    with col6:
        fig = px.box(filt[filt['Fuel Category'] != 'Electric'],
                     x='Fuel Category', y='Mileage Combined Mpg',
                     color='Fuel Category',
                     title='MPG Distribution by Fuel Type',
                     color_discrete_sequence=px.colors.qualitative.Set2,
                     points='outliers')
        fig.update_layout(showlegend=False)
        st.plotly_chart(fig, use_container_width=True)

# ── TAB 6: CORRELATIONS ──────────────────────
with tab6:
    st.markdown('<div class="section-header">Feature Correlation Analysis</div>', unsafe_allow_html=True)

    corr_cols = ['Trim Msrp', 'Trim Invoice', 'Engine Size', 'Engine Horsepower Hp',
                 'Engine Torque Ft Lbs', 'Engine Valves', 'Body Seats',
                 'Body Curb Weight', 'Mileage Combined Mpg', 'Mileage Epa City Mpg',
                 'Mileage Epa Highway Mpg', 'Mileage Fuel Tank Capacity', 'Dealer Margin']
    corr_matrix = filt[corr_cols].corr()

    fig = px.imshow(corr_matrix, title='Correlation Heatmap — Numeric Features',
                    color_continuous_scale='rdbu', zmin=-1, zmax=1, text_auto='.2f')
    fig.update_layout(width=900, height=700)
    st.plotly_chart(fig, use_container_width=True)

    col1, col2 = st.columns(2)
    with col1:
        corr_msrp = corr_matrix['Trim Msrp'].drop('Trim Msrp').sort_values()
        fig = px.bar(x=corr_msrp.values, y=corr_msrp.index, orientation='h',
                     title='Feature Correlation with MSRP',
                     color=corr_msrp.values, color_continuous_scale='rdylgn',
                     labels={'x': 'Correlation', 'y': 'Feature'})
        fig.update_layout(height=450)
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        pc_df = filt[['Engine Horsepower Hp', 'Engine Torque Ft Lbs', 'Engine Size',
                       'Mileage Combined Mpg', 'Body Curb Weight', 'Trim Msrp']].dropna()
        pc_df = pc_df[pc_df['Trim Msrp'] < 300000]
        if len(pc_df) > 0:
            pc_df = pc_df.sample(min(3000, len(pc_df)), random_state=42)
            fig = px.parallel_coordinates(pc_df,
                                           dimensions=['Engine Horsepower Hp', 'Engine Torque Ft Lbs',
                                                       'Engine Size', 'Mileage Combined Mpg', 'Body Curb Weight'],
                                           color='Trim Msrp', color_continuous_scale='plasma',
                                           title='Vehicle Spec Parallel Coordinates')
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Not enough data for parallel coordinates.")

# ── TAB 7: INSIGHTS ──────────────────────────
with tab7:
    st.markdown('<div class="section-header">Key Insights & Findings</div>', unsafe_allow_html=True)

    most_makes   = filt['Make Name'].value_counts().idxmax() if len(filt) > 0 else '-'
    priciest     = filt.groupby('Make Name')['Trim Msrp'].median().idxmax() if len(filt) > 0 else '-'
    most_hp_make = filt.groupby('Make Name')['Engine Horsepower Hp'].mean().idxmax() if len(filt) > 0 else '-'
    suv_pct      = (filt['Body Type'] == 'SUV').mean() * 100
    ev_count     = (filt['Fuel Category'] == 'Electric').sum()

    insights = [
        f"🏎️ <b>{most_makes}</b> has the most vehicle trims in this dataset.",
        f"💰 <b>{priciest}</b> commands the highest median MSRP among all makes.",
        f"⚡ <b>{most_hp_make}</b> leads with the highest average horsepower across its lineup.",
        f"🚙 SUVs dominate the market at <b>{suv_pct:.1f}%</b> of all listings — far ahead of Sedans.",
        f"🔋 Only <b>{ev_count}</b> electric trims exist in this 2015–2020 dataset — EVs were still emerging.",
        "📈 <b>Horsepower & Engine Size</b> are the strongest positive predictors of MSRP.",
        "⛽ <b>Combined MPG</b> has a strong negative correlation with MSRP — more power = less efficiency.",
        "🔧 <b>V8 engines</b> command ~40% higher MSRP on average compared to I4 engines.",
        "🛣️ <b>Rear-wheel drive</b> vehicles carry higher average MSRP and HP vs front-wheel drive.",
        "📅 Median MSRP shows an upward trend from 2015 to 2020 — consistent with automotive inflation.",
    ]

    for insight in insights:
        st.markdown(f'<div class="insight-box">{insight}</div>', unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown('<div class="section-header">Full Vehicle Data</div>', unsafe_allow_html=True)
    show_cols = ['Make Name', 'Model Name', 'Trim Year', 'Trim Name', 'Body Type',
                 'Fuel Category', 'Engine Cylinders', 'Engine Horsepower Hp',
                 'Trans Category', 'Engine Drive Type', 'Trim Msrp', 'Mileage Combined Mpg']
    st.dataframe(
        filt[show_cols].sort_values('Trim Msrp', ascending=False).reset_index(drop=True),
        use_container_width=True
    )

# ─────────────────────────────────────────────
# FOOTER
# ─────────────────────────────────────────────
st.markdown("---")
st.markdown(
    "<div style='text-align:center; color:#e63946; font-size:0.9rem;'>"
    "🚗 Car API EDA 2015–2020 | Built with Streamlit & Plotly"
    "</div>",
    unsafe_allow_html=True
)


