from pathlib import Path
import streamlit as st

st.set_page_config(page_title="ASSESS | Decision Studio", page_icon="✳", layout="wide", initial_sidebar_state="collapsed")
st.markdown("""<style>[data-testid='stHeader'],[data-testid='stToolbar'],[data-testid='stSidebar'],footer{display:none!important}.block-container{padding:0!important;max-width:100%!important}iframe{border:0!important}body{background:#e7e9f6}</style>""", unsafe_allow_html=True)
html = Path(__file__).with_name('studio.html').read_text(encoding='utf-8')
# Modern Streamlit: iframe supports self-contained HTML and JavaScript.
if hasattr(st, 'iframe'):
    st.iframe(html, width='stretch', height=1100)
else:
    import streamlit.components.v1 as components
    components.html(html, height=1100, scrolling=True)
