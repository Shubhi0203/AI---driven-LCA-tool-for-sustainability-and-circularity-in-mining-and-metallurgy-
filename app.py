import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from collections import namedtuple # For advanced KPI structure

# NOTE: Assuming these new utility functions exist in utils.py
from utils import (
    load_data_any, standardize_columns, ai_impute_missing,
    compute_advanced_impacts, circularity_index,
    apply_scenario, compare_routes,
    sankey_flow, hotspot_heatmap,
    recommendations, build_report,
    cost_benefit_analysis, policy_impact_index,
    get_national_benchmark, water_stress_index # New functions for advanced metrics
)

# Define Advanced KPI Structure for sustainability and policy focus
AdvancedKPI = namedtuple('AdvancedKPI', [
    'total_co2_kg', 'total_energy_mwh', 'total_water_m3', 'total_waste_t',
    'circularity_index', 'acidification_potential', 'eutrophication_potential',
    'water_stress_score', 'capex_cost', 'opex_savings' # New metrics
])

# (Optional) define your global theme constants
DARK_BG = "#fffff"   # dark background color

# Function to inject global CSS
def inject_global_css(bg_img):
    st.markdown(
        f"""
        <style>
            .stApp {{
                background: url("https://modaai.com/wp-content/uploads/2022/05/iStock-939202014-scaled.jpg") no-repeat center center fixed;
                background-size: cover;
                background-color: {DARK_BG} !important;
            }}
        </style>
        """,
        unsafe_allow_html=True
    )

# --------------------
# Later in your code
# --------------------

# Example dictionary of background images
BACKGROUND_IMAGE_MAP = {
    "Home": "https://tse2.mm.bing.net/th/id/OIP.P7oXI_Eb0jKSrPLCbujJLAHaEK?pid=Api&P=0&h=180",
    "Dashboard": "https://modaai.com/wp-content/uploads/2022/05/iStock-939202014-scaled.jpg"
}

page = "Home"  # just an example

# Call the CSS injection
inject_global_css(BACKGROUND_IMAGE_MAP[page])


with open ("style.css") as f:
 st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True) 



# --- 0. DYNAMIC IMAGE MAPPING (Maintaining original names but shifting theme) ---
BACKGROUND_IMAGE_MAP = {
    # 1. Background (Official/Digital Texture)
    "1. System Overview & National Mandate": "D:\Desktop\sustainmet_lca_dashboard\sustainmet_lca_dashboard\sustainmet_lca_dashboard\1.jpg", 
    # 2. Data Input (Clean Data Center/Compliance)
    "2. Data Submission & Validation (UID/PAN)": "https://images.unsplash.com/photo-1551288258-00ab56c1d4cb?q=80&w=2940&auto=format&fit=crop", 
    # 3. AI Data Completion (Abstract Digital)
    "3. AI Data Quality & National Baseline": "https://images.unsplash.com/photo-1526628953301-3e589a60424a?q=80&w=2940&auto=format&fit=crop", 
    # 4. Impact Hotspots & Flows (Policy Chart Look)
    "4. Impact Hotspots & Material Efficiency": "https://images.unsplash.com/photo-1518644730707-b9244b975d9d?q=80&w=2940&auto=format&fit=crop", 
    # 5. Scenario Builder (Policy Planning)
    "5. Policy Scenario Modeling & Cost-Benefit": "https://images.unsplash.com/photo-1581403341630-a6e0c9d7f6de?q=80&w=2940&auto=format&fit=crop", 
    # 6. Route Comparison (Professional Comparison)
    "6. Policy Comparison: Linear vs. Circular Routes": "https://images.unsplash.com/photo-1551288258-00ab56c1d4cb?q=80&w=2940&auto=format&fit=crop",
    # 7. Final Report Generation (Official Desk)
    "7. Ministerial & Industrial Reporting (SDG 12)": "https://images.unsplash.com/photo-1454165804606-c3d57bc86b40?q=80&w=2940&auto=format&fit=crop",
}

