import streamlit as st
import io
import json
import pandas as pd
import time
import sys
import os

# ----------------------------
# 0. 核心配置与路径
# ----------------------------
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

CONFIG_FILE = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "config.json")
def load_config():
    try:
        with open(CONFIG_FILE, "r") as f: return json.load(f)
    except: return {}

def save_config(api_key, base_url, model_name, img_api_key, img_base_url, img_model_name):
    with open(CONFIG_FILE, "w") as f:
        json.dump({
            "api_key": api_key, 
            "base_url": base_url, 
            "model_name": model_name,
            "img_api_key": img_api_key,
            "img_base_url": img_base_url,
            "img_model_name": img_model_name
        }, f)

local_cfg = load_config()

# ----------------------------
# 1. 页面声明
# ----------------------------
st.set_page_config(
    page_title="SMARTDOC",
    page_icon="💠",
    layout="wide",
    initial_sidebar_state="collapsed"
)

if 'page' not in st.session_state: st.session_state['page'] = 'home'
if 'parsed_structure' not in st.session_state: st.session_state['parsed_structure'] = None
if 'parsed_structure_v2' not in st.session_state: st.session_state['parsed_structure_v2'] = None

# ----------------------------
# 2. Cyberpunk "Light" Theme UI (Bright Futuristic)
# ----------------------------
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Chakra+Petch:wght@400;500;600;700&family=Noto+Sans+SC:wght@400;500;700;900&family=Syncopate:wght@400;700&display=swap');

    /* CSS Variables for Bright Futuristic Theme */
    :root {
        --bg-main: #EBF2FA; /* 明亮的科技灰蓝 */
        --bg-grid: #D5E1F2;
        --neon-cyan: #00A3FF;
        --neon-pink: #FF3366;
        --neon-purple: #7B2CBF;
        --text-dark: #1A233A; /* 深空蓝字体，确保亮背景上的可读性 */
        --text-muted: #5C6B89;
        --glass-bg: rgba(255, 255, 255, 0.7);
        --glass-border: rgba(0, 163, 255, 0.3);
        --panel-shadow: 0 15px 35px rgba(26, 35, 58, 0.08);
    }

    /* Bright Grid Background */
    .stApp {
        background-color: var(--bg-main);
        background-image: 
            linear-gradient(var(--bg-grid) 1px, transparent 1px),
            linear-gradient(90deg, var(--bg-grid) 1px, transparent 1px);
        background-size: 30px 30px;
        background-position: center center;
        color: var(--text-dark);
        font-family: 'Noto Sans SC', 'Chakra Petch', sans-serif;
    }

    /* Hide standard elements */
    [data-testid="stHeader"] { display: none !important; }
    [data-testid="stSidebar"] { display: none !important; }

    /* Subtle Animated Glowing Orbs for Bright Theme */
    .stApp::before, .stApp::after {
        content: '';
        position: fixed;
        width: 1000px; height: 1000px;
        border-radius: 50%;
        filter: blur(120px);
        z-index: -1;
        opacity: 0.5;
        animation: float 25s infinite ease-in-out alternate;
    }
    
    .stApp::before {
        top: -300px; left: -200px;
        background: radial-gradient(circle, rgba(123, 44, 191, 0.15) 0%, transparent 60%);
    }
    
    .stApp::after {
        bottom: -300px; right: -200px;
        background: radial-gradient(circle, rgba(0, 163, 255, 0.15) 0%, transparent 60%);
        animation-delay: -12s;
    }

    @keyframes float {
        0% { transform: translate(0, 0) scale(1); }
        100% { transform: translate(80px, 80px) scale(1.1); }
    }

    /* Cyber Typography - Bright Edition */
    .brand-glitch {
        font-family: 'Syncopate', 'Noto Sans SC', sans-serif;
        font-size: 4rem;
        font-weight: 900;
        color: var(--text-dark);
        text-transform: uppercase;
        margin: 0;
        position: relative;
        text-shadow: 
            3px 0 rgba(0, 163, 255, 0.4),
            -3px 0 rgba(255, 51, 102, 0.4);
        letter-spacing: -1px;
        line-height: 1.1;
    }
    
    .brand-subtitle {
        font-family: 'Chakra Petch', 'Noto Sans SC', sans-serif;
        color: var(--neon-cyan);
        font-size: 1.1rem;
        font-weight: 600;
        letter-spacing: 6px;
        text-transform: uppercase;
        margin-top: 0.5rem;
        margin-bottom: 2.5rem;
        border-bottom: 2px solid var(--neon-cyan);
        padding-bottom: 1rem;
        display: inline-block;
    }

    /* Sci-Fi Floating Panels - White Glass */
    .scifi-panel {
        background: var(--glass-bg);
        backdrop-filter: blur(20px);
        -webkit-backdrop-filter: blur(20px);
        border: 1px solid rgba(255,255,255,0.8);
        border-left: 4px solid var(--neon-cyan);
        padding: 2.5rem;
        position: relative;
        overflow: hidden;
        margin-bottom: 2rem;
        box-shadow: var(--panel-shadow);
        clip-path: polygon(0 0, calc(100% - 20px) 0, 100% 20px, 100% 100%, 20px 100%, 0 calc(100% - 20px));
        transition: transform 0.3s ease, box-shadow 0.3s ease;
    }

    .scifi-panel:hover {
        transform: translateY(-5px);
        box-shadow: 0 25px 45px rgba(0, 163, 255, 0.15);
        border-left-color: var(--neon-pink);
    }

    .scifi-panel h3, .section-title {
        font-family: 'Noto Sans SC', sans-serif;
        color: var(--text-dark);
        font-size: 1.3rem;
        font-weight: 700;
        letter-spacing: 1px;
        margin-bottom: 1rem;
        display: flex;
        align-items: center;
        gap: 12px;
    }

    .scifi-panel h3 span.eng, .section-title span.eng {
        font-family: 'Chakra Petch', sans-serif;
        color: var(--text-muted);
        font-size: 0.9rem;
        font-weight: 500;
        letter-spacing: 2px;
        background: rgba(0,0,0,0.05);
        padding: 2px 8px;
        border-radius: 4px;
    }
    
    .scifi-panel p {
        font-size: 1.05rem;
        line-height: 1.7;
        color: var(--text-muted);
        font-weight: 500;
    }

    /* Bright Terminal Nav Bar */
    .nav-wrapper {
        display: flex;
        justify-content: center;
        margin: 2rem 0 4rem 0;
    }
    
    .nav-container {
        display: inline-flex;
        background: #FFFFFF;
        border: 1px solid rgba(0,0,0,0.08);
        padding: 0.5rem;
        box-shadow: var(--panel-shadow);
        clip-path: polygon(15px 0, 100% 0, 100% calc(100% - 15px), calc(100% - 15px) 100%, 0 100%, 0 15px);
    }

    .nav-btn > button {
        background: transparent !important;
        border: none !important;
        color: var(--text-muted) !important;
        font-family: 'Noto Sans SC', sans-serif !important;
        font-weight: 700 !important;
        font-size: 1rem !important;
        letter-spacing: 1px !important;
        padding: 0.8rem 2.5rem !important;
        transition: all 0.3s ease !important;
        border-radius: 0 !important;
        display: flex;
        flex-direction: column;
        align-items: center;
        line-height: 1.2;
    }

    .nav-btn > button:hover {
        background: rgba(0, 163, 255, 0.08) !important;
        color: var(--neon-cyan) !important;
    }

    /* Action Buttons */
    .stButton > button {
        background: linear-gradient(135deg, var(--neon-cyan), var(--neon-purple)) !important;
        color: #FFFFFF !important;
        border: none !important;
        font-family: 'Noto Sans SC', sans-serif !important;
        font-size: 1.1rem !important;
        font-weight: 700 !important;
        letter-spacing: 2px !important;
        padding: 1.5rem !important;
        border-radius: 0 !important;
        clip-path: polygon(15px 0, 100% 0, 100% calc(100% - 15px), calc(100% - 15px) 100%, 0 100%, 0 15px) !important;
        transition: all 0.4s cubic-bezier(0.175, 0.885, 0.32, 1.275) !important;
        width: 100% !important;
        box-shadow: 0 10px 20px rgba(0, 163, 255, 0.3) !important;
    }

    .stButton > button:hover {
        background: linear-gradient(135deg, var(--neon-pink), var(--neon-purple)) !important;
        transform: translateY(-2px) scale(1.01) !important;
        box-shadow: 0 15px 30px rgba(255, 51, 102, 0.4) !important;
    }

    /* Bright Cyber Inputs */
    .stTextArea textarea, .stTextInput input {
        background: rgba(255, 255, 255, 0.9) !important;
        border: 2px solid rgba(0, 163, 255, 0.2) !important;
        color: var(--text-dark) !important;
        font-family: 'Noto Sans SC', monospace !important;
        font-size: 1.1rem !important;
        font-weight: 500 !important;
        border-radius: 0 !important;
        padding: 1.5rem !important;
        box-shadow: inset 0 2px 5px rgba(0,0,0,0.02) !important;
        transition: all 0.3s ease !important;
    }

    .stTextArea textarea:focus, .stTextInput input:focus {
        border-color: var(--neon-cyan) !important;
        box-shadow: 0 0 0 4px rgba(0, 163, 255, 0.15) !important;
        outline: none !important;
        background: #FFFFFF !important;
    }

    /* Radio Group */
    .stRadio > div {
        background: #FFFFFF;
        border: 1px solid rgba(0,0,0,0.05);
        padding: 2.5rem;
        border-left: 8px solid var(--neon-purple);
        box-shadow: var(--panel-shadow);
        gap: 15px !important;
    }
    
    .stRadio label {
        color: var(--text-dark) !important;
        font-family: 'Noto Sans SC', sans-serif !important;
        font-size: 1.5rem !important;
        font-weight: 700 !important;
        cursor: pointer !important;
        line-height: 1.4 !important;
    }

    /* Data Container (Preview) */
    .doc-preview-wrapper {
        position: relative;
        padding: 3px;
        background: linear-gradient(135deg, var(--neon-cyan), rgba(255,255,255,0.5), var(--neon-purple));
        clip-path: polygon(0 0, calc(100% - 30px) 0, 100% 30px, 100% 100%, 30px 100%, 0 calc(100% - 30px));
        box-shadow: var(--panel-shadow);
    }
    
    .doc-preview-inner {
        background: #FFFFFF;
        padding: 3rem;
        clip-path: polygon(0 0, calc(100% - 29px) 0, 100% 29px, 100% 100%, 29px 100%, 0 calc(100% - 29px));
    }

    /* Inner text formatting for preview */
    .doc-preview-content {
        color: #333333;
        font-family: 'Noto Serif SC', serif;
    }
    
    .doc-preview-content h1 {
        font-family: 'Noto Sans SC', sans-serif;
        color: var(--text-dark);
        text-align: center;
        font-size: 2.2rem;
        font-weight: 900;
        margin-bottom: 2rem;
        border-bottom: 2px solid rgba(0, 163, 255, 0.2);
        padding-bottom: 1rem;
    }

    .doc-preview-content h2 {
        font-family: 'Noto Sans SC', sans-serif;
        color: var(--neon-cyan);
        font-size: 1.4rem;
        font-weight: 700;
        margin-top: 2rem;
        margin-bottom: 1rem;
        border-left: 4px solid var(--neon-cyan);
        padding-left: 12px;
    }

    .doc-preview-content p {
        font-size: 1.1rem;
        line-height: 1.8;
        margin-bottom: 1.2rem;
        text-justify: inter-word;
        color: #4A5568;
    }

    .custom-table {
        width: 100%;
        border-collapse: collapse;
        margin-bottom: 1.5rem;
        font-family: 'Noto Sans SC', sans-serif;
        font-size: 0.95rem;
    }
    .custom-table th {
        background: rgba(0, 163, 255, 0.1);
        color: var(--text-dark);
        padding: 12px;
        text-align: left;
        border-bottom: 2px solid var(--neon-cyan);
    }
    .custom-table td {
        padding: 12px;
        border-bottom: 1px solid rgba(0,0,0,0.05);
        color: #4A5568;
    }
    
    /* Progress bar override */
    .stProgress > div > div > div > div {
        background-color: var(--neon-cyan) !important;
    }

    /* Empty state */
    .glitch-empty {
        text-align: center;
        padding: 40% 0;
        color: rgba(26, 35, 58, 0.2);
        font-family: 'Chakra Petch', sans-serif;
        font-size: 2rem;
        font-weight: 700;
        letter-spacing: 5px;
    }

    /* Custom Webkit Scrollbar */
    ::-webkit-scrollbar { width: 8px; height: 8px; }
    ::-webkit-scrollbar-track { background: rgba(0,0,0,0.02); }
    ::-webkit-scrollbar-thumb { background: rgba(0, 163, 255, 0.3); border-radius: 4px; }
    ::-webkit-scrollbar-thumb:hover { background: var(--neon-cyan); }
