import io
import json
from dataclasses import dataclass
from typing import Dict, Tuple, List

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import OneHotEncoder

import plotly.graph_objects as go
import plotly.express as px


# ============ Constants & Factors ============
DEFAULT_TRANSPORT_FACTORS = {
    "Diesel": 0.12,   # kg CO2 per ton-km (truck, rough)
    "Grid": 0.06,     # placeholder for grid-powered rail
    "Coal": 0.14,     # coal-supported trucking (rough proxy)
    "EV": 0.02,       # EV truck powered by cleaner grid
    "NA": 0.0
}

# Weighted Circularity Index components (sum to 1.0)
CIRCULARITY_WEIGHTS = {
    "recycled_content": 0.35,
    "recyclable_fraction": 0.30,
    "recovery_rate": 0.20,
    "lifetime_extension": 0.15
}

@dataclass
class KPI:
    total_co2_kg: float
    total_energy_mwh: float
    total_water_m3: float
    total_waste_t: float
    circularity_index: float
    water_stress_score: float


# ============ Data Loading / Cleaning ============
def load_data_any(file_or_path) -> pd.DataFrame:
    """Load CSV or Excel to DataFrame."""
    if hasattr(file_or_path, "name"):
        name = file_or_path.name.lower()
        if name.endswith(".csv"):
            return pd.read_csv(file_or_path)
        elif name.endswith((".xls", ".xlsx")):
            return pd.read_excel(file_or_path)
        else:
            raise ValueError("Please upload .csv or .xlsx")
    else:
        if str(file_or_path).lower().endswith(".csv"):
            return pd.read_csv(file_or_path)
        return pd.read_excel(file_or_path)