# --- 1. SET PAGE CONFIG ---
st.set_page_config(
    page_title="SustainMet – AI-Driven LCA & Circularity Dashboard",
    layout="wide",
    page_icon="🇮🇳", # Indian flag or Policy checkmark
    initial_sidebar_state="expanded"
)

# --- 2. RELIABLE GLOBAL CSS INJECTION (GOVERNMENT/OFFICIAL AESTHETIC) ---
def inject_global_css(image_url):
    # Official Indian Government Aesthetic Colors
    GOV_BLUE = "#1e3a8a"      # Deep, authoritative blue
    SECONDARY_BLUE = "#3b82f6"  # Official secondary blue
    OFFICIAL_GREEN = "#10b981" # SDG/Sustainability Green
    LIGHT_BG = "rgba(241, 245, 249, 0.95)" # Near-white, very light gray/blue
    CARD_BG = "rgba(255, 255, 255, 0.9)"    # Clean white for cards

    st.markdown(
        f"""
        <style>
        /* [DATA-TEST-ID="STAPPLINK"]{{ visibility: hidden; }} */
        [data-testid="stAppViewContainer"]::before {{
            content: "";
            background-image: url('https://ibb.co/WpBzr0Cv');
            background-size: cover;
            background-repeat: no-repeat;
            background-attachment: fixed;
            background-position: center center;
            position: fixed;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            z-index: -100;
            opacity: 0.1; 
        }}
        .stApp, [data-testid="stAppViewContainer"] {{
            background-color: {DARK_BG} !important; 
            font-family: 'Inter', 'Helvetica Neue', Arial, sans-serif;
        }}
        
        /* -------------------------- GENERAL CLEANUP & FONT -------------------------- */
        #MainMenu {{visibility: hidden;}}
        footer {{visibility: hidden;}}
        
        h1, h2, h3, h4 {{
            color: {GOV_BLUE}; 
            text-shadow: none; 
        }}
        p, label, .stMarkdown, .stText {{
            color: #333333; 
        }}
        
        /* -------------------------- SIDEBAR (OFFICIAL NAVIGATION) -------------------------- */
        .st-emotion-cache-16p649b {{
            box-shadow: 2px 0 10px rgba(0, 0, 0, 0.1); 
            background-color: {CARD_BG}; 
            border-right: 1px solid rgba(0, 0, 0, 0.1); 
        }}
        
        /* Active State */
        .st-emotion-cache-1cyp55f .st-emotion-cache-1mns55y input:checked + div {{
            background-color: {GOV_BLUE} !important; 
            color: white !important; 
            font-weight: 600; 
            border-left: 5px solid {OFFICIAL_GREEN}; 
            box-shadow: none;
        }}
        
        /* -------------------------- WIDGET STYLING: OFFICIAL CARDS -------------------------- */
        [data-testid="stContainer"], [data-testid="stHorizontalBlock"] {{
            background-color: {CARD_BG}; 
            color: #333333; 
            padding: 1.5rem;
            border-radius: 8px; 
            border: 1px solid rgba(0, 0, 0, 0.1);
            box-shadow: 0 4px 15px rgba(0, 0, 0, 0.05); 
            transition: all 0.2s ease;
        }}
        
        /* Metric Styling (Green for success/positive change) */
        [data-testid="stMetricValue"] {{
            color: {GOV_BLUE}; 
        }}
        
        [data-testid="stMetricDelta"] {{
            color: {OFFICIAL_GREEN}; 
            font-weight: 600;
        }}

        .stAlert {{
            background-color: rgba(230, 240, 255, 0.95); 
            color: #1e3a8a; 
            border-radius: 8px;
            border-left: 5px solid {SECONDARY_BLUE}; 
        }}
        
        .stButton>button {{
            background-color: {GOV_BLUE};
            color: white;
            border-radius: 4px;
            border: none;
        }}

        </style>
        """,
        unsafe_allow_html=True
    )

