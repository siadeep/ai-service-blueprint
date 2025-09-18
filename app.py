import streamlit as st
from streamlit_mermaid import st_mermaid
import PyPDF2
import io
from blueprint_analyzer import BlueprintAnalyzer

st.set_page_config(page_title="AI Service Blueprint Analyzer", layout="wide")

# Updated CSS without logo positioning since we'll use st.image
st.markdown("""
<style>
.best-blueprint {
    background-color: #e8f5e8;
    border-left: 5px solid #28a745;
    box-shadow: 0 2px 4px rgba(0,0,0,0.1);
}
.blueprint-header {
    font-size: 1.2em;
    font-weight: bold;
    color: #2c3e50;
    margin-bottom: 10px;
    background: none !important;
}
.best-badge {
    background-color: #28a745;
    color: white;
    padding: 3px 10px;
    border-radius: 15px;
    font-size: 0.8em;
    margin-left: 10px;
}
/* Remove Streamlit's default header backgrounds */
.stMarkdown > div[data-testid="stMarkdownContainer"] > div {
    background: none !important;
    padding: 0 !important;
}
h1, h2, h3 {
    background: none !important;
    padding: 0 !important;
}
/* Remove the fixed height container, let mermaid size naturally */
.stMermaid {
    border: 1px solid #ddd;
    border-radius: 8px;
    margin: 10px 0;
}
</style>
""", unsafe_allow_html=True)

# Header with logo
header_col1, header_col2 = st.columns([4, 1])
with header_col1:
    st.title("AI-Powered Service Blueprint Enhancement")
    st.subheader("Dubai Government Excellence Initiative")
with header_col2:
    try:
        st.image("logo-tec.svg", width=120)
    except:
        st.write("") # Empty placeholder if logo not found

# Initialize analyzer
if 'analyzer' not in st.session_state:
    st.session_state.analyzer = BlueprintAnalyzer()

# File upload
uploaded_file = st.file_uploader(
    "Upload Current Service Blueprint", 
    type=['pdf', 'txt'],
    help="Upload a PDF or text file containing your current service blueprint"
)

if uploaded_file:
    # Extract text
    content = st.session_state.analyzer.extract_text(uploaded_file)
    
    with st.expander("Extracted Content Preview"):
        st.text_area("Content", content[:1000] + "...", height=200, disabled=True)
    
    if st.button("Generate 3 Blueprint Options", type="primary", use_container_width=True):
        with st.spinner("AI is analyzing your service blueprint and generating 3 optimized options..."):
            try:
                # Get current state analysis
                current_analysis = st.session_state.analyzer.analyze_current_state(content)
                
                # Generate 3 different improvement options
                option1 = st.session_state.analyzer.generate_improvement_option(current_analysis, "efficiency-focused")
                option2 = st.session_state.analyzer.generate_improvement_option(current_analysis, "citizen-experience-focused")
                option3 = st.session_state.analyzer.generate_improvement_option(current_analysis, "digital-transformation-focused")
                
                # Generate mermaid diagrams for each
                current_mermaid = st.session_state.analyzer.create_current_journey_diagram(current_analysis)
                option1_mermaid = st.session_state.analyzer.create_future_journey_diagram(option1)
                option2_mermaid = st.session_state.analyzer.create_future_journey_diagram(option2)
                option3_mermaid = st.session_state.analyzer.create_future_journey_diagram(option3)
                
                # Determine best option
                best_option = st.session_state.analyzer.evaluate_best_option(option1, option2, option3)
                
                # Store in session state
                st.session_state.current_analysis = current_analysis
                st.session_state.current_mermaid = current_mermaid
                st.session_state.options = {
                    'option1': {'content': option1, 'mermaid': option1_mermaid, 'title': 'Efficiency-Focused Blueprint'},
                    'option2': {'content': option2, 'mermaid': option2_mermaid, 'title': 'Citizen Experience-Focused Blueprint'},
                    'option3': {'content': option3, 'mermaid': option3_mermaid, 'title': 'Digital Transformation-Focused Blueprint'}
                }
                st.session_state.best_option = best_option
                
            except Exception as e:
                st.error(f"Error: {str(e)}")

