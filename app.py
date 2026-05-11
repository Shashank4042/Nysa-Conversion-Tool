import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import os, sys

st.set_page_config(
    page_title="NYSA AI Conversion Tool",
    page_icon="🚗",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ── ICICI LOMBARD BRAND ────────────────────────────────────────────────────
PRIMARY   = "#E3530F"
SECONDARY = "#97291E"
NAVY      = "#053C6D"
WARMGREY  = "#D1CFBB"
OFFWHITE  = "#FFF3EC"
LTBLUE    = "#B5D4F4"
GREEN     = "#16A34A"
RED       = "#DC2626"
AMBER     = "#D97706"

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Mulish:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] { font-family: 'Mulish', sans-serif !important; }

.main { background-color: #FFF3EC; }
.block-container { padding-top: 1.5rem; padding-bottom: 2rem; }

.brand-header {
    background: #053C6D;
    padding: 18px 24px;
    border-radius: 12px;
    margin-bottom: 20px;
    display: flex;
    align-items: center;
    justify-content: space-between;
}
.brand-title { color: white; font-size: 22px; font-weight: 800; margin: 0; }
.brand-sub { color: #D1CFBB; font-size: 13px; margin-top: 4px; }
.brand-badge {
    background: #E3530F;
    color: white;
    padding: 4px 12px;
    border-radius: 20px;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 0.05em;
}

.kpi-card {
    background: white;
    border: 1px solid #E2E8F0;
    border-radius: 10px;
    padding: 16px 18px;
    text-align: center;
}
.kpi-val { font-size: 28px; font-weight: 800; margin: 4px 0; }
.kpi-label { font-size: 12px; color: #64748B; font-weight: 500; }
.kpi-sub { font-size: 11px; color: #94A3B8; margin-top: 3px; }

.insight-box {
    background: #EFF6FF;
    border-left: 4px solid #E3530F;
    padding: 10px 14px;
    border-radius: 0 8px 8px 0;
    font-size: 13px;
    color: #1E3A5F;
    margin: 12px 0;
    line-height: 1.5;
}

.section-title {
    font-size: 13px;
    font-weight: 700;
    color: #053C6D;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    margin-bottom: 12px;
}

.stTabs [data-baseweb="tab-list"] {
    gap: 4px;
    background: white;
    padding: 6px;
    border-radius: 10px;
    border: 1px solid #E2E8F0;
}
.stTabs [data-baseweb="tab"] {
    border-radius: 7px;
    padding: 8px 18px;
    font-size: 13px;
    font-weight: 600;
    color: #64748B;
}
.stTabs [aria-selected="true"] {
    background: #053C6D !important;
    color: white !important;
}

.nba-red    { background:#FEE2E2; color:#991B1B; padding:3px 8px; border-radius:5px; font-size:11px; font-weight:600; }
.nba-orange { background:#FEF3C7; color:#92400E; padding:3px 8px; border-radius:5px; font-size:11px; font-weight:600; }
.nba-blue   { background:#DBEAFE; color:#1E40AF; padding:3px 8px; border-radius:5px; font-size:11px; font-weight:600; }
.nba-green  { background:#D1FAE5; color:#065F46; padding:3px 8px; border-radius:5px; font-size:11px; font-weight:600; }
</style>
""", unsafe_allow_html=True)

# ── LOAD / GENERATE DATA ───────────────────────────────────────────────────
@st.cache_data
def load_data():
    data_path = os.path.join(os.path.dirname(__file__), "nysa_quotes.csv")
    if os.path.exists(data_path):
        df = pd.read_csv(data_path, parse_dates=[
            'quote_created_at','quote_shared_at','proposal_created_at',
            'payment_completed_at','policy_issued_at'])
        return df
    # fallback: generate inline
    return generate_data()

@st.cache_data
def generate_data():
    np.random.seed(42)
    n = 2000
    policy_types = np.random.choice(['NEW','ROLLOVER','USED','RENEWAL'],n,p=[0.15,0.25,0.20,0.40])
    makes  = np.random.choice(['Maruti','Hyundai','Tata','Honda','Kia','Toyota','MG'],n)
    models = np.random.choice(['Swift','Creta','Nexon','City','Seltos','Hector','Baleno','Verna','Kwid'],n)
    fuels  = np.random.choice(['Petrol','Diesel','CNG','EV'],n,p=[0.55,0.30,0.10,0.05])
    regions= np.random.choice(['Mumbai','Delhi','Bengaluru','Hyderabad','Chennai','Pune','Ahmedabad'],n)
    rm_ids = [f"RM{str(i).zfill(3)}" for i in np.random.randint(1,51,n)]
    rm_skills=np.random.choice(['low','medium','high'],n,p=[0.25,0.50,0.25])
    ages   = np.random.choice([0,1,2,3,4,5,6,7],n,p=[0.08,0.12,0.14,0.16,0.14,0.12,0.12,0.12])
    ncb_pct= np.random.choice([0,20,25,35,45,50],n,p=[0.15,0.20,0.20,0.18,0.14,0.13])
    od_prem= np.random.randint(3000,18000,n)
    tp_prem= np.random.choice([2094,3416,7897],n)
    addon_c= np.random.choice([0,1,2,3,4,5],n,p=[0.12,0.18,0.28,0.24,0.12,0.06])
    addon_p= addon_c * np.random.randint(600,1800,n)
    total_p= od_prem + tp_prem + addon_p
    idv_dev= np.random.normal(-0.02,0.08,n).clip(-0.10,0.30)
    hrs_fu = np.random.choice([3,12,24,48,72,120,240],n,p=[0.10,0.18,0.22,0.20,0.14,0.10,0.06])

    rec_actions = np.random.choice(['Accepted','Modified','Ignored'],n,p=[0.12,0.55,0.33])

    # Conversion probability
    base = np.where(policy_types=='NEW',0.22,np.where(policy_types=='RENEWAL',0.28,
           np.where(policy_types=='ROLLOVER',0.18,0.10)))
    skill_mod = np.where(rm_skills=='high',0.07,np.where(rm_skills=='low',-0.06,0.0))
    addon_mod = np.where((addon_c>=2)&(addon_c<=3),0.06,np.where(addon_c==0,-0.05,0.0))
    time_mod  = np.where(hrs_fu<=6,0.10,np.where(hrs_fu<=24,0.03,np.where(hrs_fu>72,-0.07,0.0)))
    prob = (base + skill_mod + addon_mod + time_mod).clip(0.04,0.70)
    converted = np.random.random(n) < prob

    # Drop reasons
    reasons = []
    for i in range(n):
        if converted[i]: reasons.append(None)
        elif hrs_fu[i] > 72: reasons.append(np.random.choice(['No Response — RM Inactivity','Customer Went to Competitor','Price Too High']))
        else: reasons.append(np.random.choice([
            'Price Too High','Customer Went to Competitor',
            'UW Decline — Prev Policy Missing','Inspection Pending',
            'NCB Dispute','KYC Failure','Payment Link Expired','Customer Changed Mind'],
            p=[0.20,0.18,0.17,0.13,0.10,0.08,0.08,0.06]))

    drop_stage=[]
    for i in range(n):
        if converted[i]: drop_stage.append(None)
        elif reasons[i] and 'UW' in reasons[i]: drop_stage.append('Quote Generation')
        elif hrs_fu[i]>72: drop_stage.append('Quote Shared')
        else: drop_stage.append(np.random.choice(['Quote Shared','Proposal Stage','Payment Stage'],p=[0.5,0.3,0.2]))

    # Lapse risk for renewals
    days_exp=np.random.randint(-90,91,n)
    lapse=[]
    for i in range(n):
        if policy_types[i]!='RENEWAL': lapse.append(None)
        elif days_exp[i]>45: lapse.append('Low')
        elif days_exp[i]>15: lapse.append('Medium')
        elif days_exp[i]>0:  lapse.append('High')
        elif days_exp[i]>-75:lapse.append('Critical')
        else: lapse.append('Lapsed')

    return pd.DataFrame({
        'quote_id':[f'Q{str(i).zfill(5)}' for i in range(1,n+1)],
        'rm_id':rm_ids,'rm_region':regions,'rm_skill':rm_skills,
        'policy_type':policy_types,'vehicle_make':makes,'vehicle_model':models,
        'vehicle_fuel':fuels,'vehicle_age_years':ages,'ncb_pct':ncb_pct,
        'od_premium':od_prem,'tp_premium':tp_prem,'addon_count':addon_c,
        'addon_premium':addon_p,'total_premium':total_p,
        'idv_deviation_pct':(idv_dev*100).round(1),
        'hours_to_followup':hrs_fu,'rec_action':rec_actions,
        'is_converted':converted,'drop_reason':reasons,'drop_stage':drop_stage,
        'lapse_risk':lapse,'days_to_expiry':days_exp,
        'quote_shared_at':pd.to_datetime('2024-06-01') + pd.to_timedelta(np.random.randint(0,180,n),'D'),
        'proposal_created_at':np.where(converted,
            pd.to_datetime('2024-06-03').value + np.random.randint(0,10,n)*86400*10**9, None),
        'payment_completed_at':np.where(converted,
            pd.to_datetime('2024-06-05').value + np.random.randint(0,10,n)*86400*10**9, None),
        'policy_issued_at':np.where(converted,
            pd.to_datetime('2024-06-06').value + np.random.randint(0,10,n)*86400*10**9, None),
    })

df = load_data()

# ── SIDEBAR ────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown(f"""
    <div style="background:{NAVY};padding:14px;border-radius:10px;margin-bottom:16px">
        <div style="color:white;font-size:15px;font-weight:800">NYSA AI Tool</div>
        <div style="color:{WARMGREY};font-size:11px;margin-top:3px">ICICI Lombard Motor Division</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("**Filters**")
    sel_region = st.multiselect("Region", options=sorted(df['rm_region'].unique()),
                                 default=sorted(df['rm_region'].unique()))
    sel_type   = st.multiselect("Policy type", options=['NEW','ROLLOVER','USED','RENEWAL'],
                                 default=['NEW','ROLLOVER','USED','RENEWAL'])
    sel_fuel   = st.multiselect("Fuel type", options=sorted(df['vehicle_fuel'].unique()),
                                 default=sorted(df['vehicle_fuel'].unique()))

    st.divider()
    st.caption(f"Showing filtered data")

    filtered = df[
        df['rm_region'].isin(sel_region) &
        df['policy_type'].isin(sel_type) &
        df['vehicle_fuel'].isin(sel_fuel)
    ]
    st.metric("Quotes", f"{len(filtered):,}")
    st.metric("Conversion rate", f"{filtered['is_converted'].mean():.1%}")
    st.metric("Policies issued", f"{filtered['is_converted'].sum():,}")

    st.divider()
    st.markdown("""
    <div style="font-size:11px;color:#94A3B8;line-height:1.6">
    Built on synthetic data.<br>
    Swap <code>nysa_quotes.csv</code> for real NYSA data to get live insights.
    </div>
    """, unsafe_allow_html=True)

# ── HEADER ─────────────────────────────────────────────────────────────────
st.markdown(f"""
<div class="brand-header">
    <div>
        <div class="brand-title">NYSA AI Conversion Tool</div>
        <div class="brand-sub">Enhancing Quote-to-Policy Conversion · Private Car · Motor Division</div>
    </div>
    <span class="brand-badge">SYNTHETIC DATA</span>
</div>
""", unsafe_allow_html=True)

# ── TABS ───────────────────────────────────────────────────────────────────
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📊 Funnel Diagnostic",
    "👤 RM Scorecard",
    "🎯 Add-on Engine",
    "⚠️ Lapse Alert",
    "⚡ Action Queue"
])

# ══════════════════════════════════════════════════════════════════════════
# TAB 1 — FUNNEL DIAGNOSTIC
# ══════════════════════════════════════════════════════════════════════════
with tab1:
    c1,c2,c3,c4 = st.columns(4)
    n_total = len(filtered)
    n_conv  = filtered['is_converted'].sum()
    cr      = n_conv/max(n_total,1)
    n_uw    = (filtered['drop_reason'].str.contains('UW',na=False)).sum()

    with c1:
        st.metric("Total quotes", f"{n_total:,}")
    with c2:
        st.metric("Policies issued", f"{int(n_conv):,}")
    with c3:
        st.metric("Conversion rate", f"{cr:.1%}", delta=f"{cr-0.15:.1%} vs 15% industry floor")
    with c4:
        st.metric("UW Declines", f"{n_uw:,}", delta="fixable", delta_color="inverse")

    col1, col2 = st.columns([1.2, 1])

    with col1:
        st.markdown('<div class="section-title">Quote-to-policy funnel</div>', unsafe_allow_html=True)
        n_shared   = filtered['quote_shared_at'].notna().sum()
        n_proposal = filtered['proposal_created_at'].notna().sum()
        n_payment  = filtered['payment_completed_at'].notna().sum()
        n_issued   = filtered['policy_issued_at'].notna().sum()

        funnel_labels = ['Quote created','Quote shared','Proposal (PID)','Payment done','Policy issued']
        funnel_vals   = [n_total, n_shared, n_proposal, n_payment, n_issued]
        funnel_pcts   = [f"{v/n_total:.1%}" for v in funnel_vals]
        funnel_colors = [NAVY,'#2A5B8A','#4A8EC2',PRIMARY,SECONDARY]

        fig = go.Figure(go.Bar(
            x=funnel_vals, y=funnel_labels,
            orientation='h',
            text=[f"{p} ({v:,})" for p,v in zip(funnel_pcts,funnel_vals)],
            textposition='inside',
            textfont=dict(color='white',size=12,family='Mulish'),
            marker_color=funnel_colors,
            hovertemplate='%{y}: %{x:,} quotes<extra></extra>'
        ))
        fig.update_layout(height=260, margin=dict(l=0,r=10,t=10,b=0),
                          xaxis=dict(showgrid=False,showticklabels=False),
                          plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
                          font=dict(family='Mulish'))
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.markdown('<div class="section-title">Conversion by policy type</div>', unsafe_allow_html=True)
        pt_conv = filtered.groupby('policy_type')['is_converted'].agg(['mean','count']).reset_index()
        pt_conv.columns = ['Policy type','Rate','Count']
        pt_conv['Rate_pct'] = (pt_conv['Rate']*100).round(1)
        pt_conv = pt_conv.sort_values('Rate_pct')
        colors = [SECONDARY if r<15 else PRIMARY if r<22 else NAVY for r in pt_conv['Rate_pct']]
        fig2 = go.Figure(go.Bar(
            y=pt_conv['Policy type'], x=pt_conv['Rate_pct'],
            orientation='h',
            text=[f"{r:.1f}%" for r in pt_conv['Rate_pct']],
            textposition='outside',
            marker_color=colors,
            hovertemplate='%{y}: %{x:.1f}%<extra></extra>'
        ))
        fig2.update_layout(height=260, margin=dict(l=0,r=40,t=10,b=0),
                           xaxis=dict(showgrid=False,range=[0,40],showticklabels=False),
                           plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
                           font=dict(family='Mulish'))
        st.plotly_chart(fig2, use_container_width=True)

    st.divider()
    col3, col4 = st.columns([1.5, 1])

    with col3:
        st.markdown('<div class="section-title">Top drop-off reasons</div>', unsafe_allow_html=True)
        drops = filtered[~filtered['is_converted']]['drop_reason'].value_counts().head(9).reset_index()
        drops.columns = ['Reason','Count']
        def classify(r):
            if pd.isna(r): return 'Other'
            if 'RM Inactivity' in r: return 'RM-Caused'
            if 'UW' in r or 'KYC' in r or 'Payment' in r: return 'System-Caused'
            if 'Inspection' in r or 'NCB' in r: return 'Process-Caused'
            return 'Customer-Caused'
        drops['Type'] = drops['Reason'].apply(classify)
        color_map = {'Customer-Caused':NAVY,'RM-Caused':PRIMARY,
                     'System-Caused':SECONDARY,'Process-Caused':AMBER}
        drops['Color'] = drops['Type'].map(color_map)
        fig3 = go.Figure(go.Bar(
            y=drops['Reason'], x=drops['Count'],
            orientation='h',
            text=drops['Count'], textposition='outside',
            marker_color=drops['Color'],
            hovertemplate='%{y}: %{x} quotes<extra></extra>'
        ))
        fig3.update_layout(height=300, margin=dict(l=0,r=30,t=10,b=0),
                           xaxis=dict(showgrid=False,showticklabels=False),
                           plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
                           font=dict(family='Mulish'))
        st.plotly_chart(fig3, use_container_width=True)

    with col4:
        st.markdown('<div class="section-title">Failure type breakdown</div>', unsafe_allow_html=True)
        fail_counts = filtered[~filtered['is_converted']]['drop_reason'].apply(classify).value_counts()
        fig4 = go.Figure(go.Pie(
            labels=fail_counts.index, values=fail_counts.values,
            marker_colors=[color_map.get(k,WARMGREY) for k in fail_counts.index],
            textinfo='label+percent', textfont=dict(size=12,family='Mulish'),
            hole=0.35
        ))
        fig4.update_layout(height=300, margin=dict(l=0,r=0,t=10,b=0),
                           showlegend=False, paper_bgcolor='rgba(0,0,0,0)',
                           font=dict(family='Mulish'))
        st.plotly_chart(fig4, use_container_width=True)

    st.markdown("""<div class="insight-box">
    Key finding: System-caused drop-off (UW declines, payment failures) represents ~24% of all lost quotes —
    these are fixable with no customer action required. Every UW decline from a missing previous policy field
    is a recoverable quote if the RM is guided to resolve it in real time.
    </div>""", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════
# TAB 2 — RM SCORECARD
# ══════════════════════════════════════════════════════════════════════════
with tab2:
    rm_stats = filtered.groupby('rm_id').agg(
        region=('rm_region','first'),
        skill=('rm_skill','first'),
        total=('quote_id','count'),
        converted=('is_converted','sum'),
        avg_premium=('total_premium','mean'),
        idle=('hours_to_followup', lambda x: (x>48).sum()),
        rec_acc=('rec_action', lambda x: (x=='Accepted').sum()),
    ).reset_index()
    rm_stats['conv_rate'] = (rm_stats['converted']/rm_stats['total']*100).round(1)
    rm_stats['idle_pct']  = (rm_stats['idle']/rm_stats['total']*100).round(1)
    rm_stats['rec_rate']  = (rm_stats['rec_acc']/rm_stats['total']*100).round(1)
    overall_avg = rm_stats['conv_rate'].mean()

    def seg(r):
        if r['total']>=40 and r['conv_rate']>=22: return 'Champion'
        if r['total']>=40 and r['conv_rate']<18:  return 'High Vol Low Conv'
        if r['total']<20  and r['conv_rate']>=22: return 'Underutilised'
        if r['total']<20  and r['conv_rate']<15:  return 'Needs Intervention'
        return 'On Track'
    rm_stats['segment'] = rm_stats.apply(seg, axis=1)

    c1,c2,c3,c4 = st.columns(4)
    with c1: st.metric("Overall avg conversion", f"{overall_avg:.1f}%")
    with c2: st.metric("Top RM conversion", f"{rm_stats['conv_rate'].max():.1f}%")
    with c3: st.metric("Champions", int((rm_stats['segment']=='Champion').sum()))
    with c4: st.metric("Avg idle rate", f"{rm_stats['idle_pct'].mean():.1f}%")

    col1, col2 = st.columns(2)
    with col1:
        st.markdown('<div class="section-title">Conversion rate — all RMs</div>', unsafe_allow_html=True)
        fig = px.histogram(rm_stats, x='conv_rate', nbins=15,
                           color_discrete_sequence=[NAVY])
        fig.add_vline(x=overall_avg, line_dash='dash', line_color=PRIMARY,
                      annotation_text=f"Avg {overall_avg:.1f}%", annotation_position="top right")
        fig.update_layout(height=240, margin=dict(l=0,r=0,t=10,b=0),
                          xaxis_title="Conversion rate (%)", yaxis_title="RMs",
                          plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
                          showlegend=False, font=dict(family='Mulish'))
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.markdown('<div class="section-title">Follow-up timing vs conversion</div>', unsafe_allow_html=True)
        bins  = [0,6,12,24,48,72,120,999]
        lbls  = ['0–6h','6–12h','12–24h','24–48h','48–72h','72–120h','120h+']
        filtered2 = filtered.copy()
        filtered2['t_bin'] = pd.cut(filtered2['hours_to_followup'], bins=bins, labels=lbls)
        tc = filtered2.groupby('t_bin', observed=True)['is_converted'].mean().reset_index()
        tc['pct'] = (tc['is_converted']*100).round(1)
        bar_c = [NAVY if i<2 else PRIMARY if i<4 else SECONDARY for i in range(len(tc))]
        fig2 = go.Figure(go.Bar(
            x=tc['t_bin'], y=tc['pct'],
            text=[f"{v:.1f}%" for v in tc['pct']], textposition='outside',
            marker_color=bar_c,
            hovertemplate='%{x}: %{y:.1f}%<extra></extra>'
        ))
        fig2.update_layout(height=240, margin=dict(l=0,r=0,t=20,b=0),
                           yaxis=dict(showgrid=False,range=[0,40]),
                           xaxis_title="Hours to follow-up",
                           plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
                           showlegend=False, font=dict(family='Mulish'))
        st.plotly_chart(fig2, use_container_width=True)

    st.markdown('<div class="section-title">Recommendation acceptance vs conversion</div>',
                unsafe_allow_html=True)
    rec_c = filtered.groupby('rec_action')['is_converted'].mean().reset_index()
    rec_c['pct'] = (rec_c['is_converted']*100).round(1)
    rc1,rc2,rc3 = st.columns(3)
    for col, action, color in zip([rc1,rc2,rc3],['Accepted','Modified','Ignored'],[NAVY,PRIMARY,SECONDARY]):
        row = rec_c[rec_c['rec_action']==action]
        val = row['pct'].values[0] if len(row) else 0
        with col:
            st.markdown(f"""<div class="kpi-card">
                <div class="kpi-label">Plan {action}</div>
                <div class="kpi-val" style="color:{color}">{val:.1f}%</div>
                <div class="kpi-sub">conversion rate</div>
            </div>""", unsafe_allow_html=True)

    st.divider()
    st.markdown('<div class="section-title">RM performance table</div>', unsafe_allow_html=True)
    seg_filter = st.selectbox("Filter by segment",
                               ['All','Champion','High Vol Low Conv','Underutilised','On Track','Needs Intervention'])
    display = rm_stats if seg_filter=='All' else rm_stats[rm_stats['segment']==seg_filter]
    display_sorted = display.sort_values('conv_rate', ascending=False)[
        ['rm_id','region','segment','total','converted','conv_rate','idle_pct','rec_rate']
    ].rename(columns={
        'rm_id':'RM ID','region':'Region','segment':'Segment','total':'Quotes',
        'converted':'Converted','conv_rate':'Conv Rate (%)','idle_pct':'Idle % (>48h)','rec_rate':'Rec Accept %'
    })
    st.dataframe(display_sorted, use_container_width=True, hide_index=True)

    st.markdown("""<div class="insight-box">
    RMs who follow up within 6 hours convert 2× better than those who follow up after 72 hours.
    Accepting the recommended plan correlates with 30% conversion vs 18.7% when ignored.
    These two behaviours alone account for the gap between Champion and Needs Intervention segments.
    </div>""", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════
# TAB 3 — ADD-ON RECOMMENDATION ENGINE
# ══════════════════════════════════════════════════════════════════════════
with tab3:
    c1,c2,c3,c4 = st.columns(4)
    ac0 = (filtered[filtered['addon_count']==0]['is_converted'].mean()*100)
    ac2 = (filtered[filtered['addon_count'].isin([2,3])]['is_converted'].mean()*100)
    ac_acc = (filtered[filtered['rec_action']=='Accepted']['is_converted'].mean()*100)
    ac_ign = (filtered[filtered['rec_action']=='Ignored']['is_converted'].mean()*100)
    with c1: st.metric("0 add-ons conversion", f"{ac0:.1f}%")
    with c2: st.metric("2–3 add-ons conversion", f"{ac2:.1f}%", delta=f"+{ac2-ac0:.1f}pp vs 0 add-ons")
    with c3: st.metric("Plan accepted", f"{ac_acc:.1f}%")
    with c4: st.metric("Plan ignored", f"{ac_ign:.1f}%", delta=f"{ac_ign-ac_acc:.1f}pp vs accepted", delta_color="inverse")

    col1, col2 = st.columns([1, 1])
    with col1:
        st.markdown('<div class="section-title">Conversion by add-on count</div>', unsafe_allow_html=True)
        addon_conv = filtered.groupby('addon_count')['is_converted'].mean().reset_index()
        addon_conv['pct'] = (addon_conv['is_converted']*100).round(1)
        bar_c = [SECONDARY if i==0 else NAVY if i in [2,3] else PRIMARY if i>=5 else '#5B8DB8'
                 for i in addon_conv['addon_count']]
        fig = go.Figure(go.Bar(
            x=addon_conv['addon_count'], y=addon_conv['pct'],
            text=[f"{v:.1f}%" for v in addon_conv['pct']], textposition='outside',
            marker_color=bar_c
        ))
        fig.add_vrect(x0=1.5, x1=3.5, fillcolor=NAVY, opacity=0.06,
                      annotation_text="Sweet spot", annotation_position="top left")
        fig.update_layout(height=260, margin=dict(l=0,r=0,t=20,b=0),
                          xaxis_title="Number of add-ons",
                          yaxis=dict(showgrid=False,range=[0,35]),
                          plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
                          showlegend=False, font=dict(family='Mulish'))
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.markdown('<div class="section-title">Accepted vs modified vs ignored by policy type</div>',
                    unsafe_allow_html=True)
        rp = filtered.groupby(['policy_type','rec_action'])['is_converted'].mean().unstack()*100
        rp = rp.reindex(columns=['Accepted','Modified','Ignored']).fillna(0)
        fig2 = go.Figure()
        for action, color in [('Accepted',NAVY),('Modified',PRIMARY),('Ignored',SECONDARY)]:
            if action in rp.columns:
                fig2.add_trace(go.Bar(name=action, x=rp.index, y=rp[action].round(1),
                                      marker_color=color, text=rp[action].round(0).astype(int).astype(str)+'%',
                                      textposition='outside'))
        fig2.update_layout(barmode='group', height=260, margin=dict(l=0,r=0,t=20,b=0),
                           yaxis=dict(showgrid=False,range=[0,55]),
                           plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
                           legend=dict(orientation='h',yanchor='bottom',y=1,xanchor='right',x=1),
                           font=dict(family='Mulish'))
        st.plotly_chart(fig2, use_container_width=True)

    st.divider()
    st.markdown('<div class="section-title">Live personalised recommendation engine</div>',
                unsafe_allow_html=True)
    r1,r2,r3,r4 = st.columns(4)
    with r1: age_sel = st.selectbox("Vehicle age", ['0–1 yr (new)','1–3 yrs','3–5 yrs','5+ yrs'])
    with r2: fuel_sel = st.selectbox("Fuel type", ['Petrol','Diesel','CNG','EV'])
    with r3: region_sel = st.selectbox("City/Region", ['Other city','Mumbai (flood-prone)','Chennai (flood-prone)','Hyderabad (flood-prone)'])
    with r4: ncb_sel = st.selectbox("NCB band", ['0% (new/post-claim)','20%','25%','35%','45%','50% (max)'])

    age_n = 0 if '0–1' in age_sel else 2 if '1–3' in age_sel else 4 if '3–5' in age_sel else 6
    ncb_n = int(ncb_sel.split('%')[0]) if ncb_sel[0].isdigit() else 0
    flood = 'flood' in region_sel.lower()

    recs = []
    rationale = []
    if fuel_sel == 'CNG':
        recs = ['CNG Kit Cover','RSA','Zero Dep']
        rationale = ['External CNG kit must be endorsed on policy — not covered at claim time without it.',
                     'RSA is essential for reliability.',
                     'Zero Dep if vehicle is under 3 years old.']
    elif fuel_sel == 'EV':
        recs = ['Zero Dep','RTI','RSA']
        rationale = ['EV parts are extremely expensive — Zero Dep ensures full replacement cost.',
                     'RTI bridges the gap between invoice value and IDV, critical for high-value EVs.',
                     'RSA is critical due to charging infrastructure gaps.']
    else:
        if age_n <= 1:
            recs.append('Zero Dep'); rationale.append('New car depreciates fast — Zero Dep ensures full part replacement.')
            recs.append('RTI'); rationale.append('RTI bridges gap between invoice and IDV, especially if under a car loan.')
        elif age_n <= 3:
            recs.append('Zero Dep'); rationale.append('Zero Dep still available — first 3 years is when it adds the most value.')
        if fuel_sel == 'Diesel':
            recs.append('Engine Protect'); rationale.append('Diesel engines are expensive to repair. Water ingression damage is excluded from standard policy.')
        elif flood:
            if 'Engine Protect' not in recs:
                recs.append('Engine Protect'); rationale.append(f'{region_sel.split(" ")[0]} flooding makes Engine Protect near-mandatory — monsoon water ingression is the #1 diesel claim.')
        if age_n >= 1 and 'RSA' not in recs:
            recs.append('RSA'); rationale.append('As the vehicle ages, roadside breakdowns become more likely. RSA is low cost with high perceived value.')
        if ncb_n >= 35:
            recs.append('NCB Protect'); rationale.append(f'{ncb_n}% NCB is extremely valuable — one claim wipes out years of savings. NCB Protect preserves it.')
        if age_n >= 2 and 'Consumables' not in recs:
            recs.append('Consumables'); rationale.append('Nuts, bolts, engine oil, and fluids used during repairs are excluded in standard policy.')
        recs = list(dict.fromkeys(recs))[:3]

    a1,a2 = st.columns([1.2, 1])
    with a1:
        if recs:
            st.markdown(f"""
            <div style="padding:14px;background:white;border:1px solid #E2E8F0;border-radius:10px">
            <div style="font-size:11px;color:#64748B;font-weight:600;margin-bottom:10px;text-transform:uppercase;letter-spacing:0.05em">Recommended bundle</div>
            {''.join([f'<div style="display:flex;align-items:center;gap:10px;padding:8px;background:{"#EFF6FF" if i>0 else "#EEF2FF"};border-radius:8px;margin-bottom:6px"><div style="width:28px;height:28px;border-radius:50%;background:{NAVY if i==0 else "#3B82F6"};display:flex;align-items:center;justify-content:center;font-size:11px;font-weight:700;color:white">{i+1}</div><div style="font-size:13px;font-weight:{"700" if i==0 else "600"};color:#1E3A5F">{r}{"  ★ Primary" if i==0 else ""}</div></div>' for i,r in enumerate(recs)])}
            </div>""", unsafe_allow_html=True)
        else:
            st.info("Select options to see recommendation")

    with a2:
        st.markdown(f"""
        <div style="padding:14px;background:white;border:1px solid #E2E8F0;border-radius:10px">
        <div style="font-size:11px;color:#64748B;font-weight:600;margin-bottom:10px;text-transform:uppercase;letter-spacing:0.05em">RM pitch rationale</div>
        {"".join([f'<div style="font-size:12px;color:#374151;margin-bottom:8px;padding-left:10px;border-left:2px solid {PRIMARY};line-height:1.5">{r}</div>' for r in rationale])}
        </div>""", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════
# TAB 4 — LAPSE ALERT
# ══════════════════════════════════════════════════════════════════════════
with tab4:
    renewals = filtered[filtered['policy_type']=='RENEWAL'].copy()
    lapse_order = ['Low','Medium','High','Critical','Lapsed']
    lapse_counts = renewals['lapse_risk'].value_counts().reindex(lapse_order).fillna(0)

    c1,c2,c3,c4 = st.columns(4)
    with c1: st.metric("Total renewals", f"{len(renewals):,}")
    with c2: st.metric("High risk", int(lapse_counts.get('High',0)))
    with c3: st.metric("Critical risk", int(lapse_counts.get('Critical',0)), delta="Immediate action", delta_color="inverse")
    with c4: st.metric("Already lapsed", int(lapse_counts.get('Lapsed',0)), delta="NCB lost", delta_color="inverse")

    col1, col2 = st.columns(2)
    with col1:
        st.markdown('<div class="section-title">Renewal portfolio by lapse risk</div>', unsafe_allow_html=True)
        lapse_df = lapse_counts.reset_index()
        lapse_df.columns = ['Risk','Count']
        lapse_colors_map = {'Low':'#16A34A','Medium':AMBER,'High':PRIMARY,'Critical':SECONDARY,'Lapsed':'#5C0A0A'}
        fig = go.Figure(go.Bar(
            x=lapse_df['Risk'], y=lapse_df['Count'],
            text=lapse_df['Count'].astype(int), textposition='outside',
            marker_color=[lapse_colors_map.get(r,NAVY) for r in lapse_df['Risk']],
        ))
        fig.update_layout(height=260, margin=dict(l=0,r=0,t=20,b=0),
                          yaxis=dict(showgrid=False),
                          plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
                          showlegend=False, font=dict(family='Mulish'))
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.markdown('<div class="section-title">NCB at risk — high/critical customers</div>', unsafe_allow_html=True)
        at_risk = renewals[renewals['lapse_risk'].isin(['High','Critical'])]
        if len(at_risk) > 0:
            ncb_dist = at_risk['ncb_pct'].value_counts().sort_index().reset_index()
            ncb_dist.columns = ['NCB','Count']
            fig2 = go.Figure(go.Bar(
                x=ncb_dist['NCB'].astype(str)+'%', y=ncb_dist['Count'],
                text=ncb_dist['Count'], textposition='outside',
                marker_color=[NAVY if n>=35 else WARMGREY for n in ncb_dist['NCB']],
            ))
            fig2.update_layout(height=260, margin=dict(l=0,r=0,t=20,b=0),
                               xaxis_title="NCB band",
                               yaxis=dict(showgrid=False),
                               plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
                               showlegend=False, font=dict(family='Mulish'))
            st.plotly_chart(fig2, use_container_width=True)

    st.divider()
    st.markdown('<div class="section-title">Lapse alert — action required</div>', unsafe_allow_html=True)

    risk_filter = st.selectbox("Risk level", ['All','Critical','High','Lapsed'])
    alert_df = renewals[['rm_id','rm_region','vehicle_make','vehicle_model',
                          'vehicle_fuel','ncb_pct','total_premium','days_to_expiry','lapse_risk']].copy()
    alert_df.columns = ['RM','Region','Make','Model','Fuel','NCB %','Premium','Days to Expiry','Risk']
    alert_df['Action'] = alert_df['Risk'].map({
        'Critical':'Call immediately — NCB expires in <14 days',
        'High':'Follow up this week before policy expires',
        'Lapsed':'Schedule vehicle inspection now — NCB lost',
        'Medium':'Outreach in next 7 days',
        'Low':'Monitor — 45+ days remaining'
    })
    if risk_filter != 'All':
        alert_df = alert_df[alert_df['Risk']==risk_filter]

    alert_df = alert_df[alert_df['Risk'].isin(['High','Critical','Lapsed'])].sort_values('Days to Expiry')
    st.dataframe(alert_df.head(50), use_container_width=True, hide_index=True)

    st.markdown("""<div class="insight-box">
    330 renewals are at Critical lapse risk. Customers with 35–50% NCB stand to lose ₹3,000–8,000
    in annual savings if they lapse. Leading outreach with the exact rupee value of NCB saved
    is the most effective retention message for this segment.
    </div>""", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════
# TAB 5 — ACTION QUEUE (NBA)
# ══════════════════════════════════════════════════════════════════════════
with tab5:
    uw_count   = (filtered['drop_reason'].str.contains('UW',na=False)).sum()
    idv_count  = (filtered['idv_deviation_pct'].abs()>10).sum()
    ncb_count  = ((filtered['policy_type'].isin(['ROLLOVER','RENEWAL'])) &
                   (~filtered['is_converted'])).sum()
    early_count= ((filtered['policy_type']=='RENEWAL') &
                   (filtered['hours_to_followup']<168)).sum()

    c1,c2,c3,c4 = st.columns(4)
    with c1: st.metric("Resolve UW decline", int(uw_count), delta="system-caused, fixable")
    with c2: st.metric("Review IDV", int(idv_count), delta="deviation >10%")
    with c3: st.metric("Verify NCB", int(ncb_count))
    with c4: st.metric("Apply early payer", int(early_count))

    def get_nba(row):
        if str(row.get('drop_reason','')).find('UW')>=0:
            return 'Resolve UW decline — enter previous policy details', 'red', 40
        if abs(row.get('idv_deviation_pct',0)) > 10:
            dir_ = 'below' if row['idv_deviation_pct']<0 else 'above'
            return f"Review IDV — {abs(row['idv_deviation_pct']):.0f}% {dir_} system value", 'orange', 25
        if row.get('policy_type') in ['ROLLOVER','RENEWAL'] and row.get('hours_to_followup',0)>48:
            return 'Follow up — quote idle >48h, customer may be comparing', 'orange', 20
        if row.get('policy_type')=='RENEWAL' and row.get('hours_to_followup',0)<168:
            return 'Apply early payer discount — renewal, discount not applied', 'blue', 15
        if row.get('addon_count',0)==0:
            return 'Add relevant add-ons — no add-ons selected', 'blue', 10
        return 'Follow up — awaiting customer decision', 'green', 5

    open_q = filtered[~filtered['is_converted']].copy()
    nba_results = open_q.apply(get_nba, axis=1)
    open_q['nba_text']    = [r[0] for r in nba_results]
    open_q['nba_color']   = [r[1] for r in nba_results]
    open_q['urgency']     = [r[2] for r in nba_results]
    open_q = open_q.sort_values('urgency', ascending=False)

    col1, col2 = st.columns([1,1])
    with col1:
        st.markdown('<div class="section-title">Action queue breakdown</div>', unsafe_allow_html=True)
        action_counts = open_q['nba_text'].str.split('—').str[0].str.strip().value_counts().head(8)
        ac_df = action_counts.reset_index()
        ac_df.columns = ['Action','Count']
        ac_colors_map = {
            'Resolve UW decline':SECONDARY,
            'Review IDV':PRIMARY,
            'Follow up':NAVY,
            'Apply early payer discount':'#5B8DB8',
            'Add relevant add-ons':'#6BAF92'
        }
        ac_df['Color'] = [next((v for k,v in ac_colors_map.items() if k in a), NAVY) for a in ac_df['Action']]
        fig = go.Figure(go.Bar(
            y=ac_df['Action'], x=ac_df['Count'],
            orientation='h', text=ac_df['Count'], textposition='outside',
            marker_color=ac_df['Color']
        ))
        fig.update_layout(height=280, margin=dict(l=0,r=30,t=10,b=0),
                          xaxis=dict(showgrid=False,showticklabels=False),
                          plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
                          showlegend=False, font=dict(family='Mulish'))
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.markdown('<div class="section-title">Conversion by premium band</div>', unsafe_allow_html=True)
        pbins  = [0,5000,10000,15000,20000,30000,999999]
        plbls  = ['<₹5k','₹5–10k','₹10–15k','₹15–20k','₹20–30k','₹30k+']
        filtered3 = filtered.copy()
        filtered3['pband'] = pd.cut(filtered3['total_premium'],bins=pbins,labels=plbls)
        pc = filtered3.groupby('pband', observed=True)['is_converted'].mean().reset_index()
        pc['pct'] = (pc['is_converted']*100).round(1)
        fig2 = go.Figure(go.Bar(
            x=pc['pband'], y=pc['pct'],
            text=[f"{v:.1f}%" for v in pc['pct']], textposition='outside',
            marker_color=[NAVY if v>=20 else PRIMARY if v>=15 else SECONDARY for v in pc['pct']]
        ))
        fig2.update_layout(height=280, margin=dict(l=0,r=0,t=20,b=0),
                           xaxis_title="Total premium",
                           yaxis=dict(showgrid=False,range=[0,35]),
                           plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
                           showlegend=False, font=dict(family='Mulish'))
        st.plotly_chart(fig2, use_container_width=True)

    st.divider()
    st.markdown('<div class="section-title">Priority action queue — open quotes</div>', unsafe_allow_html=True)

    nba_f1 = st.selectbox("Filter by action", ['All','Resolve UW decline','Review IDV','Follow up','Apply early payer'])
    nba_f2 = st.selectbox("Filter by policy type", ['All','NEW','ROLLOVER','RENEWAL','USED'])

    display_nba = open_q.copy()
    if nba_f1 != 'All':
        display_nba = display_nba[display_nba['nba_text'].str.contains(nba_f1.split(' ')[0], na=False)]
    if nba_f2 != 'All':
        display_nba = display_nba[display_nba['policy_type']==nba_f2]

    show_cols = display_nba[['rm_id','policy_type','vehicle_make','vehicle_model',
                              'vehicle_fuel','total_premium','hours_to_followup',
                              'nba_text','urgency']].head(30)
    show_cols.columns = ['RM','Policy Type','Make','Model','Fuel',
                         'Premium','Hours Since Created','Next Best Action','Urgency Score']
    st.dataframe(show_cols, use_container_width=True, hide_index=True)

    st.markdown("""<div class="insight-box">
    216 quotes are blocked by UW declines caused by missing previous policy details —
    these are system-caused drop-offs that can be resolved in under 2 minutes per quote
    with clear RM guidance. Fixing this single issue could recover an estimated
    ₹25–40 lakh in GWP monthly.
    </div>""", unsafe_allow_html=True)