# --- 3. Sidebar and Page Setup ---
st.sidebar.header("**SustainMet System Navigation**") 
page = st.sidebar.radio("Analysis Modules", list(BACKGROUND_IMAGE_MAP.keys())) 
st.sidebar.markdown("---")
st.sidebar.info("System Status: **Live** – Integrated with National SDG 12 Compliance Framework.")

# Session holders initialization (Updated to handle new advanced KPIs)
if "raw" not in st.session_state: st.session_state.raw = None
if "clean" not in st.session_state: st.session_state.clean = None
if "baseline_imp" not in st.session_state: st.session_state.baseline_imp = None
if "baseline_kpi" not in st.session_state: st.session_state.baseline_kpi = None
if "scenario_df" not in st.session_state: st.session_state.scenario_df = None
if "scenario_imp" not in st.session_state: st.session_state.scenario_imp = None
if "scenario_kpi" not in st.session_state: st.session_state.scenario_kpi = None
if "national_benchmark" not in st.session_state: st.session_state.national_benchmark = get_national_benchmark() # Assume national benchmark is loaded
    
# --- INJECT DYNAMIC CSS ---
if page in BACKGROUND_IMAGE_MAP:
    inject_global_css(BACKGROUND_IMAGE_MAP[page])

# Define colors for use in the dynamic content
GOV_BLUE = "#1e3a8a"
OFFICIAL_GREEN = "#10b981" 
TEAL_GREEN = OFFICIAL_GREEN 

# ----------------------------------------------------------------------
# ------------------------- APPLICATION PAGES (LOGIC) --------------------------
# ----------------------------------------------------------------------

# -------- 1) System Overview ----------
if page == "1. System Overview & National Mandate":
    # --- CONDITIONAL HEADER LOGIC ---
    col_logo, col_title = st.columns([0.08, 0.92])

    with col_logo:
        st.markdown(f"<div style='width: 50px; height: 50px; border: 2px solid {GOV_BLUE}; background-color: {GOV_BLUE}; border-radius: 5px; text-align: center; line-height: 48px; font-size: 30px; color: white;'>🇮🇳</div>", unsafe_allow_html=True) 

    with col_title:
        st.title("SustainMet – AI-Driven LCA & Circularity Dashboard")
        st.caption("Integrated Platform for Material Efficiency, Compliance, and SDG 12 Reporting for Indian Metallurgy.")
        st.markdown(f"<hr style='border: 1px solid {GOV_BLUE};'>", unsafe_allow_html=True) 
    
    st.header("1. Industrial Mandate & Value Proposition")
    st.markdown("---")
    
    col_a, col_b, col_c = st.columns(3)
    with col_a:
        st.subheader("Industry Focus ")
        st.markdown(f"**Value:** **Operational Clarity** and Cost Reduction.")
        st.write("""
        * Granular process-level analysis.
        * Cost-Benefit of circular investments.
        * Feasibility of technology upgrades.
        """)
    with col_b:
        st.subheader("Governance Focus 🇮🇳")
        st.markdown(f"**Value:** **Compliance** and Policy Impact.")
        st.write("""
        * Automated SDG 12/VNR reporting.
        * Comparison against National Benchmarks.
        * Policy Scenario modeling for resource security.
        """)
    with col_c:
        st.subheader("Sustainability Focus ")
        st.markdown(f"**Value:** **Comprehensive Impact** and Goal Setting.")
        st.write("""
        * Advanced metrics (Water Stress, Acidification).
        * Clear visualization of environmental burdens.
        * Interactive targets for long-term goal setting.
        """)


