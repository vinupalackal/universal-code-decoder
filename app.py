
import streamlit as st
from core.language_detection import detect_language_heuristic
from core.analysis_utils import analyze_code_structure
from core.ai_providers import get_explanation

st.set_page_config(page_title="Universal Decoder",page_icon="🧠",layout="wide")
st.title("🧠 Universal AI Code Decoder")

with st.sidebar:
    lang_label=st.selectbox("Language",["Auto","Python","C","C++","Rust"])
    provider=st.selectbox("Provider",["openai","ollama","mock"])
    model=st.text_input("Model","gpt-4o-mini")
    detail=st.selectbox("Detail",["low","medium","high"],index=2)
    study=st.selectbox("Study mode",["explanation_only","explanation_plus_quiz","quiz_only"],index=1)
    temp=st.slider("Temperature",0.0,1.0,0.2,0.05)
    openai=st.text_input("OpenAI key",type="password")
    ollama=st.text_input("Ollama URL","http://localhost:11434")
    extra=st.text_area("Extra instructions")

st.subheader("Code")
code=st.text_area("Code",height=260,placeholder="Paste any code here...")
file=st.file_uploader("Or upload source file",type=["py","c","cpp","rs","js","ts","java","go"])
fname=None
if file:
    try:
        code=file.read().decode("utf-8")
        fname=file.name
        st.info(f"Loaded {file.name}")
    except:
        st.error("Invalid file encoding")

if code.strip():
    if lang_label=="Auto":
        lang=detect_language_heuristic(code,fname)
        st.info(f"Detected language: {lang}")
    else:
        lang={"Python":"python","C":"c","C++":"cpp","Rust":"rust"}.get(lang_label,"python")
    st.subheader("Stats")
    st.write(analyze_code_structure(code,language=lang))
else:
    lang="python"

st.subheader("AI Output")
if st.button("Decode with AI"):
    if not code.strip():
        st.warning("Paste code first")
    else:
        out=get_explanation(provider,model,code,lang,detail,study,[],extra,
                            temperature=temp,openai_api_key=openai,ollama_base_url=ollama)
        st.markdown(out)
