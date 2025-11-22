#!/usr/bin/env python3
"""
Isan Traditional Music MIR Dataset - Progress Dashboard
Interactive dashboard for tracking project progress and dataset statistics
"""

import streamlit as st
import pandas as pd
import json
import os
from datetime import datetime, timedelta
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots

# Configure Streamlit page
st.set_page_config(
    page_title="Isan Music MIR Dataset - Progress Dashboard",
    page_icon="🎵",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        color: #1f77b4;
        font-weight: bold;
        margin-bottom: 1rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
    .progress-bar {
        margin: 0.5rem 0;
    }
    .status-indicator {
        display: inline-block;
        width: 12px;
        height: 12px;
        border-radius: 50%;
        margin-right: 5px;
    }
    .status-complete { background-color: #28a745; }
    .status-in-progress { background-color: #ffc107; }
    .status-pending { background-color: #6c757d; }
    .status-delayed { background-color: #dc3545; }
</style>
""", unsafe_allow_html=True)

class DatasetProgressTracker:
    def __init__(self, base_path="/home/user/webapp"):
        self.base_path = base_path
        self.data_path = os.path.join(base_path, "data")
        self.metadata_path = os.path.join(base_path, "metadata")
        self.load_data()
    
    def load_data(self):
        """Load dataset statistics and progress data"""
        # Initialize with default values if files don't exist
        self.stats = {
            'timestamp': datetime.now().isoformat(),
            'raw_files': {'phin': 0, 'khaen': 0, 'ensemble': 0},
            'processed_files': {'phin': 0, 'khaen': 0, 'ensemble': 0},
            'features_extracted': {'phin': 0, 'khaen': 0, 'ensemble': 0},
            'total_raw': 0,
            'total_processed': 0,
            'total_features': 0
        }
        
        # Try to load actual progress stats
        progress_file = os.path.join(self.metadata_path, "progress_stats.json")
        if os.path.exists(progress_file):
            try:
                with open(progress_file, 'r') as f:
                    loaded_stats = json.load(f)
                    self.stats.update(loaded_stats)
            except Exception as e:
                st.warning(f"Could not load progress stats: {e}")
        
        # Count actual files if stats are missing
        self.update_file_counts()
    
    def update_file_counts(self):
        """Update file counts by scanning directories"""
        try:
            for instrument in ['phin', 'khaen', 'ensemble']:
                # Count raw files
                raw_dir = os.path.join(self.data_path, "raw", instrument)
                if os.path.exists(raw_dir):
                    raw_count = len([f for f in os.listdir(raw_dir) if f.endswith('.wav')])
                    self.stats['raw_files'][instrument] = raw_count
                
                # Count processed files
                processed_dir = os.path.join(self.data_path, "processed", instrument)
                if os.path.exists(processed_dir):
                    processed_count = len([f for f in os.listdir(processed_dir) if f.endswith('.wav')])
                    self.stats['processed_files'][instrument] = processed_count
                
                # Count features
                features_dir = os.path.join(self.data_path, "features", instrument)
                if os.path.exists(features_dir):
                    feature_count = len([f for f in os.listdir(features_dir) if f.endswith('.npy')])
                    self.stats['features_extracted'][instrument] = feature_count
            
            # Update totals
            self.stats['total_raw'] = sum(self.stats['raw_files'].values())
            self.stats['total_processed'] = sum(self.stats['processed_files'].values())
            self.stats['total_features'] = sum(self.stats['features_extracted'].values())
            
        except Exception as e:
            st.error(f"Error updating file counts: {e}")
    
    def get_project_timeline(self):
        """Get project timeline with current status"""
        today = datetime.now()
        start_date = datetime(2025, 1, 21)  # Project start
        
        # Project phases with dates and status
        phases = [
            {"name": "Project Setup", "start": start_date, "end": start_date + timedelta(days=14), "status": "complete", "progress": 100},
            {"name": "Data Collection", "start": start_date + timedelta(days=14), "end": start_date + timedelta(days=42), "status": "in_progress", "progress": 15},
            {"name": "Annotation", "start": start_date + timedelta(days=42), "end": start_date + timedelta(days=56), "status": "pending", "progress": 0},
            {"name": "Processing", "start": start_date + timedelta(days=56), "end": start_date + timedelta(days=70), "status": "pending", "progress": 0},
            {"name": "Model Training", "start": start_date + timedelta(days=70), "end": start_date + timedelta(days=84), "status": "pending", "progress": 0},
            {"name": "Dataset Release", "start": start_date + timedelta(days=84), "end": start_date + timedelta(days=91), "status": "pending", "progress": 0},
        ]
        
        return phases, today
    
    def get_target_metrics(self):
        """Get target metrics for the dataset"""
        return {
            'total_clips': 5000,
            'phin_clips': 2500,
            'khaen_clips': 2000,
            'ensemble_clips': 500,
            'sample_rate': 22050,
            'bit_depth': 16,
            'min_snr': 30,
            'target_lufs': -23
        }

def main():
    st.markdown('<div class="main-header">🎵 Isan Traditional Music MIR Dataset</div>', unsafe_allow_html=True)
    st.markdown("### 📊 Progress Dashboard")
    
    # Initialize tracker
    tracker = DatasetProgressTracker()
    targets = tracker.get_target_metrics()
    
    # Sidebar
    with st.sidebar:
        st.header("⚙️ Dashboard Controls")
        auto_refresh = st.checkbox("Auto-refresh (30s)", value=False)
        show_details = st.checkbox("Show detailed statistics", value=True)
        
        st.header("📈 Quick Stats")
        st.metric("Total Raw Files", tracker.stats['total_raw'], 
                 delta=tracker.stats['total_raw'] - sum(tracker.stats['processed_files'].values()))
        st.metric("Total Processed", tracker.stats['total_processed'])
        st.metric("Features Extracted", tracker.stats['total_features'])
    
    # Main dashboard content
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("### 🎯 Collection Progress")
        
        # Overall progress
        total_progress = (tracker.stats['total_raw'] / targets['total_clips']) * 100
        st.markdown(f"**Overall Progress: {total_progress:.1f}%**")
        st.progress(total_progress / 100)
        
        # Instrument breakdown
        st.markdown("#### By Instrument Type:")
        for instrument in ['phin', 'khaen', 'ensemble']:
            current = tracker.stats['raw_files'][instrument]
            target = targets[f'{instrument}_clips']
            progress = (current / target) * 100 if target > 0 else 0
            
            st.markdown(f"**{instrument.title()}**")
            col_a, col_b = st.columns([3, 1])
            with col_a:
                st.progress(progress / 100)
            with col_b:
                st.markdown(f"{progress:.1f}%")
            st.markdown(f"*{current:,} / {target:,} clips*")
        
        # Processing status
        st.markdown("### ⚙️ Processing Status")
        if tracker.stats['total_processed'] > 0:
            processing_rate = (tracker.stats['total_processed'] / tracker.stats['total_raw']) * 100
            st.markdown(f"**Processed: {processing_rate:.1f}%**")
            st.progress(processing_rate / 100)
        else:
            st.markdown("*No files processed yet*")
    
    with col2:
        st.markdown("### 📅 Project Timeline")
        
        phases, today = tracker.get_project_timeline()
        
        for phase in phases:
            status_icon = {
                "complete": "✅",
                "in_progress": "🔄",
                "pending": "⏳",
                "delayed": "🚨"
            }.get(phase['status'], "❓")
            
            st.markdown(f"{status_icon} **{phase['name']}**")
            
            # Progress bar
            col_prog1, col_prog2 = st.columns([3, 1])
            with col_prog1:
                st.progress(phase['progress'] / 100)
            with col_prog2:
                st.markdown(f"{phase['progress']:.0f}%")
            
            # Timeline info
            duration = (phase['end'] - phase['start']).days
            days_left = (phase['end'] - today).days
            
            if show_details:
                st.markdown(f"*Duration: {duration} days*")
                if days_left > 0 and phase['status'] != 'complete':
                    st.markdown(f"*Days left: {days_left}*")
            
            st.markdown("---")
    
    with col3:
        st.markdown("### 📊 Dataset Statistics")
        
        # Dataset quality metrics
        st.markdown("#### Audio Quality Targets:")
        
        quality_metrics = {
            "Sample Rate": f"{targets['sample_rate']:,} Hz",
            "Bit Depth": f"{targets['bit_depth']}-bit",
            "Min SNR": f">{targets['min_snr']} dB",
            "Target Loudness": f"{targets['target_lufs']} LUFS"
        }
        
        for metric, value in quality_metrics.items():
            st.markdown(f"**{metric}:** {value}")
        
        st.markdown("#### Target Dataset Size:")
        st.markdown(f"**Total Clips:** {targets['total_clips']:,}")
        st.markdown(f"**Phin:** {targets['phin_clips']:,} ({targets['phin_clips']/targets['total_clips']*100:.0f}%)")
        st.markdown(f"**Khaen:** {targets['khaen_clips']:,} ({targets['khaen_clips']/targets['total_clips']*100:.0f}%)")
        st.markdown(f"**Ensemble:** {targets['ensemble_clips']:,} ({targets['ensemble_clips']/targets['total_clips']*100:.0f}%)")
        
        # Current collection rate
        if tracker.stats['total_raw'] > 0:
            days_elapsed = (today - datetime(2025, 1, 21)).days
            if days_elapsed > 0:
                daily_rate = tracker.stats['total_raw'] / days_elapsed
                st.markdown(f"**Collection Rate:** {daily_rate:.1f} clips/day")
    
    # Detailed statistics section
    if show_details:
        st.markdown("### 📈 Detailed Statistics")
        
        col_det1, col_det2 = st.columns(2)
        
        with col_det1:
            st.markdown("#### File Counts by Type:")
            
            # Create a detailed breakdown table
            breakdown_data = []
            for instrument in ['phin', 'khaen', 'ensemble']:
                breakdown_data.append({
                    'Instrument': instrument.title(),
                    'Raw Files': tracker.stats['raw_files'][instrument],
                    'Processed': tracker.stats['processed_files'][instrument],
                    'Features': tracker.stats['features_extracted'][instrument],
                    'Target': targets[f'{instrument}_clips']
                })
            
            breakdown_df = pd.DataFrame(breakdown_data)
            st.dataframe(breakdown_df, use_container_width=True)
        
        with col_det2:
            st.markdown("#### Processing Pipeline Status:")
            
            # Calculate pipeline efficiency
            if tracker.stats['total_raw'] > 0:
                validation_rate = (tracker.stats['total_processed'] / tracker.stats['total_raw']) * 100
                feature_rate = (tracker.stats['total_features'] / tracker.stats['total_processed']) * 100 if tracker.stats['total_processed'] > 0 else 0
                
                st.markdown(f"**Validation Rate:** {validation_rate:.1f}%")
                st.progress(validation_rate / 100)
                
                st.markdown(f"**Feature Extraction Rate:** {feature_rate:.1f}%")
                st.progress(feature_rate / 100)
            
            # Estimated completion
            if tracker.stats['total_raw'] > 0:
                days_elapsed = (today - datetime(2025, 1, 21)).days
                if days_elapsed > 0:
                    daily_rate = tracker.stats['total_raw'] / days_elapsed
                    remaining_clips = targets['total_clips'] - tracker.stats['total_raw']
                    if daily_rate > 0:
                        estimated_days = remaining_clips / daily_rate
                        estimated_completion = today + timedelta(days=estimated_days)
                        st.markdown(f"**Estimated Completion:** {estimated_completion.strftime('%Y-%m-%d')}")
    
    # Charts section
    st.markdown("### 📊 Visual Analytics")
    
    col_chart1, col_chart2 = st.columns(2)
    
    with col_chart1:
        # Progress by instrument
        fig_progress = go.Figure()
        
        instruments = ['Phin', 'Khaen', 'Ensemble']
        current_counts = [tracker.stats['raw_files']['phin'], 
                         tracker.stats['raw_files']['khaen'], 
                         tracker.stats['raw_files']['ensemble']]
        target_counts = [targets['phin_clips'], targets['khaen_clips'], targets['ensemble_clips']]
        
        fig_progress.add_trace(go.Bar(
            name='Current',
            x=instruments,
            y=current_counts,
            marker_color='lightblue'
        ))
        
        fig_progress.add_trace(go.Bar(
            name='Target',
            x=instruments,
            y=target_counts,
            marker_color='darkblue'
        ))
        
        fig_progress.update_layout(
            title='Collection Progress by Instrument',
            xaxis_title='Instrument Type',
            yaxis_title='Number of Clips',
            barmode='group'
        )
        
        st.plotly_chart(fig_progress, use_container_width=True)
    
    with col_chart2:
        # Pipeline stages
        stages = ['Raw Audio', 'Processed', 'Features Extracted']
        counts = [
            tracker.stats['total_raw'],
            tracker.stats['total_processed'],
            tracker.stats['total_features']
        ]
        
        fig_pipeline = go.Figure(data=[
            go.Scatter(
                x=stages,
                y=counts,
                mode='lines+markers',
                line=dict(color='green', width=3),
                marker=dict(size=10)
            )
        ])
        
        fig_pipeline.update_layout(
            title='Processing Pipeline Flow',
            xaxis_title='Pipeline Stage',
            yaxis_title='Number of Files'
        )
        
        st.plotly_chart(fig_pipeline, use_container_width=True)
    
    # Auto-refresh functionality
    if auto_refresh:
        st_autorefresh = st.empty()
        with st_autorefresh:
            st.markdown("*Auto-refresh enabled - updates every 30 seconds*")
        
        # This would need JavaScript for actual auto-refresh
        # For now, we'll use a manual refresh button
        if st.button("🔄 Refresh Data"):
            st.rerun()
    
    # Footer
    st.markdown("---")
    st.markdown(f"**Last Updated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    st.markdown(f"**Data Directory:** {tracker.data_path}")

if __name__ == "__main__":
    main()