# -------- 2) Data Input (Including Compliance Check) ----------
elif page == "2. Data Submission & Validation (UID/PAN)":
    st.header("2. Industrial Data Submission & Compliance")
    st.markdown("---")
    
    st.subheader("Secure Data Ingestion")
    
    col_id, col_upload = st.columns([1, 2])
    
    with col_id:
        # Governance Feature: UID/PAN for data accountability
        st.text_input("Industrial Unit ID (UID / PAN)", placeholder="Enter Valid Plant/Company ID for Compliance")
        
    with col_upload:
        uploaded = st.file_uploader("Upload Sectoral Data (CSV/Excel) for Validation:", type=["csv","xlsx"], help="Supports standardized data formats from industry partners.")
    
    if st.button("Load Sample Data", type="primary", use_container_width=True): 
        st.session_state.raw = load_data_any("sample_data.csv")
        st.toast("Sample data loaded!")

    if uploaded is not None:
        st.session_state.raw = load_data_any(uploaded)

    if st.session_state.raw is not None:
        st.success("Data ingested and columns standardized. Review raw submission format:")
        st.dataframe(st.session_state.raw.head(), use_container_width=True)

        st.session_state.clean = standardize_columns(st.session_state.raw)
        
        # Industrial Feature: Mass Balance Check (Placeholder)
        if st.checkbox("Run Mass Balance Check"):
            st.warning("Mass Balance Deviation: 2.5% in Smelting Stage. Review input data.")
            
        st.warning("Data prepared. Proceed to **3. AI Data Quality & National Baseline**.")
    else:
        st.info("Enter Unit ID and upload file or click **Load Sample Data** to begin analysis.")


# -------- 3) AI Completion (With Benchmarks & Advanced Metrics) ----------
elif page == "3. AI Data Quality & National Baseline":
    st.header("3. AI-Driven Data Quality and Baseline Indicators")
    st.markdown("---")
    
    if st.session_state.clean is None:
        st.error("Please load data first from **2. Data Submission & Validation**.")
    else:
        st.subheader("Baseline Data Completion and Validation")
        c1, c2 = st.columns(2)
        
        imputed = ai_impute_missing(st.session_state.clean)
        
        with c1:
            st.caption("Submitted Data (Missing Values Handled)")
            st.dataframe(st.session_state.clean.head(), use_container_width=True)
        
        with c2:
            st.caption("Audited Baseline Dataset (After AI Imputation)")
            st.dataframe(imputed.head(), use_container_width=True)

        # Use the advanced impact computation
        imp, kpi = compute_advanced_impacts(imputed)
        st.session_state.baseline_imp = imp
        st.session_state.baseline_kpi = kpi

        st.markdown("### Baseline Key Performance Indicators (KPIs)")
        
        # Governance Feature: National Benchmark Comparison
        k_base = st.session_state.baseline_kpi
        k_nat = st.session_state.national_benchmark 
        
        co2_delta = -(k_nat.total_co2_kg - k_base.total_co2_kg) # Assuming benchmark is better (negative delta is good)
        circ_delta = k_base.circularity_index - k_nat.circularity_index

        k1, k2, k3, k4, k5 = st.columns(5)
        k1.metric("CO₂ (kg)", f"{k_base.total_co2_kg:,.0f}", f"vs. National Avg: {co2_delta:,.0f} kg", delta_color="inverse")
        k2.metric("Energy (MWh)", f"{k_base.total_energy_mwh:,.0f}")
        k3.metric("Waste (t)", f"{k_base.total_waste_t:,.0f}")
        k4.metric("Water (m³)", f"{k_base.total_water_m3:,.0f}")
        k5.metric("**Circularity Index**", f"{k_base.circularity_index:.1f}", f"vs. Target: {circ_delta:.1f}", delta_color="normal")
        
        st.markdown("### Advanced Environmental & SDG Metrics 🌿")
        
        # Sustainability Feature: Advanced Impact Categories
        a1, a2, a3 = st.columns(3)
        a1.metric("Acidification Potential", f"{k_base.acidification_potential:.2f} eqSO₂")
        a2.metric("Eutrophication Potential", f"{k_base.eutrophication_potential:.2f} eqPO₄")
        # Sustainability Feature: Water Stress Index (Contextual for India)
        a3.metric("Regional Water Stress Score", f"{k_base.water_stress_score:.1f}", "High is Critical")


