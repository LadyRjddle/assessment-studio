from pathlib import Path
import streamlit as st

st.set_page_config(page_title='ASSESS | Decision Studio', page_icon='✳', layout='wide', initial_sidebar_state='collapsed')
st.markdown("""<style>[data-testid='stHeader'],[data-testid='stSidebar'],footer{display:none!important}.block-container{padding:0!important;max-width:100%!important}</style>""", unsafe_allow_html=True)
base = Path(__file__).resolve().parent
html = (base / 'studio.html').read_text(encoding='utf-8')
js = (base / 'app.js').read_text(encoding='utf-8')
# Bundle the frontend in a single HTML string so the embedded iframe needs no network assets.
html = html.replace('<script src="app.js"></script>', '<script>' + js + '</script>')
if hasattr(st, 'iframe'):
    st.iframe(html, width='stretch', height=1100)
else:
    import streamlit.components.v1 as components
    components.html(html, height=1100, scrolling=True)
