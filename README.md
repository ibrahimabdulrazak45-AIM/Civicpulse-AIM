# CivicPulse-AIM — Aravali Estates Service Analytics

An interactive service analytics and complaint-tracking dashboard built for **Aravali Estates** (`November 2025 – October 2026`), analyzing citizen service requests across zones, categories, and daily volume trends.

## Live Dashboard
- **Streamlit App:** [Open Aravali Estates Dashboard](https://civicpulse-aim-jau9kkshzsgjv5yoz63gwc.streamlit.app/)

## Key Features
- **Executive KPIs:** Tracks total complaints, open/in-progress tickets, closed/resolved tickets, and active zones covered.
- **Interactive Filtering:** Filter records dynamically by complaint category (`COMP_TYPE`) and geographic zone (`ZONE`).
- **Zone & Category Rankings:** Ranks zones and service categories by complaint volume to highlight high-demand areas.
- **Daily Trend Analysis:** Visualizes daily registration volume (`REG_DT`) over time to spot spikes and seasonal patterns.

## Run Locally
```bash
cd aravali_estates
pip install -r requirements.txt
streamlit run app.py
```

## Project Documentation
- [Project Brief](docs/project_brief.pdf)
- [Technical Documentation](docs/technical_documentation.pdf)
- [Assignment Guidelines](docs/assignment_guidelines.pdf)