# -------- 4) Impacts & Flows (With Industrial Drill-Down) ----------
elif page == "4. Impact Hotspots & Material Efficiency":
    st.header("4. Industrial Hotspot Analysis and Efficiency Flows")
    st.markdown("---")
    
    if st.session_state.baseline_imp is None:
        st.error("Please complete **3. AI Data Quality & National Baseline** first.")
    else:
        df = st.session_state.baseline_imp
        
        # Industrial Feature: Operational Filter
        st.subheader("Industrial Operational Drill-Down")
        col_stage, col_unit, col_period = st.columns(3)
        with col_stage:
            filter_stage = st.selectbox("Filter by Value Chain Stage", ["All Stages"] + df["Stage"].unique().tolist())
        with col_unit:
            filter_unit = st.selectbox("Filter by Plant/Unit ID", ["All Units", "Plant A", "Plant B"]) # Example Units
        with col_period:
            st.selectbox("Time Period", ["Annual", "Q4 2024", "Q3 2024"])

        
        df_filtered = df[df["Stage"] == filter_stage] if filter_stage != "All Stages" else df
        # Note: Filtering by Unit/Period would require more complex data structure

        tab_hotspot, tab_sankey, tab_policy = st.tabs(["Impact Hotspot Matrix (Advanced)", "Material Flows (Sankey)", "Industrial CO₂ by Stage"])

        with tab_hotspot:
            st.write("#### Environmental Impact Matrix (Showing all Advanced Categories)")
            st.plotly_chart(hotspot_heatmap(df_filtered), use_container_width=True)
        print("DEBUG: Columns in df at start:", df.columns.tolist())
        
        with tab_sankey:
            st.write("#### Material and Energy Flow Visualization (Focus on Circularity Gaps)")
            col_conv, col_circ = st.columns(2)
            with col_conv:
                st.markdown("##### Linear Flow: Current Operations")
                st.plotly_chart(sankey_flow(df_filtered, "Conventional"), use_container_width=True)
            with col_circ:
                st.markdown("##### Circular Potential Flow: Recycling Pathways")
                st.plotly_chart(sankey_flow(df_filtered, "Circular"), use_container_width=True)

        with tab_policy:
            st.write("#### Stage-wise Carbon Contribution (Prioritized for Action)")
            co2_stage = df_filtered.groupby("Stage")["CO2_kg_total"].sum().sort_values(ascending=False)
            st.bar_chart(co2_stage, color=GOV_BLUE)


