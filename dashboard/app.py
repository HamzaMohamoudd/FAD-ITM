import streamlit as st
import pandas as pd
from kafka import KafkaConsumer
import json
import time

# ... (Kafka consumer setup remains the same) ...

st.set_page_config(layout="wide", page_title="FAD-ITM Command Center")

def main():
    st.title("FAD-ITM: Command Center")
    
    # ... (Initialize session state and metrics as before) ...
    
    # --- Interactive Drill-Down ---
    # Display the main table of alerts
    st.header("Alerts Feed")
    df = pd.DataFrame(st.session_state.alerts)
    st.dataframe(df, use_container_width=True)

    # Allow user to select an alert to inspect
    if not df.empty:
        selected_index = st.selectbox('Select an alert index to investigate:', df.index)
        if selected_index is not None:
            selected_alert = st.session_state.full_alerts[selected_index] # Assumes full alert is stored
            
            st.header(f"Investigation for Alert {selected_index}")
            col1, col2 = st.columns(2)
            
            with col1:
                st.subheader("📝 Alert Details")
                st.info(f"**Reason:** {selected_alert['reason']}")
                st.warning(f"**Explanation:** {selected_alert.get('explanation', 'N/A')}")
                st.metric("Risk Score", f"{selected_alert['risk_score']:.2f}")

            with col2:
                st.subheader("📄 Raw Log Data")
                st.json(selected_alert['log'])

    # ... (The rest of the dashboard logic for real-time updates) ...

# This requires modifying the main loop to store the full alert object
# For example, in the consumer loop:
# st.session_state.full_alerts.insert(0, alert) 
# st.session_state.alerts.insert(0, flat_alert)
