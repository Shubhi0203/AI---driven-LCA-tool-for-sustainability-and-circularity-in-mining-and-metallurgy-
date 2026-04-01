======================================
 SustainMet – AI-Driven LCA Dashboard
 Quickstart Guide
======================================

🔧 Requirements:
- Python 3.8 or later
- pip (Python package installer)
- Recommended: Git + Virtual Environment

📦 Step 1: Setup
1. Clone or download this repository.
2. Open a terminal (PowerShell on Windows, Terminal on Mac/Linux).
3. Navigate to the project folder:
   cd sustainmet_lca_dashboard

📂 Step 2: Install Dependencies
1. (Optional) Create a virtual environment:
   python -m venv .venv
   .venv\Scripts\activate   (Windows)
   source .venv/bin/activate (Mac/Linux)

2. Install required libraries:
   pip install -r requirements.txt

▶️ Step 3: Run the App
1. Start the Streamlit server:
   streamlit run app.py

2. Open your browser at:
   http://localhost:8501

📊 Step 4: Demo
1. Upload the provided sample dataset:
   sample_data.csv

2. Explore:
   - Current KPIs (CO₂, Energy, Water, Waste, Circularity Index)
   - Scenario Simulation (renewable energy & recycling sliders)
   - Before/After comparison

✅ You now have a running prototype of the SustainMet LCA Dashboard!

--------------------------------------
Hackathon Tip: For the demo, prepare a
short script:
1. Upload dataset
2. Show KPIs
3. Run a "What if?" simulation
4. Show improved circularity score
--------------------------------------