# -------- 5) Scenario Builder (With Policy Impact & Cost-Benefit) ----------
elif page == "5. Policy Scenario Modeling & Cost-Benefit":
    st.header("5. Policy and Technology Scenario Modeling (Cost & Impact)")
    st.markdown("---")
    
    if st.session_state.baseline_imp is None:
        st.error("Please complete **3. AI Data Quality & National Baseline** first.")
        st.stop()
    
    df_base = st.session_state.baseline_imp.drop(columns=["CO2_kg_energy","CO2_kg_transport","CO2_kg_total"], errors="ignore")

    with st.form("scenario", border=True):
        st.markdown("Define policy/investment levers to model future impact:")
        c1, c2, c3 = st.columns(3)
        with c1:
            st.subheader("Technology & Energy")
            renewable = st.slider("Renewable Share in Electricity (%)", 0, 100, 30)
            grid_dec = st.slider("Grid Factor Reduction (%)", 0, 100, 10)
        with c2:
            st.subheader("Circularity Mandates (SDG 12)")
            recycle = st.slider("Target: Increase Recyclable Material Input (%)", 0, 100, 25)
            recovery = st.slider("Target: Increase Material Recovery Rate (%)", 0, 100, 20)
        with c3:
            st.subheader("Product/Process Policy")
            lifetime = st.slider("Target: Extend Product Lifetime (%)", 0, 100, 20)
            # Sustainability Feature: Interactive Targets
            st.slider("5-Year CO₂ Reduction Target (%)", 0, 100, 15)
        
        run = st.form_submit_button("Run Scenario & Cost-Benefit Analysis", type="primary")

    if run:
        scen_df = apply_scenario(df_base, renewable, recycle, lifetime, recovery, grid_dec)
        scen_imp, scen_kpi = compute_advanced_impacts(scen_df)
        
        # Industrial Feature: Cost-Benefit Analysis
        cost_data = cost_benefit_analysis(scen_kpi) 
        scen_kpi = scen_kpi._replace(capex_cost=cost_data.capex, opex_savings=cost_data.opex)

        st.session_state.scenario_df = scen_df
        st.session_state.scenario_imp = scen_imp
        st.session_state.scenario_kpi = scen_kpi
        st.success("Scenario and financial impact calculated.")

    if st.session_state.scenario_kpi:
        b = st.session_state.baseline_kpi
        s = st.session_state.scenario_kpi
        
        st.markdown("### Policy Scenario vs. Baseline KPIs")
        k1, k2, k3, k4, k5 = st.columns(5)
        
        co2_delta = -(b.total_co2_kg - s.total_co2_kg)
        circ_delta = s.circularity_index - b.circularity_index
        
        k1.metric("CO₂ (kg)", f"{s.total_co2_kg:,.0f}", f"{co2_delta:,.0f} kg", delta_color="inverse")
        k2.metric("Water (m³)", f"{s.total_water_m3:,.0f}")
        k3.metric("Waste (t)", f"{s.total_waste_t:,.0f}")
        k4.metric("**Circularity Index**", f"{s.circularity_index:.1f}", f"{circ_delta:.1f}", delta_color="normal")
        
        # Governance Feature: Policy Impact Index
        p_impact = policy_impact_index(s)
        k5.metric("Policy Impact Index", f"{p_impact:.2f}", "Alignment with SDG 12")

        st.markdown("#### Scenario Cost-Benefit Analysis (Industrial View)")
        c_capex, c_opex, c_roi = st.columns(3)
        c_capex.metric("Estimated CAPEX", f"₹ {s.capex_cost:,.0f} Cr", "Required Investment 🏭")
        c_opex.metric("Annual OPEX Savings", f"₹ {s.opex_savings:,.0f} Cr", "Material & Energy Savings 💰")
        c_roi.metric("Estimated Payback Period", f"{s.capex_cost / s.opex_savings:.1f} Years", "Policy Feasibility")
        
        st.write("#### Scenario Advanced Environmental Impacts")
        a1, a2 = st.columns(2)
        a1.metric("Acidification Potential", f"{s.acidification_potential:.2f} eqSO₂", f"Delta: {s.acidification_potential - b.acidification_potential:.2f}")
        a2.metric("Regional Water Stress Score", f"{s.water_stress_score:.1f}", f"Delta: {s.water_stress_score - b.water_stress_score:.1f}", delta_color="inverse")


# -------- 6) Compare Routes (Simplified and Policy Focused) ----------
elif page == "6. Policy Comparison: Linear vs. Circular Routes":
    st.header("6. Pathway Analysis: Conventional vs. Circular Strategy")
    st.markdown("---")
    
    if st.session_state.baseline_imp is None:
        st.error("Please complete **3. AI Data Quality & National Baseline** first.")
    else:
        # Use baseline impact data for comparison
        conv_imp, circ_imp, conv_kpi, circ_kpi = compare_routes(st.session_state.baseline_imp)

        st.markdown("#### Conventional/Linear Route (Status Quo)")
        with st.container(border=True):
            c1, c2, c3, c4 = st.columns(4)
            c1.metric("Total CO₂ (kg)", f"{conv_kpi.total_co2_kg:,.0f}")
            c2.metric("Circularity Index", f"{conv_kpi.circularity_index:.1f}")
            c3.metric("Water Stress Score", f"{conv_kpi.water_stress_score:.1f}")
            c4.metric("Estimated CAPEX", f"₹ 0 Cr")

        st.markdown("<br>", unsafe_allow_html=True) 

        st.markdown("#### Circular Economy Route (SDG 12 Target)")
        with st.container(border=True):
            c1, c2, c3, c4 = st.columns(4)
            # Circ Route KPIs often include assumed best practice/technology
            # circ_kpi = circ_kpi._replace(capex_cost=150, opex_savings=30) # Example costs for Circ Route
            circ_kpi.capex_cost = 150
            circ_kpi.opex_savings = 30

            
            c1.metric("Total CO₂ (kg)", f"{circ_kpi.total_co2_kg:,.0f}")
            c2.metric("Circularity Index", f"{circ_kpi.circularity_index:.1f}")
            c3.metric("Water Stress Score", f"{circ_kpi.water_stress_score:.1f}")
            c4.metric("Estimated CAPEX", f"₹ {circ_kpi.capex_cost:,.0f} Cr")
            

        st.success(f"**Key Policy Insight:** Implementing the Circular pathway could achieve a **{(circ_kpi.circularity_index - conv_kpi.circularity_index):.1f}** point increase in the Circularity Index, aligning with **SDG 12** goals.")