def standardize_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Basic cleaning: strip, unify types, fill missing knowns."""
    df = df.copy()
    df.columns = [c.strip() for c in df.columns]
    # Ensure expected columns exist (create if missing)
    expected = [
        "Process","Stage","Route","Energy_MWh","Electricity_Grid_CO2_kg_per_MWh","Water_m3",
        "CO2_kg_direct","Waste_tons","Recyclable_tons","Transport_km","Transport_Mode",
        "Recycled_Content_%","Product_Lifetime_yrs","Recovery_Rate_%", "Material_Input_t"
    ]
    for col in expected:
        if col not in df.columns:
            df[col] = np.nan
    return df[expected]


# ============ AI Imputation (estimate missing numbers) ============
def ai_impute_missing(df: pd.DataFrame) -> pd.DataFrame:
    """
    Simple ML imputation:
    - Encodes categorical: Process, Stage, Route, Transport_Mode
    - Predicts missing numeric columns from present ones via RandomForest
    """
    df = df.copy()
    num_cols = [
        "Energy_MWh","Electricity_Grid_CO2_kg_per_MWh","Water_m3","CO2_kg_direct",
        "Waste_tons","Recyclable_tons","Transport_km",
        "Recycled_Content_%","Product_Lifetime_yrs","Recovery_Rate_%"
    ]
    cat_cols = ["Process","Stage","Route","Transport_Mode"]

    # Preprocess
    ct = ColumnTransformer(
        transformers=[
            ("num", SimpleImputer(strategy="median"), num_cols),
            ("cat", OneHotEncoder(handle_unknown="ignore"), cat_cols),
        ],
        remainder="drop",
    )

    X = df[cat_cols + num_cols]
    X_enc = ct.fit_transform(X)

    # For each numeric col with missing, train a quick RF on the others
    for target in num_cols:
        mask_missing = df[target].isna()
        if not mask_missing.any():
            continue

        # Build features/labels for rows where target present
        present = ~mask_missing
        if present.sum() < 3:
            # not enough to train, just impute median
            df.loc[mask_missing, target] = df[target].median(skipna=True)
            continue

        # Model uses all encoded features except the target's column in the numeric block.
        # Simpler approach: re-transform with imputed numeric block (median) so target leakage is minimal.
        pipe = Pipeline([
            ("ct", ct),
            ("rf", RandomForestRegressor(n_estimators=120, random_state=42))
        ])

        pipe.fit(X.loc[present], df.loc[present, target])
        df.loc[mask_missing, target] = pipe.predict(X.loc[mask_missing])

    # Fill any remaining with sensible defaults
    df[num_cols] = df[num_cols].fillna(df[num_cols].median(numeric_only=True))
    df[cat_cols] = df[cat_cols].fillna("NA")

    return df


# ============ Impact Calculations ============
def calc_transport_co2(df: pd.DataFrame) -> pd.Series:
    """kg CO2 = transport factor (kgCO2/ton-km) * tonnage_moved * km.
       Approximate tonnage moved with Waste_tons + Recyclable_tons as a proxy for flows."""
    ton_km = (df["Waste_tons"].fillna(0) + df["Recyclable_tons"].fillna(0)) * df["Transport_km"].fillna(0)
    factors = df["Transport_Mode"].map(DEFAULT_TRANSPORT_FACTORS).fillna(0.08)
    return ton_km * factors


def calc_energy_co2(df: pd.DataFrame) -> pd.Series:
    """kg CO2 from electricity use."""
    return df["Energy_MWh"].fillna(0) * df["Electricity_Grid_CO2_kg_per_MWh"].fillna(0)


def compute_impacts(df: pd.DataFrame) -> Tuple[pd.DataFrame, KPI]:
    """Return per-row impacts + portfolio KPI."""
    df = df.copy()
    df["CO2_kg_energy"] = calc_energy_co2(df)
    df["CO2_kg_transport"] = calc_transport_co2(df)
    df["CO2_kg_total"] = df["CO2_kg_direct"].fillna(0) + df["CO2_kg_energy"] + df["CO2_kg_transport"]

    # Totals
    kpi = KPI(
        total_co2_kg=float(df["CO2_kg_total"].sum()),
        total_energy_mwh=float(df["Energy_MWh"].sum()),
        total_water_m3=float(df["Water_m3"].sum()),
        total_waste_t=float(df["Waste_tons"].sum()),
        circularity_index=float(circularity_index(df)),
        water_stress_score = water_stress_index(df)
    )
    return df, kpi


# ============ Circularity Index ============
def circularity_index(df: pd.DataFrame) -> float:
    """0–100 weighted index across recycled content, recyclable fraction, recovery rate, and lifetime."""
    recycled_content = np.nanmean(df["Recycled_Content_%"]) / 100.0
    recyclable_fraction = (df["Recyclable_tons"].sum() / max(df["Waste_tons"].sum(), 1e-6)) if df["Waste_tons"].sum() > 0 else 0.0
    recovery_rate = np.nanmean(df["Recovery_Rate_%"]) / 100.0
    # Lifetime extension measured vs a nominal baseline 10 yrs
    baseline = 10.0
    lifetime_extension = np.clip(np.nanmean(df["Product_Lifetime_yrs"]) / baseline, 0, 2) / 2.0  # normalize 0–1

    score = (
        CIRCULARITY_WEIGHTS["recycled_content"] * recycled_content +
        CIRCULARITY_WEIGHTS["recyclable_fraction"] * recyclable_fraction +
        CIRCULARITY_WEIGHTS["recovery_rate"] * recovery_rate +
        CIRCULARITY_WEIGHTS["lifetime_extension"] * lifetime_extension
    ) * 100.0
    return round(float(score), 2)


# ============ Scenario Builder & Comparison ============
def apply_scenario(df: pd.DataFrame,
                   renewable_share_pct: float = 0,
                   recycle_uplift_pct: float = 0,
                   lifetime_uplift_pct: float = 0,
                   recovery_uplift_pct: float = 0,
                   grid_factor_reduction_pct: float = 0) -> pd.DataFrame:
    """
    Apply what-if changes to a copy of df.
    renewable_share_pct: portion of energy assumed from zero-carbon source → reduces grid factor.
    grid_factor_reduction_pct: additional % reduction in grid CO2 factor (e.g., greener grid).
    recycle_uplift_pct: increase in recyclable tons.
    lifetime_uplift_pct: increase in product lifetime years.
    recovery_uplift_pct: increase in end-of-life recovery rate.
    """
    out = df.copy()

    # Reduce effective grid factor by renewable share + explicit grid decarbonization
    effective_factor = out["Electricity_Grid_CO2_kg_per_MWh"] * (1 - renewable_share_pct/100.0) * (1 - grid_factor_reduction_pct/100.0)
    out["Electricity_Grid_CO2_kg_per_MWh"] = np.clip(effective_factor, 0, None)

    # Increase recyclable flows
    out["Recyclable_tons"] = out["Recyclable_tons"] * (1 + recycle_uplift_pct/100.0)

    # Improve lifetime and recovery
    out["Product_Lifetime_yrs"] = out["Product_Lifetime_yrs"] * (1 + lifetime_uplift_pct/100.0)
    out["Recovery_Rate_%"] = np.clip(out["Recovery_Rate_%"] * (1 + recovery_uplift_pct/100.0), 0, 100)

    return out


def compare_routes(df: pd.DataFrame) -> Tuple[pd.DataFrame, pd.DataFrame, KPI, KPI]:
    """Split by Route (Conventional vs Circular) and compute KPIs."""
    conv = df[df["Route"].str.lower() == "conventional"].copy()
    circ = df[df["Route"].str.lower() == "circular"].copy()

    conv_imp, conv_kpi = compute_impacts(conv)
    circ_imp, circ_kpi = compute_impacts(circ)

    return conv_imp, circ_imp, conv_kpi, circ_kpi


# ============ Visuals ============
def sankey_flow(df: pd.DataFrame, route: str) -> go.Figure:
    """Simple Sankey: Energy/Materials → Stages → Waste/Recycle."""

    sub = df[df["Route"].str.lower() == route.lower()]
    if sub.empty:
        return go.Figure()

    stages = sub["Stage"].unique().tolist()
    sources = ["Energy Input", "Material Input"]
    sinks = ["Recycled Output", "Waste Output"]

    nodes = sources + stages + sinks
    node_index = {n: i for i, n in enumerate(nodes)}

    # Links
    links = []
    # Energy → Stage
    for _, r in sub.iterrows():
        links.append(dict(
            source=node_index["Energy Input"],
            target=node_index[r["Stage"]],
            value=max(float(r["Energy_MWh"]), 0.01)
        ))
    # Material → Stage (approximate with recyclable + waste as proxy of mass throughput)
    for _, r in sub.iterrows():
        links.append(dict(
            source=node_index["Material Input"],
            target=node_index[r["Stage"]],
            value=max(float(r["Recyclable_tons"] + r["Waste_tons"]), 0.01)
        ))
    # Stage → Recycled / Waste
    for _, r in sub.iterrows():
        links.append(dict(
            source=node_index[r["Stage"]],
            target=node_index["Recycled Output"],
            value=max(float(r["Recyclable_tons"]), 0.01)
        ))
        links.append(dict(
            source=node_index[r["Stage"]],
            target=node_index["Waste Output"],
            value=max(float(r["Waste_tons"]), 0.01)
        ))

    fig = go.Figure(data=[go.Sankey(
        node=dict(label=nodes, pad=15, thickness=18),
        link=dict(
            source=[l["source"] for l in links],
            target=[l["target"] for l in links],
            value=[l["value"] for l in links],
        )
    )])
    fig.update_layout(title=f"Value-Chain Flow – {route} Route")
    return fig


def hotspot_heatmap(df: pd.DataFrame) -> go.Figure:
    """Heatmap by Stage for CO2, Energy, Water."""
    by_stage = df.groupby("Stage").agg({
        "CO2_kg_total":"sum",
        "Energy_MWh":"sum",
        "Water_m3":"sum"
    }).reset_index()
    long = by_stage.melt(id_vars="Stage", var_name="Metric", value_name="Value")
    fig = px.density_heatmap(long, x="Metric", y="Stage", z="Value",
                             histfunc="avg", nbinsx=3, nbinsy=len(by_stage))
    fig.update_layout(title="Process Hotspots (higher = worse)")
    return fig


# ============ Recommendations ============
def recommendations(df: pd.DataFrame, kpi: KPI) -> List[str]:
    recs = []
    by_stage = df.groupby("Stage")["CO2_kg_total"].sum().sort_values(ascending=False)
    top_stage = by_stage.index[0] if not by_stage.empty else "Processing"

    if kpi.total_co2_kg > 0:
        recs.append(f"Decarbonize electricity mix at '{top_stage}' (PPA/RECs, on-site solar).")
    if (df["Recyclable_tons"].sum() / max(df["Waste_tons"].sum(), 1e-6)) < 0.5:
        recs.append("Increase slag/scrap segregation and secondary recovery to raise recyclable fraction.")
    if np.nanmean(df["Recovery_Rate_%"]) < 60:
        recs.append("Improve EoL collection logistics and refundable deposits to lift recovery rate.")
    if np.nanmean(df["Product_Lifetime_yrs"]) < 12:
        recs.append("Design for durability & repairability to extend product lifetime.")
    if kpi.total_water_m3 > 0:
        recs.append("Add closed-loop water circuits and condensate recovery at wet stages.")

    return recs


# ============ Export Report ============
def build_report(project_name: str,
                 baseline_kpi: KPI, scenario_kpi: KPI,
                 route_compare: Dict[str, KPI],
                 notes: List[str]) -> bytes:
    """Return a Markdown report as bytes (downloadable)."""
    def k(kpi: KPI):
        return (
            f"- CO₂: {baseline_kpi.total_co2_kg:,.0f} → {scenario_kpi.total_co2_kg:,.0f} kg\n"
            f"- Energy: {baseline_kpi.total_energy_mwh:,.0f} → {scenario_kpi.total_energy_mwh:,.0f} MWh\n"
            f"- Water: {baseline_kpi.total_water_m3:,.0f} → {scenario_kpi.total_water_m3:,.0f} m³\n"
            f"- Waste: {baseline_kpi.total_waste_t:,.0f} → {scenario_kpi.total_waste_t:,.0f} tons\n"
            f"- Circularity Index: {baseline_kpi.circularity_index:.1f} → {scenario_kpi.circularity_index:.1f}\n"
        )

    rc = (
        f"- Conventional CI: {route_compare['Conventional'].circularity_index:.1f}\n"
        f"- Circular CI: {route_compare['Circular'].circularity_index:.1f}\n"
    )
    md = f"""# SustainMet Report – {project_name}