</style>
""", unsafe_allow_html=True)

# ----------------------------
# 3. 核心路由与导航
# ----------------------------
PRESETS = {
    "国家政务标准 [GOV-STD]": {"t_font": "方正小标宋简体", "b_font": "仿宋", "t_size": 36, "b_size": 16, "spacing": 1.5, "color": "#000000"},
    "商业精英简报 [BIZ-EXEC]": {"t_font": "微软雅黑", "b_font": "微软雅黑", "t_size": 28, "b_size": 12, "spacing": 1.2, "color": "#1A233A"},
    "学术论文大纲 [ACAD-SYNC]": {"t_font": "黑体", "b_font": "宋体", "t_size": 24, "b_size": 12, "spacing": 1.5, "color": "#000000"},
    "科技创新提案 [TECH-PROPOSAL]": {"t_font": "微软雅黑", "b_font": "等线", "t_size": 30, "b_size": 11, "spacing": 1.3, "color": "#00A3FF"},
    "项目立项报告 [PROJECT-INIT]": {"t_font": "黑体", "b_font": "仿宋", "t_size": 32, "b_size": 14, "spacing": 1.4, "color": "#000000"},
    "年度工作总结 [ANNUAL-SUMM]": {"t_font": "方正小标宋简体", "b_font": "楷体", "t_size": 34, "b_size": 15, "spacing": 1.6, "color": "#000000"},
    "行业调研报告 [MARKET-RESEARCH]": {"t_font": "微软雅黑", "b_font": "宋体", "t_size": 26, "b_size": 11, "spacing": 1.1, "color": "#7B2CBF"}
}

def on_style_change():
    style = st.session_state['style_select']
    if style in PRESETS:
        p = PRESETS[style]
        st.session_state['title_font'] = p['t_font']
        st.session_state['body_font'] = p['b_font']
        st.session_state['title_size'] = p['t_size']
        st.session_state['body_size'] = p['b_size']
        st.session_state['line_spacing'] = p['spacing']
        st.session_state['title_color'] = p['color']

def navigate_to(page):
    st.session_state['page'] = page
    st.rerun()

def render_navigation():
    st.markdown("<div style='text-align: center; margin-top: 2rem;'>", unsafe_allow_html=True)
    st.markdown("<h1 class='brand-glitch'>智能文档 <span style='color:var(--neon-pink);'>//</span> MATRIX</h1>", unsafe_allow_html=True)
    st.markdown("<div class='brand-subtitle'>v2.0 语义织构矩阵已就绪 // SYSTEM ONLINE</div>", unsafe_allow_html=True)

    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("<div class='nav-wrapper'><div class='nav-container'>", unsafe_allow_html=True)
    col1, col2, col3, col4, col5, col6 = st.columns(6)
    with col1:
        st.markdown("<div class='nav-btn'>", unsafe_allow_html=True)
        if st.button("全景视界 \n DASHBOARD"): navigate_to('home')
        st.markdown("</div>", unsafe_allow_html=True)
    with col2:
        st.markdown("<div class='nav-btn'>", unsafe_allow_html=True)
        if st.button("智能创作 \n CREATION"): navigate_to('creation')
        st.markdown("</div>", unsafe_allow_html=True)
    with col3:
        st.markdown("<div class='nav-btn'>", unsafe_allow_html=True)
        if st.button("文档格式重构 \n RECONSTRUCT"): navigate_to('parser')
        st.markdown("</div>", unsafe_allow_html=True)
    with col4:
        st.markdown("<div class='nav-btn'>", unsafe_allow_html=True)
        if st.button("视觉实验室 \n VISION LAB"): navigate_to('image_lab')
        st.markdown("</div>", unsafe_allow_html=True)
    with col5:
        st.markdown("<div class='nav-btn'>", unsafe_allow_html=True)
        if st.button("知识库 \n KNOWLEDGE"): navigate_to('knowledge_base')
        st.markdown("</div>", unsafe_allow_html=True)
    with col6:
        st.markdown("<div class='nav-btn'>", unsafe_allow_html=True)
        if st.button("系统配置 \n SETTINGS"): navigate_to('settings')
        st.markdown("</div>", unsafe_allow_html=True)
    st.markdown("</div></div>", unsafe_allow_html=True)

# ----------------------------
# 4. 视图：首页
# ----------------------------
def view_home():
    render_navigation()
    
    col1, col2, col3, col4 = st.columns(4, gap="medium")

    with col1:
        st.markdown("""
        <div class='scifi-panel' style='padding: 1.5rem;'>
            <h3>协同调度 <span class='eng'>ORCHESTRATION</span></h3>
            <p style='font-size: 0.95rem;'>基于 LangGraph 构建的分布式管线，同步驱动规划、撰写与排版逻辑协议。</p>
        </div>
        """, unsafe_allow_html=True)
    with col2:
        st.markdown("""
        <div class='scifi-panel' style='padding: 1.5rem;'>
            <h3>语义矩阵 <span class='eng'>SEMANTICS</span></h3>
            <p style='font-size: 0.95rem;'>强大的神经网络解析引擎，将非结构化数据重构为严谨的层级逻辑结构。</p>
        </div>
        """, unsafe_allow_html=True)
    with col3:
        st.markdown("""
        <div class='scifi-panel' style='padding: 1.5rem;'>
            <h3>排印遥测 <span class='eng'>TELEMETRY</span></h3>
            <p style='font-size: 0.95rem;'>精准的 Word 渲染，兼容公文及学术标准，输出即终稿，零人工干预。</p>
        </div>
        """, unsafe_allow_html=True)
    with col4:
        st.markdown("""
        <div class='scifi-panel' style='padding: 1.5rem;'>
            <h3>视觉实验 <span class='eng'>VISION LAB</span></h3>
            <p style='font-size: 0.95rem;'>集成 A2A 多模态链路，实现学术插图、架构图的智能生成与多维审校。</p>
        </div>
        """, unsafe_allow_html=True)
        
    st.markdown("<div style='text-align:center; margin-top: 3rem; margin-bottom: 5rem;'>", unsafe_allow_html=True)
    c_btn1, c_btn2, c_btn3 = st.columns([1, 2, 1])
    with c_btn2:
        if st.button("⚡ 启动创作序列 // INITIALIZE SEQUENCE"): navigate_to('creation')
    st.markdown("</div>", unsafe_allow_html=True)

# ----------------------------
# 5. 视图：智能创作
# ----------------------------
def view_creation():
    render_navigation()
    
    # Initialize typography in session state if not present
    if 'title_font' not in st.session_state:
        st.session_state['title_font'] = "方正小标宋简体"
        st.session_state['body_font'] = "仿宋"
        st.session_state['title_size'] = 36
        st.session_state['body_size'] = 16
        st.session_state['line_spacing'] = 1.5
        st.session_state['title_color'] = "#000000"

    col_in, col_out = st.columns([1, 1], gap="large")

    with col_in:
        st.markdown("<div class='section-title' style='margin-bottom:10px;'>输入主题或内容 <span class='eng'>TOPIC OR CONTENT</span></div>", unsafe_allow_html=True)
        topic = st.text_area("topic_input", placeholder="在此输入您的报告主题、研究方向或核心意图...", height=200, label_visibility="collapsed")
        st.markdown("<div class='section-title' style='margin-top:25px; margin-bottom:10px;'>预设模板 <span class='eng'>PRESET TEMPLATES</span></div>", unsafe_allow_html=True)
        
        style_type = st.radio("style_select_radio", [
            "国家政务标准 [GOV-STD]", 
            "商业精英简报 [BIZ-EXEC]", 
            "学术论文大纲 [ACAD-SYNC]",
            "科技创新提案 [TECH-PROPOSAL]",
            "项目立项报告 [PROJECT-INIT]",
            "年度工作总结 [ANNUAL-SUMM]",
            "行业调研报告 [MARKET-RESEARCH]"
        ], label_visibility="collapsed", on_change=on_style_change, key="style_select")
        
        st.markdown("<div class='section-title' style='margin-top:25px; margin-bottom:10px;'>⚙️ 高级排版协议 <span class='eng'>TYPOGRAPHY PROTOCOL</span></div>", unsafe_allow_html=True)
        # 使用自定义容器模拟与上方一致的视觉宽度
        with st.container():
            st.markdown("<div style='background:rgba(255,255,255,0.5); padding:20px; border-radius:4px; border:1px solid rgba(0,163,255,0.1);'>", unsafe_allow_html=True)
            c1, c2 = st.columns(2)
            
            title_fonts = ["方正小标宋简体", "黑体", "宋体", "微软雅黑"]
            body_fonts = ["仿宋", "宋体", "楷体", "等线"]
            
            with c1:
                t_idx = title_fonts.index(st.session_state['title_font']) if st.session_state['title_font'] in title_fonts else 0
                title_font = st.selectbox("标题字体 / TITLE FONT", title_fonts, index=t_idx, key="title_font_select")
                # Sync back to session state for the workflow
                st.session_state['title_font'] = title_font
                
                b_idx = body_fonts.index(st.session_state['body_font']) if st.session_state['body_font'] in body_fonts else 0
                body_font = st.selectbox("正文字体 / BODY FONT", body_fonts, index=b_idx, key="body_font_select")
                st.session_state['body_font'] = body_font
                
                title_color = st.color_picker("标题颜色 / TITLE COLOR", st.session_state['title_color'], key="title_color_picker")
                st.session_state['title_color'] = title_color
            with c2:
                title_size = st.number_input("标题字号 / TITLE SIZE", value=st.session_state['title_size'], key="title_size_input")
                st.session_state['title_size'] = title_size
                
                body_size = st.number_input("正文字号 / BODY SIZE", value=st.session_state['body_size'], key="body_size_input")
                st.session_state['body_size'] = body_size
                
                line_spacing = st.number_input("行间距 / LINE SPACING", value=st.session_state['line_spacing'], step=0.1, key="line_spacing_input")
                st.session_state['line_spacing'] = line_spacing
            st.markdown("</div>", unsafe_allow_html=True)

        st.markdown("<div class='section-title' style='margin-top:25px; margin-bottom:10px;'>🧠 扩展神经能力 <span class='eng'>ENHANCEMENTS</span></div>", unsafe_allow_html=True)
        with st.container():
            st.markdown("<div style='background:rgba(255,255,255,0.5); padding:20px; border-radius:4px; border:1px solid rgba(0,163,255,0.1);'>", unsafe_allow_html=True)
            col_e1, col_e2, col_e3 = st.columns(3)
            with col_e1:
                enable_search = st.toggle("🌐 开启联网增强搜索 (MCP)", value=True)
            with col_e2:
                enable_img_gen = st.toggle("🖼️ 开启自动图片生成 (A2A)", value=True)
            with col_e3:
                enable_rag = st.toggle("📚 开启知识库增强 (RAG)", value=False)
            st.markdown("</div>", unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)

        if st.button("⚙️ 编译执行 // COMPILE & RUN"):
            if not local_cfg.get("api_key"): st.error("错误：未在配置区发现 API 密钥。")
            elif not topic: st.warning("警告：输入主题或内容不能为空。")
            else:
                from smartdoc_ai.workflows.document_workflow import create_document_workflow
                
                # Progress Bar Integration
                prog = st.progress(0, text="初始化神经同步网络... INIT NEURAL SYNC...")
                time.sleep(0.5)
                prog.progress(20, text="建立代理协同管线... ORCHESTRATING AGENTS...")
                time.sleep(0.5)
                prog.progress(40, text="调用大模型并生成逻辑树 (此过程较长)... GENERATING LOGIC TREE...")
                
                try:
                    workflow_config = local_cfg.copy()
                    workflow_config["enable_search"] = enable_search
                    workflow_config["enable_image_generation"] = enable_img_gen
                    workflow_config["enable_rag"] = enable_rag
                    
                    workflow = create_document_workflow()
                    result = workflow.invoke({
                        "topic": topic,
                        "style_config": {
                            "title": {"font": st.session_state['title_font'], "size": st.session_state['title_size'], "align": "center", "bold": True, "color": st.session_state['title_color']},
                            "heading": {"font": "黑体", "size": 16, "bold": True, "space_before": 20, "space_after": 10},
                            "body": {"font": st.session_state['body_font'], "size": st.session_state['body_size'], "line_spacing": st.session_state['line_spacing'], "first_line_indent": 24}
                        },
                        "config": workflow_config
                    })
                    
                    prog.progress(85, text="执行渲染排版协议... RENDERING TELEMETRY...")
                    time.sleep(0.5)
                    st.session_state['parsed_structure_v2'] = result.get("document")
                    
                    prog.progress(100, text="解析与编译完成 // COMPILATION COMPLETE")
                    time.sleep(0.5)
                    st.rerun()
                except Exception as e:
                    st.error(f"系统故障 (SYS.FAULT): {str(e)}")

        if st.session_state.get('parsed_structure_v2'):
            from smartdoc_ai.document_engine.render_engine import DocRenderer
            renderer = DocRenderer()
            doc = renderer.render(st.session_state['parsed_structure_v2'])
            bio = io.BytesIO()
            doc.save(bio)
            st.markdown("<div style='margin-top: 2rem;'></div>", unsafe_allow_html=True)
            st.download_button("📥 提取数据晶体 // EXTRACT .DOCX", data=bio.getvalue(), file_name=f"SmartDoc_Nexus_Output.docx", use_container_width=True)

    with col_out:
        render_preview(st.session_state.get('parsed_structure_v2'), True)

# ----------------------------
# 6. 视图：文档格式重构
# ----------------------------
def view_parser():
    render_navigation()

    col_in, col_out = st.columns([1, 1], gap="large")
    with col_in:
        st.markdown("<div class='section-title' style='margin-bottom:10px;'>接入原始数据流 <span class='eng'>RAW STREAM</span></div>", unsafe_allow_html=True)
        
        uploaded_file = st.file_uploader("上传本地文档 // UPLOAD DOCUMENT (TXT/DOCX/PDF/IMG)", type=["txt", "docx", "pdf", "png", "jpg", "jpeg", "webp"])
        extracted_text = ""
        if uploaded_file is not None:
            from smartdoc_ai.tools.ocr_tool import process_document_upload
            with st.spinner("正在提取文本与运行视觉模型扫描... EXTRACTING & OCR..."):
                extracted_text = process_document_upload(uploaded_file, local_cfg.get("api_key", ""), local_cfg.get("base_url", ""))
                
        raw_text = st.text_area("raw_text_input", height=350, value=extracted_text, placeholder="在此粘贴无结构的笔记、草稿或混乱文本片段，或使用上方上传文档功能...", label_visibility="collapsed")
        st.markdown("<br>", unsafe_allow_html=True)

        if st.button("⚡ 深度重构 // EXECUTE RECONSTRUCTION"):
            from smartdoc_ai.core.llm_parser import parse_text_with_llm
            if not local_cfg.get("api_key"): st.error("错误：未授权，缺少 API 密钥。")
            elif not raw_text: st.warning("警告：检测到空数据流。")
            else:
                prog = st.progress(0, text="提取基础文本特征... EXTRACTING...")
                time.sleep(0.5)
                prog.progress(30, text="大模型语义重排中... DECRYPTING SEMANTICS...")
                try:
                    structure = parse_text_with_llm(raw_text, local_cfg.get("api_key"), local_cfg.get("base_url"), local_cfg.get("model_name"))
                    prog.progress(80, text="重构逻辑节点... REBUILDING NODES...")
                    time.sleep(0.5)
                    st.session_state['parsed_structure'] = structure
                    prog.progress(100, text="重构完成 // RECONSTRUCTION COMPLETE")
                    time.sleep(0.5)
                    st.rerun()
                except Exception as e:
                    st.error(f"系统故障 (SYS.FAULT): {str(e)}")

    with col_out:
        render_preview(st.session_state.get('parsed_structure'), False)

# ----------------------------
# 7. 渲染预览
# ----------------------------
def render_preview(data, is_v2):
    st.markdown("""
    <div style='display:flex; justify-content:space-between; align-items:flex-end; margin-bottom: 10px;'>
        <span style='color:var(--neon-cyan); font-family:"Noto Sans SC", sans-serif; font-weight: 700; letter-spacing:1px;'>[ 全息数据观测舱 ]</span>
        <span style='color:var(--text-muted); font-size: 0.85rem; font-family:"Chakra Petch", monospace;'>STATUS: SECURE</span>
    </div>
    """, unsafe_allow_html=True)
    
    if not data:
        st.markdown("""
        <div class='doc-preview-wrapper'>
            <div class='doc-preview-inner' style='display:flex; justify-content:center; align-items:center; height:950px;'>
                <div class='glitch-empty'>AWAITING<br>DATA<br><span style='font-size:1rem; font-family:"Noto Sans SC";'>等待数据注入</span></div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        return

    # Generate HTML content dynamically so it stays perfectly inside the styled container wrapper
    html_content = ""
    if is_v2:
        from smartdoc_ai.app.schemas import HeadingBlock, TableBlock, FormulaBlock, ImageBlock
        title = data.metadata.get('title', '未命名文档') if (data and data.metadata) else '未命名文档'
        html_content += f"<h1>{title}</h1>"
        for block in data.blocks:
            if isinstance(block, HeadingBlock): html_content += f"<h2>{block.content}</h2>"
            elif isinstance(block, TableBlock): 
                if block.rows and len(block.rows) > 0:
                    try:
                        # 确保 rows[0] 是列表且不为空
                        header = block.rows[0] if isinstance(block.rows[0], list) else [str(block.rows[0])]
                        data_rows = block.rows[1:] if len(block.rows) > 1 else []
                        df = pd.DataFrame(data_rows, columns=header)
                        html_content += df.to_html(index=False, classes="custom-table")
                    except Exception as table_err:
                        html_content += f"<div style='color:orange;'>[表格解析异常: {table_err}]</div>"
                else:
                    html_content += "<div style='color:gray;'>[空表格数据]</div>"
            elif isinstance(block, FormulaBlock): 
                html_content += f"<div style='text-align:center; margin:1rem 0; font-family:\"Chakra Petch\", monospace; font-size:1.1rem; color:var(--neon-purple);'>[MATH] {block.latex} [/MATH]</div>"
            elif isinstance(block, ImageBlock):
                import base64
                img_html = ""
                if block.url.startswith("http"):
                    img_html = f"<img src='{block.url}' style='width:100%; border-radius:8px; margin:1rem 0; border:1px solid #eee;' />"
                elif os.path.exists(block.url):
                    try:
                        with open(block.url, "rb") as f:
                            b64 = base64.b64encode(f.read()).decode()
                            img_html = f"<img src='data:image/jpeg;base64,{b64}' style='width:100%; border-radius:8px; margin:1rem 0;' />"
                    except: 
                        img_html = f"<div style='color:red;'>[图像读取失败]</div>"
                
                html_content += f"<div style='text-align:center; margin-bottom:1.5rem;'>{img_html}<br/><span style='font-size:0.85rem; color:var(--text-muted); font-style:italic;'>{block.caption or ''}</span></div>"
            else:
                html_content += f"<p>{block.content}</p>"

        # APPEND TRACEABILITY / SOURCE PACK
        if getattr(data, 'source_refs', None):
            html_content += "<hr style='border:1px dashed var(--neon-purple); margin-top:2.5rem; margin-bottom:1.5rem;'/>"
            html_content += "<h3 style='color:var(--neon-purple); font-family:\"Noto Sans SC\"; font-size:1.1rem;'>🌐 神经搜寻溯源 (TRACE LOGS)</h3>"
            for ref in data.source_refs:
                html_content += f"<div style='background:rgba(123, 44, 191, 0.05); padding:1rem; margin-bottom:1rem; border-left:4px solid var(--neon-purple); border-radius: 0 4px 4px 0;'>"
                html_content += f"<strong style='color:var(--text-dark);'>[目标切片]</strong> {ref.get('section', 'N/A')}<br/>"
                html_content += f"<p style='font-size:0.9rem; margin-top:0.5rem; color:var(--text-muted);'><strong>[提炼内容]</strong><br/>{ref.get('summary', 'N/A')}</p>"
                html_content += "</div>"
    else:
        for item in data:
            itype, content = item.get('type'), item.get('content')
            if itype == 'title': html_content += f"<h1>{content}</h1>"
            elif itype == 'heading': html_content += f"<h2>{content}</h2>"
            elif itype == 'table': 
                rows = item.get('rows', [])
                if rows and len(rows) > 0:
                    try:
                        header = rows[0] if isinstance(rows[0], list) else [str(rows[0])]
                        data_rows = rows[1:] if len(rows) > 1 else []
                        df = pd.DataFrame(data_rows, columns=header)
                        html_content += df.to_html(index=False, classes="custom-table")
                    except Exception as table_err:
                        html_content += f"<div style='color:orange;'>[表格解析异常: {table_err}]</div>"
                else:
                    html_content += "<div style='color:gray;'>[空表格数据]</div>"
            elif itype == 'formula': 
                html_content += f"<div style='text-align:center; margin:1rem 0; font-family:\"Chakra Petch\", monospace; font-size:1.1rem; color:var(--neon-purple);'>[MATH] {content} [/MATH]</div>"
            else: 
                html_content += f"<p>{content}</p>"

    # Render inside single wrapper with native CSS scroll
    st.markdown(f"""
    <div class='doc-preview-wrapper'>
        <div class='doc-preview-inner' style='max-height: 950px; min-height: 950px; overflow-y: auto;'>
            <div class='doc-preview-content'>
                {html_content}
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

# ----------------------------
# 8. 视图：设置
# ----------------------------
def view_settings():
    render_navigation()

    col1, col2 = st.columns([1, 1], gap="large")
    with col1:
        st.markdown("<div class='scifi-panel'>", unsafe_allow_html=True)
        st.markdown("<div class='section-title'>主逻辑脑配置 <span class='eng'>TEXT ENGINE UPLINK</span></div>", unsafe_allow_html=True)
        st.info("用于文章规划 (Planner)、撰写 (Writer)、排版 (Formatter) 和审校 (Critic)。推荐使用推理能力强的模型。")

        st.markdown("<p style='color:var(--text-dark); font-weight:700; margin:0 0 5px 0;'>API 授权密钥 / AUTH TOKEN</p>", unsafe_allow_html=True)
        k1 = st.text_input("k1", value=local_cfg.get("api_key", ""), type="password", label_visibility="collapsed")

        st.markdown("<p style='color:var(--text-dark); font-weight:700; margin:20px 0 5px 0;'>网关地址 / GATEWAY URL</p>", unsafe_allow_html=True)
        k2 = st.text_input("k2", value=local_cfg.get("base_url", "https://dashscope.aliyuncs.com/compatible-mode/v1"), label_visibility="collapsed")

        st.markdown("<p style='color:var(--text-dark); font-weight:700; margin:20px 0 5px 0;'>神经模型标识 / NEURAL MODEL ID</p>", unsafe_allow_html=True)
        k3 = st.text_input("k3", value=local_cfg.get("model_name", "qwen-plus"), label_visibility="collapsed")  
        st.markdown("</div>", unsafe_allow_html=True)

    with col2:
        st.markdown("<div class='scifi-panel'>", unsafe_allow_html=True)
        st.markdown("<div class='section-title'>视觉画师配置 <span class='eng'>VISION ENGINE UPLINK</span></div>", unsafe_allow_html=True)
        st.info("用于图像生成 (Painter)。支持的 API 格式：Gemini Flash Image, 智谱 CogView, 豆包文生图等。")

        st.markdown("<p style='color:var(--text-dark); font-weight:700; margin:0 0 5px 0;'>图片 API 授权密钥 / IMG AUTH TOKEN</p>", unsafe_allow_html=True)
        img_k1 = st.text_input("img_k1", value=local_cfg.get("img_api_key", ""), type="password", label_visibility="collapsed")

        st.markdown("<p style='color:var(--text-dark); font-weight:700; margin:20px 0 5px 0;'>图片网关地址 / IMG GATEWAY URL</p>", unsafe_allow_html=True)
        img_k2 = st.text_input("img_k2", value=local_cfg.get("img_base_url", "https://api.vectorengine.ai/v1beta/models/gemini-3.1-flash-image-preview:generateContent"), label_visibility="collapsed")

        st.markdown("<p style='color:var(--text-dark); font-weight:700; margin:20px 0 5px 0;'>图片模型标识 / IMG MODEL ID</p>", unsafe_allow_html=True)
        img_k3 = st.text_input("img_k3", value=local_cfg.get("img_model_name", "gemini-3.1-flash-image-preview"), label_visibility="collapsed")  
        st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("<div style='text-align: center; margin-top: 2rem;'>", unsafe_allow_html=True)
    c_btn1, c_btn2, c_btn3 = st.columns([1, 1, 1])
    with c_btn2:
        if st.button("⚙️ 覆写全维节点配置 // OVERRIDE CONFIG"):
            save_config(k1, k2, k3, img_k1, img_k2, img_k3)
            st.success("配置已同步至双核心记忆。 SYS.OP: ALL CONFIGS SAVED.")
            time.sleep(1)
            st.rerun()
    st.markdown("</div>", unsafe_allow_html=True)
# ----------------------------
# 9. 视图：视觉实验室 (图像生成)
# ----------------------------
def view_image_lab():
    render_navigation()

    col1, col2 = st.columns([1, 2.5], gap="large")
    with col1:
        st.markdown("<div class='section-title' style='margin-bottom:10px;'>图像生成 <span class='eng'>IMAGE GENERATION</span></div>", unsafe_allow_html=True)
        st.info("此实验室会使用您在【系统配置】中填写的 API KEY 和网关地址去测试图片生成。")

        test_prompt = st.text_area("图像提示词 (Prompt)", value="A futuristic cyberpunk city with neon lights and flying cars, high resolution, digital art.", height=150)

        if st.button("🧪 触发画图引擎 // TRIGGER ENGINE"):
            if not local_cfg.get("img_api_key"):
                st.error("缺失图片 API 密钥。")
            else:
                from smartdoc_ai.tools.image_tools import ImageGenerationTool
                with st.spinner("正在呼叫视觉神经中枢..."):
                    try:
                        img_cfg = {
                            "api_key": local_cfg.get("img_api_key"),
                            "base_url": local_cfg.get("img_base_url"),
                            "model_name": local_cfg.get("img_model_name")
                        }
                        tool = ImageGenerationTool(config=img_cfg)
                        result = tool.generate_image(test_prompt)
                        st.session_state['lab_img_result'] = result
                        st.success("图像请求处理完成。")
                    except Exception as e:
                        st.error(f"生成失败: {e}")

    with col2:
        st.markdown("<div class='section-title' style='margin-bottom:10px;'>生成结果 <span class='eng'>OUTPUT</span></div>", unsafe_allow_html=True)

        if 'lab_img_result' in st.session_state and st.session_state['lab_img_result']:
            img_src = st.session_state['lab_img_result']

            import base64
            render_src = img_src
            if os.path.exists(img_src) and not img_src.startswith("http") and not img_src.startswith("data:"):
                try:
                    with open(img_src, "rb") as f:
                        b64_data = base64.b64encode(f.read()).decode()
                        render_src = f"data:image/jpeg;base64,{b64_data}"
                except: pass

            # 使用单次 st.markdown 渲染完整容器，确保嵌套不失效
            full_html = f"""
            <div class='scifi-panel' style='text-align: center; width: 100%; box-sizing: border-box;'>
                <img src='{render_src}' style='max-width: 100%; border-radius: 8px; border: 1px solid var(--neon-cyan);' />
                <div style='margin-top:15px; word-break: break-all; font-size: 0.85rem; color: var(--text-muted); text-align: left; background: rgba(0,0,0,0.03); padding: 12px; border-radius: 4px; border-left: 3px solid var(--neon-cyan);'>
                    <strong style='color:var(--text-dark);'>[ 图像生成链路 ]</strong> <br/> 
                    <span style='opacity:0.8;'>{img_src}</span>
                </div>
            </div>
            """
            st.markdown(full_html, unsafe_allow_html=True)
        else:
            st.markdown("""
            <div class='scifi-panel' style='display:flex; justify-content:center; align-items:center; height:450px;'>
                <div class='glitch-empty' style='padding:0; font-size:1.5rem;'>WAITING FOR SIGNAL...</div>
            </div>
            """, unsafe_allow_html=True)


# ----------------------------
# 10. 视图：知识库管理
# ----------------------------
def view_knowledge_base():
    render_navigation()

    col1, col2 = st.columns([1, 1], gap="large")

    with col1:
        st.markdown("<div class='section-title' style='margin-bottom:10px;'>上传知识文档 <span class='eng'>INGEST DOCUMENTS</span></div>", unsafe_allow_html=True)
        st.info("将本地文档导入向量知识库，在【智能创作】中开启 RAG 后可用于增强生成质量。")

        uploaded_kb_file = st.file_uploader(
            "上传文档 (TXT/DOCX/PDF)",
            type=["txt", "docx", "pdf"],
            key="kb_uploader"
        )

        manual_text = st.text_area(
            "或直接粘贴文本内容",
            height=200,
            placeholder="在此粘贴需要存入知识库的文本内容...",
            key="kb_manual_text"
        )

        doc_source_name = st.text_input("文档来源标识 (可选)", placeholder="例如：公司政策手册2025", key="kb_source_name")

        if st.button("📥 写入知识库 // INGEST TO VECTOR DB"):
            from smartdoc_ai.knowledge.ingest import KnowledgeIngestor
            from smartdoc_ai.tools.ocr_tool import process_document_upload
            ingestor = KnowledgeIngestor()
            ingested = False

            if uploaded_kb_file is not None:
                with st.spinner("提取文本并写入向量库..."):
                    try:
                        extracted = process_document_upload(
                            uploaded_kb_file,
                            local_cfg.get("api_key", ""),
                            local_cfg.get("base_url", "")
                        )
                        meta = {"source": doc_source_name or uploaded_kb_file.name}
                        count = ingestor.ingest_text(extracted, metadata=meta)
                        st.success(f"文件【{uploaded_kb_file.name}】已成功写入知识库，共 {count} 个文本片段。")
                        ingested = True
                    except Exception as e:
                        st.error(f"写入失败: {e}")

            if manual_text.strip():
                with st.spinner("写入文本到向量库..."):
                    try:
                        meta = {"source": doc_source_name or "手动输入"}
                        count = ingestor.ingest_text(manual_text.strip(), metadata=meta)
                        st.success(f"文本内容已成功写入知识库，共 {count} 个文本片段。")
                        ingested = True
                    except Exception as e:
                        st.error(f"写入失败: {e}")

            if not ingested:
                st.warning("请上传文件或粘贴文本内容。")

        st.markdown("---")
        st.markdown("<div class='section-title' style='margin-bottom:8px;font-size:1rem;'>知识库状态 <span class='eng'>DB STATUS</span></div>", unsafe_allow_html=True)
        if st.button("🗄️ 查看知识库内容 // INSPECT DB"):
            from smartdoc_ai.integrations.vectorstore.store import vector_db
            with st.spinner("读取向量库..."):
                info = vector_db.get_collection_info()
            if "error" in info and info["error"]:
                st.error(f"读取失败: {info['error']}")
            else:
                st.success(f"共 {info['total']} 条文档片段")
                if info['metadata_fields']:
                    st.markdown(f"**元数据字段：** `{'`, `'.join(info['metadata_fields'])}`")
                else:
                    st.markdown("**元数据字段：** 暂无")
                if info['sample']:
                    st.markdown("**样例内容（最多5条）：**")
                    for item in info['sample']:
                        src = (item['metadata'] or {}).get('source', 'Unknown')
                        st.markdown(f"""
                        <div class='scifi-panel' style='padding:0.8rem; margin-bottom:0.6rem;'>
                            <div style='font-size:0.75rem; color:var(--text-muted);'>ID: {item['id']} &nbsp;|&nbsp; 来源: {src}</div>
                            <div style='font-size:0.9rem; color:var(--text-dark); margin-top:4px;'>{item['content']}...</div>
                        </div>
                        """, unsafe_allow_html=True)
                else:
                    st.info("知识库为空，请先上传文档。")

    with col2:
        st.markdown("<div class='section-title' style='margin-bottom:10px;'>知识库检索测试 <span class='eng'>RETRIEVAL TEST</span></div>", unsafe_allow_html=True)
        st.info("输入问题或主题，测试知识库的检索效果。")

        test_query = st.text_input("检索测试查询", placeholder="输入问题或关键词...", key="kb_test_query")

        if st.button("🔍 检索 + AI 回答 // RAG QUERY"):
            if not test_query.strip():
                st.warning("请输入检索内容。")
            else:
                from smartdoc_ai.knowledge.retriever import Retriever
                from openai import OpenAI
                with st.spinner("正在检索向量库并调用 LLM 生成回答..."):
                    try:
                        retriever = Retriever()
                        docs = retriever.retrieve(test_query.strip(), top_k=3)
                        if docs:
                            # 展示检索到的原始片段
                            st.markdown("**检索到的相关片段：**")
                            context_parts = []
                            for i, doc in enumerate(docs):
                                source = doc.metadata.get("source", "Unknown")
                                context_parts.append(f"[来源 {i+1} - {source}]:\n{doc.page_content}")
                                st.markdown(f"""
                                <div class='scifi-panel' style='padding:0.8rem; margin-bottom:0.6rem;'>
                                    <div style='font-size:0.75rem; color:var(--text-muted); margin-bottom:4px;'>来源 {i+1}: {source}</div>
                                    <div style='font-size:0.9rem; color:var(--text-dark);'>{doc.page_content}</div>
                                </div>
                                """, unsafe_allow_html=True)

                            # 调用 LLM 生成回答
                            api_key = local_cfg.get("api_key", "")
                            base_url = local_cfg.get("base_url", "")
                            model_name = local_cfg.get("model_name", "qwen-plus")
                            if api_key:
                                context_str = "\n\n".join(context_parts)
                                prompt = f"请根据以下知识库内容回答用户的问题。如果知识库内容不足以回答，请如实说明。\n\n知识库内容：\n{context_str}\n\n用户问题：{test_query.strip()}"
                                client = OpenAI(api_key=api_key, base_url=base_url or None)
                                resp = client.chat.completions.create(
                                    model=model_name,
                                    messages=[{"role": "user", "content": prompt}],
                                    temperature=0.5,
                                    max_tokens=1000
                                )
                                answer = resp.choices[0].message.content.strip()
                                st.markdown("**AI 回答：**")
                                st.markdown(f"""
                                <div class='scifi-panel' style='padding:1rem; border-left:3px solid var(--neon-cyan);'>
                                    <div style='font-size:0.95rem; color:var(--text-dark); white-space:pre-wrap;'>{answer}</div>
                                </div>
                                """, unsafe_allow_html=True)
                            else:
                                st.warning("未配置 API Key，无法调用 LLM 生成回答。请前往【系统设置】配置。")
                        else:
                            st.warning("知识库中暂无相关内容，请先上传文档。")
                    except Exception as e:
                        st.error(f"检索失败: {e}")


# ----------------------------
# 11. 启动
# ----------------------------
if st.session_state['page'] == 'home': view_home()
elif st.session_state['page'] == 'creation': view_creation()
elif st.session_state['page'] == 'parser': view_parser()
elif st.session_state['page'] == 'image_lab': view_image_lab()
elif st.session_state['page'] == 'knowledge_base': view_knowledge_base()
elif st.session_state['page'] == 'settings': view_settings()