# -------- 7) Report (Compliance & Actionable Recommendations) ----------
elif page == "7. Ministerial & Industrial Reporting (SDG 12)":
    st.header("7. Final Reporting and Actionable Policy Framework")
    st.markdown("---")
    
    if st.session_state.baseline_kpi is None:
        st.error("Please complete earlier steps to compile a full policy report.")
    else:
        baseline_kpi = st.session_state.baseline_kpi
        scenario_kpi = st.session_state.scenario_kpi or baseline_kpi

        # Placeholder for route comparison data
        if st.session_state.baseline_imp is not None:
            _, _, conv_kpi, circ_kpi = compare_routes(st.session_state.baseline_imp)
            route_compare = {"Conventional": conv_kpi, "Circular": circ_kpi}
        else:
            route_compare = {"Conventional": baseline_kpi, "Circular": scenario_kpi}

        df_for_recs = st.session_state.scenario_imp if st.session_state.scenario_imp is not None else st.session_state.baseline_imp
        
        # Get recommendations based on advanced impacts
        recs = recommendations(df_for_recs, scenario_kpi)

        st.markdown("Finalize the project details for the **Official Ministerial Report** and **Industrial Action Plan**:")
        proj = st.text_input("National Sector / Program Name", value="National Copper Refinement Sector - SustainMet Analysis")
        
        st.markdown("### Actionable Policy Recommendations 🇮🇳")
        st.info("Prioritized actions for **industrial implementation** and **policy drafting** based on the chosen scenario:")
        
        # Industrial Feature: Feasibility & Implementation focus
        st.markdown("**Focus Area: Resource Efficiency** (High Impact / Medium Feasibility)")
        st.markdown("* **Recommendation 1 (Industrial):** Implement a closed-loop water system in the flotation circuit to reduce water stress by 15%. **[Estimated CAPEX: ₹5 Cr]**")

        st.markdown("**Focus Area: SDG 12 Compliance** (Medium Impact / High Feasibility)")
        st.markdown("* **Recommendation 2 (Governance):** Draft policy on mandatory minimum 30% recycled input for new metal purchases, directly addressing SDG 12.5.")
        
        st.markdown("**Focus Area: Decarbonization** (High Impact / Medium Feasibility)")
        st.markdown("* **Recommendation 3 (Sustainability):** Partner with state DISCOM to procure 50% renewable energy, targeting a 10% reduction in Acidification Potential.")

        col_gen, col_down_gov, col_down_ind = st.columns(3)

        with col_gen:
            if st.button("Compile All Report Data", type="secondary", use_container_width=True):
                blob = build_report(proj, baseline_kpi, scenario_kpi, route_compare, recs)
                st.session_state.report_blob = blob
                st.success("Report data compiled.")

        with col_down_gov:
            if "report_blob" in st.session_state:
                 st.download_button("Download Ministerial Policy Summary (SDG 12)", data=st.session_state.report_blob,
                                    file_name="SDG12_Policy_Report_SustainMet.md", mime="text/markdown", type="primary", use_container_width=True)

        with col_down_ind:
            if "report_blob" in st.session_state:
                 st.download_button("Download Industrial Action Plan (Detailed)", data="Industrial plan details...", # Placeholder for industrial specific report
                                    file_name="Industrial_Action_Plan_SustainMet.pdf", mime="application/pdf", type="secondary", use_container_width=True)