# Display results if available
if hasattr(st.session_state, 'current_analysis'):
    
    # Current State Section
    st.markdown('<div class="blueprint-card">', unsafe_allow_html=True)
    st.write("**Current State Analysis**")
    
    # Remove the custom container, let streamlit handle sizing
    try:
        if st.session_state.current_mermaid.startswith('journey'):
            st_mermaid(st.session_state.current_mermaid, key="current_state")
        else:
            st.code(st.session_state.current_mermaid, language='text')
    except:
        st.code(st.session_state.current_mermaid, language='text')
    
    # Analysis details below
    with st.expander("Current State Details", expanded=False):
        st.write(st.session_state.current_analysis)
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Blueprint Options Section
    st.write("**AI-Generated Blueprint Options**")
    
    # Display each option
    for i, (key, option_data) in enumerate(st.session_state.options.items(), 1):
        is_best = str(i) == st.session_state.best_option
        card_class = "blueprint-card best-blueprint" if is_best else "blueprint-card"
        
        st.markdown(f'<div class="{card_class}">', unsafe_allow_html=True)
        
        # Header with best badge
        if is_best:
            st.write(f"**Option {i}: {option_data['title']}** :green[RECOMMENDED]")
        else:
            st.write(f"**Option {i}: {option_data['title']}**")
        
        # Let mermaid size naturally without forced container
        try:
            if option_data['mermaid'].startswith('journey'):
                st_mermaid(option_data['mermaid'], key=f"option_{i}")
            else:
                st.code(option_data['mermaid'], language='text')
        except:
            st.code(option_data['mermaid'], language='text')
        
        # Content below the diagram
        with st.expander(f"Option {i} Details", expanded=is_best):
            st.write(option_data['content'])
        
        # Show dynamic metrics for best option
        if is_best and hasattr(st.session_state, 'expected_metrics'):
            st.markdown('<div class="metrics-container">', unsafe_allow_html=True)
            st.markdown("**Expected Impact:**")
            met_col1, met_col2, met_col3 = st.columns(3)
            
            metrics = st.session_state.expected_metrics
            with met_col1:
                st.metric(
                    metrics.get('time_metric', {}).get('label', 'Time Reduction'),
                    metrics.get('time_metric', {}).get('value', 'N/A'),
                    metrics.get('time_metric', {}).get('delta', '')
                )
            with met_col2:
                st.metric(
                    metrics.get('quality_metric', {}).get('label', 'Quality Improvement'),
                    metrics.get('quality_metric', {}).get('value', 'N/A'),
                    metrics.get('quality_metric', {}).get('delta', '')
                )
            with met_col3:
                st.metric(
                    metrics.get('satisfaction_metric', {}).get('label', 'Satisfaction Boost'),
                    metrics.get('satisfaction_metric', {}).get('value', 'N/A'),
                    metrics.get('satisfaction_metric', {}).get('delta', '')
                )
            st.markdown('</div>', unsafe_allow_html=True)
        
        st.markdown('</div>', unsafe_allow_html=True)
    
    # Summary section with dynamic overall metrics
    if hasattr(st.session_state, 'overall_metrics'):
        st.markdown('<div class="metrics-container">', unsafe_allow_html=True)
        st.write("**Overall Transformation Impact**")
        
        final_col1, final_col2, final_col3, final_col4 = st.columns(4)
        overall = st.session_state.overall_metrics
        
        with final_col1:
            st.metric(
                overall.get('processing_time', {}).get('label', 'Processing Time'),
                overall.get('processing_time', {}).get('value', 'N/A'),
                overall.get('processing_time', {}).get('delta', '')
            )
        with final_col2:
            st.metric(
                overall.get('digital_adoption', {}).get('label', 'Digital Adoption'),
                overall.get('digital_adoption', {}).get('value', 'N/A'),
                overall.get('digital_adoption', {}).get('delta', '')
            )
        with final_col3:
            st.metric(
                overall.get('success_rate', {}).get('label', 'First-time Success'),
                overall.get('success_rate', {}).get('value', 'N/A'),
                overall.get('success_rate', {}).get('delta', '')
            )
        with final_col4:
            st.metric(
                overall.get('waiting_time', {}).get('label', 'Waiting Time'),
                overall.get('waiting_time', {}).get('value', 'N/A'),
                overall.get('waiting_time', {}).get('delta', '')
            )
        
        st.markdown('</div>', unsafe_allow_html=True)