## Summary
This report compares baseline vs. improved scenario and conventional vs. circular routes.

## Baseline → Scenario KPIs
{k(baseline_kpi)}

## Route Comparison
{rc}

## Recommendations
""" + "\n".join([f"- {n}" for n in notes]) + "\n"

    return md.encode("utf-8")


import pandas as pd
import numpy as np
from collections import namedtuple

# Define the Advanced KPI structure (Must match the one in app.py)
AdvancedKPI = namedtuple('AdvancedKPI', [
    'total_co2_kg', 'total_energy_mwh', 'total_water_m3', 'total_waste_t',
    'circularity_index', 'acidification_potential', 'eutrophication_potential',
    'water_stress_score', 'capex_cost', 'opex_savings'
])

# --- Placeholder Functions for Existing Imports (if they are missing or simplified) ---

def circularity_index(df):
    """Calculates a Circularity Index based on recycled input and waste streams."""
    if df.empty:
        return 0.0
    # Placeholder logic: (Recycled Input / Total Input) * (1 - Waste / Total Output)
    total_input = df['Material_Input_t'].sum()
    recycled_input = df.loc[df['Stage'] == 'Recycling', 'Material_Input_t'].sum()
    total_waste = df['Waste_tons'].sum()
    
    if total_input == 0:
        return 0.0
    
    recycling_ratio = recycled_input / total_input
    waste_efficiency = 1.0 - (total_waste / (total_input + recycled_input)) # Simple approximation
    
    return round(5 * recycling_ratio + 5 * waste_efficiency, 1) # Weighted score out of 10.0


# --- NEW FUNCTIONS TO RESOLVE IMPORT ERRORS AND SUPPORT FEATURES ---

def compute_advanced_impacts(df: pd.DataFrame):

    """
    Computes all standard and advanced environmental impacts and KPIs.
    Replaces the simplified 'compute_impacts' function.
    """
    if df.empty:
        # Return empty DataFrame and zeroed KPI namedtuple on error
        empty_impact = pd.DataFrame(columns=['Stage', 'CO2_kg_total', 'Water_m3', 'Waste_tons'])
        zero_kpi = AdvancedKPI(0, 0, 0, 0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0)
        return empty_impact, zero_kpi

    # --- 1. CORE LCA CALCULATIONS (Simplified Placeholders) ---
    # CO2: Assume CO2 is calculated based on Energy (MWh) and Transport (t-km) factors.
    df['CO2_kg_energy'] = df['Energy_MWh'] * 550 # e.g., 550 kg CO2/MWh grid factor
    df['CO2_kg_transport'] = df['Transport_km'] * 0.1 # e.g., 0.1 kg CO2/tkm factor
    df['CO2_kg_total'] = df['CO2_kg_energy'] + df['CO2_kg_transport'] + df['CO2_kg_direct']

    # --- 2. AGGREGATE KPIs ---
    total_co2_kg = df['CO2_kg_total'].sum()
    total_energy_mwh = df['Energy_MWh'].sum()
    total_water_m3 = df['Water_m3'].sum()
    total_waste_t = df['Waste_tons'].sum()
    
    circ_index = circularity_index(df)

    # --- 3. ADVANCED/SDG 12 METRICS (Placeholders) ---
    # Sustainability Feature: Acidification Potential (AP) & Eutrophication Potential (EP)
    # Placeholder: AP/EP are correlated with CO2, Water, and Waste.
    acidification_potential = total_co2_kg * 0.0005 + total_waste_t * 0.1
    eutrophication_potential = total_water_m3 * 0.002
    
    # Sustainability/Governance Feature: Water Stress Index
    water_stress_score = water_stress_index(df)
    
    # --- 4. FINANCIAL PLACEHOLDERS (Used in Scenario Builder) ---
    capex_cost = 0.0
    opex_savings = 0.0
    
    # --- 5. IMPACT DF (For Hotspots) ---
    impact_df = df[['Stage', 'CO2_kg_total', 'Water_m3', 'Waste_tons', 'Energy_MWh', 'Route', 'Recyclable_tons', 'Electricity_Grid_CO2_kg_per_MWh', 'Product_Lifetime_yrs', 'Recovery_Rate_%', 'Transport_km', 'CO2_kg_direct', 'Material_Input_t', 'Transport_Mode']].copy()
    
    # Create the namedtuple instance
    kpi = AdvancedKPI(
        total_co2_kg=total_co2_kg,
        total_energy_mwh=total_energy_mwh,
        total_water_m3=total_water_m3,
        total_waste_t=total_waste_t,
        circularity_index=circ_index,
        acidification_potential=acidification_potential,
        eutrophication_potential=eutrophication_potential,
        water_stress_score=water_stress_score,
        capex_cost=capex_cost,
        opex_savings=opex_savings
    )
    
    return impact_df, kpi


def cost_benefit_analysis(kpi: AdvancedKPI):
    """
    Industrial Feature: Calculates placeholder CAPEX and OPEX based on KPIs.
    In a real app, this would use investment models and regional costs.
    """
    # Placeholder Logic: Costs are proportional to the desired circularity/emission reduction
    # Example: Higher initial investment (CAPEX) is needed to achieve high circularity
    capex_cr = kpi.circularity_index * 15 + kpi.total_co2_kg / 1000000 # Higher circ index means higher CAPEX
    
    # Example: OPEX savings come from reduced energy and waste
    opex_cr = kpi.total_energy_mwh * 0.005 + kpi.total_waste_t * 0.01 
    
    # Namedtuple for easy return
    CostData = namedtuple('CostData', ['capex', 'opex'])
    return CostData(capex=capex_cr, opex=opex_cr)


def policy_impact_index(kpi: AdvancedKPI):
    """
    Governance Feature: Calculates a weighted index for policy alignment with SDG 12.
    """
    # Placeholder Logic: Weighted score (out of 10) based on key SDG 12 indicators
    # Weight: Circularity (50%), CO2 Reduction (30%), Water Stress (20%)
    
    # Normalize inputs (assuming baseline/max values)
    normalized_circ = min(kpi.circularity_index / 8.0, 1.0) 
    normalized_co2 = min((1000000 - kpi.total_co2_kg) / 1000000, 1.0) # Assumes max CO2 is 1M kg
    normalized_water = 1.0 - min(kpi.water_stress_score / 5.0, 1.0) # Lower score is better
    
    policy_score = (normalized_circ * 5) + (normalized_co2 * 3) + (normalized_water * 2)
    return round(policy_score, 2)


def get_national_benchmark():
    """
    Governance Feature: Provides a placeholder for national average KPI values.
    """
    # Example National Averages for a typical sector (simulated)
    return AdvancedKPI(
        total_co2_kg=750000, 
        total_energy_mwh=15000, 
        total_water_m3=30000, 
        total_waste_t=1200,
        circularity_index=4.5,
        acidification_potential=400,
        eutrophication_potential=50,
        water_stress_score=3.5,
        capex_cost=0.0,
        opex_savings=0.0
    )

def water_stress_index(df: pd.DataFrame):
    """
    Sustainability Feature: Placeholder to calculate Water Stress Index (out of 5.0).
    In reality, this would use GIS data and regional water withdrawal rates.
    """
    # Placeholder: Stress is proportional to water usage, with an environmental penalty
    base_stress = df['Water_m3'].sum() / 15000.0 # Normalize against a max
    return round(min(base_stress + 2.0, 5.0), 1) # Cap at 5.0

# You may also need to ensure the existing 'compute_impacts' logic from your old utils.py 
# is merged into the new 'compute_advanced_impacts' function, or you can rename 
# 'compute_advanced_impacts' to 'compute_impacts' in app.py if you want to use it everywhere.