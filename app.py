from __future__ import annotations
import base64
from datetime import date
from pathlib import Path
import streamlit as st

from core.ai_client import ask_tutor, local_response
from core.file_processor import process_upload, MAX_FILE_MB, MAX_FILES_PER_MESSAGE
from core.graph_engine import graph_from_spec
from core.prompts import BOARDS, BOARD_SUBJECTS, LANGUAGES, ANSWER_STYLES, SAT_SECTIONS, SAT_DOMAINS

BASE_DIR = Path(__file__).resolve().parent
LOGO_PATH = BASE_DIR / "assets" / "tadabbur-logo-sidebar.png"
st.set_page_config(page_title="Tadabbur AI", page_icon=str(LOGO_PATH), layout="wide", initial_sidebar_state="expanded")

st.markdown('''<style>
.stApp,[data-testid="stBottom"]>div,[data-testid="stBottomBlockContainer"]{background:#050912}
.stApp{background:radial-gradient(ellipse at 60% 10%,#111c31 0%,#050912 65%)}
[data-testid="stHeader"]{background:transparent}
.block-container{max-width:900px;padding-top:3.5rem}
[data-testid="stSidebar"]{background:#0c121d;border-right:1px solid #222c3d}
[data-testid="stSidebar"] [data-testid="stImage"]{margin:-1rem auto 0}
[data-testid="stSidebar"] .stButton>button{justify-content:flex-start;background:transparent;border:0}
[data-testid="stSidebar"] .stButton>button:hover,.st-key-new_chat button{background:#1b2536!important}
[data-testid="stSidebar"] [data-testid="stExpander"] details{border:0}
.stButton>button{border-radius:11px;border:1px solid #263349;background:#0e1625;min-height:2.8rem}
.stButton>button:hover{border-color:#aebfd8;color:#fff}
[data-testid="stChatInput"]>div{border-radius:28px;background:#0f1726;border:1px solid #2b374b}
[data-testid="stChatMessage"]{background:#0d1523;border:1px solid #202c40;border-radius:16px;padding:1rem}
.hero{text-align:center;padding:5vh 0 1.5rem}
.hero h1{font-size:clamp(1.8rem,4vw,2.8rem);font-weight:600}
.hero p{color:#9aa8bc}
.typer{position:relative;height:2rem;font:1.05rem monospace;color:#c9d6ea}
.typer span{position:absolute;left:50%;transform:translateX(-50%);white-space:nowrap;overflow:hidden;width:0;opacity:0;border-right:2px solid #c9d6ea;animation:type 12s steps(32) infinite}
.typer span:nth-child(2){animation-delay:3s}.typer span:nth-child(3){animation-delay:6s}.typer span:nth-child(4){animation-delay:9s}
@keyframes type{0%{width:0;opacity:1}12%,22%{width:var(--w);opacity:1}24%{width:var(--w);opacity:0}100%{width:0;opacity:0}}
@media (prefers-reduced-motion:reduce){.typer span{animation:none}.typer span:first-child{opacity:1;width:auto;border:0}}
</style>''', unsafe_allow_html=True)

if "messages" not in st.session_state: st.session_state.messages=[]
if "daily_count" not in st.session_state: st.session_state.daily_count=0
if "usage_date" not in st.session_state: st.session_state.usage_date=str(date.today())
if st.session_state.usage_date != str(date.today()):
    st.session_state.daily_count=0; st.session_state.usage_date=str(date.today())

for key in ("chats", "bookmarks"):
    if key not in st.session_state: st.session_state[key]=[]

def archive_chat():
    msgs=st.session_state.messages
    if msgs and msgs not in st.session_state.chats:
        st.session_state.chats.insert(0, msgs)

def queue(prompt, label=None):
    st.session_state.pending_prompt=(prompt, label or prompt)

LIBRARY={
    "Mathematics":["Explain quadratic equations with a graph","Teach me differentiation from the beginning"],
    "Physics":["Explain Newton’s laws with real-life examples","How do I solve projectile motion questions?"],
    "Chemistry":["Explain ionic and covalent bonding","Teach me the mole concept"],
    "Biology":["Explain photosynthesis step by step","How does DNA replication work?"],
    "Computer Science":["Explain binary numbers","What is an algorithm? Show an example"],
}

with st.sidebar:
    logo=base64.b64encode(LOGO_PATH.read_bytes()).decode()
    st.markdown(f'<img alt="Tadabbur AI" src="data:image/png;base64,{logo}" style="display:block;width:190px;max-width:100%;margin:-1.5rem auto .5rem">', unsafe_allow_html=True)
    if st.button('New chat', key='new_chat', icon=':material/add_comment:', width='stretch'):
        archive_chat(); st.session_state.messages=[]; st.rerun()
    with st.expander('Chats', icon=':material/chat_bubble:'):
        if not st.session_state.chats: st.caption('Past chats from this visit appear here.')
        for i,chat in enumerate(st.session_state.chats):
            if st.button(chat[0]['content'][:34], key=f'chat_{i}', width='stretch'):
                archive_chat(); st.session_state.messages=chat; st.rerun()
    with st.expander('Library', icon=':material/menu_book:'):
        topic=st.selectbox('Topic area', list(LIBRARY))
        for i,item in enumerate(LIBRARY[topic]):
            st.button(item, key=f'lib_{topic}_{i}', on_click=queue, args=(item,), width='stretch')
    with st.expander('Bookmarks', icon=':material/bookmark:'):
        if not st.session_state.bookmarks: st.caption('Save an answer to find it here.')
        for i,saved in enumerate(st.session_state.bookmarks):
            with st.popover(saved.lstrip('#* ')[:30], width='stretch'):
                st.markdown(saved)
    with st.expander('Settings', icon=':material/settings:'):
        program=st.selectbox('Program',['Pakistan Boards','SAT'])
        if program=='Pakistan Boards':
            board=st.selectbox('Board',BOARDS); subject=st.selectbox('Subject',BOARD_SUBJECTS)
            level=st.selectbox('Class',['9th','10th','11th','12th']); domain=''
        else:
            board=st.selectbox('SAT section',SAT_SECTIONS); subject='SAT'
            level=st.selectbox('Preparation mode',['SAT Preparation','SAT Practice','SAT Concept Review'])
            domain=st.selectbox('SAT domain',SAT_DOMAINS)
        language=st.selectbox('Answer language',LANGUAGES)
        style=st.selectbox('Explanation style',ANSWER_STYLES)
        st.caption(f'AI requests this session: {st.session_state.daily_count}')
    st.caption('Created & developed by Muhammad Saad Ahmed')

if not st.session_state.messages:
    lines=['Learn maths today','Understand physics today','Explore chemistry today','Discover biology today']
    spans=''.join(f'<span style="--w:{len(t)}ch">{t}</span>' for t in lines)
    st.markdown(f'<div class="hero"><h1>What would you like to learn?</h1><div class="typer">{spans}</div><p>Ask a question, or attach a photo or PDF of it.</p></div>', unsafe_allow_html=True)
    cols=st.columns(3)
    for i,(name,icon) in enumerate(zip(LIBRARY.keys(), ['calculate','bolt','science','eco','computer'])):
        cols[i%3].button(name, icon=f':material/{icon}:', key=f'start_{i}', on_click=queue, args=(LIBRARY[name][0],), width='stretch')
    cols[2].button('SAT practice', icon=':material/school:', key='start_sat', on_click=queue, args=('Give me one SAT practice question and wait for my answer',), width='stretch')

for idx,msg in enumerate(st.session_state.messages):
    with st.chat_message(msg['role']):
        st.markdown(msg.get('display', msg['content']))
        for warning in msg.get('warnings', []): st.warning(warning)
        fig=graph_from_spec(msg.get('graph',{'kind':'none'}))
        if fig is not None: st.plotly_chart(fig,width='stretch',key=f'history_graph_{idx}')
        if msg['role']=='assistant' and not msg.get('local'):
            cols=st.columns(5)
            actions=[('Simpler','Explain this more simply'),('Example','Give me another example'),('Quiz me','Test my understanding with 3 short questions'),('Notes','Create quick revision notes')]
            for col,(label,action) in zip(cols,actions):
                col.button(label, key=f'learn_{idx}_{label}', on_click=queue, args=(f'{action}. Use this previous explanation as context:\n{msg["content"]}', action), width='stretch')
            if cols[4].button('Save', key=f'save_{idx}', icon=':material/bookmark_add:', width='stretch'):
                if msg['content'] not in st.session_state.bookmarks: st.session_state.bookmarks.append(msg['content'])
                st.rerun()

pending,pending_label=st.session_state.pop('pending_prompt',('',''))
prompt_data=st.chat_input('Message Tadabbur AI…',accept_file='multiple',file_type=['jpg','jpeg','png','webp','pdf'],max_upload_size=MAX_FILE_MB)
if prompt_data or pending:
    if prompt_data:
        question=(getattr(prompt_data,'text','') or '').strip(); uploaded=list(getattr(prompt_data,'files',[]) or [])
    else: question=pending; uploaded=[]
    if len(uploaded)>MAX_FILES_PER_MESSAGE: st.error(f'You can attach up to {MAX_FILES_PER_MESSAGE} files at a time.'); st.stop()
    if not question and not uploaded: st.stop()
    if not question: question='Please analyze the uploaded material and teach me the key concepts.'
    filenames=[f.name for f in uploaded]
    display=(pending_label or question)+('\n\n**Attachments:** '+', '.join(filenames) if filenames else '')
    st.session_state.messages.append({'role':'user','content':question,'display':display})
    with st.chat_message('user'): st.markdown(display)
    with st.chat_message('assistant'):
        answered=False
        try:
            warnings=[]
            local=local_response(question) if not uploaded else None
            if local: result={'answer':local,'graph':{'kind':'none'}}
            else:
                images=[]; pdf_text=[]
                for file in uploaded:
                    try:
                        img_list,extracted=process_upload(file); images.extend(img_list)
                        if extracted: pdf_text.append(f'--- {file.name} ---\n{extracted}')
                    except Exception as exc: warnings.append(f'{file.name}: {exc}')
                if uploaded and not images and not pdf_text: raise ValueError('No readable content was extracted from the uploaded files.')
                context={'program':program,'board':board,'subject':subject,'level':level,'language':language,'style':style,'domain':domain}
                with st.spinner('Thinking through your question…'):
                    result=ask_tutor(question,context,images,'\n\n'.join(pdf_text),filenames,st.session_state.messages[:-1])
                    st.session_state.daily_count+=1
            answer=str(result.get('answer','')).strip() or 'I could not produce an answer. Please try again.'
            graph=result.get('graph',{'kind':'none'})
            st.session_state.messages.append({'role':'assistant','content':answer,'graph':graph,'warnings':warnings,'local':bool(local)})
            answered=True
        except Exception as exc:
            st.error(str(exc))
            if 'GROQ_API_KEY is missing' in str(exc) or 'rejected the API key' in str(exc):
                st.info('Check GROQ_API_KEY in your local .env file or Streamlit Cloud → App settings → Secrets.')
            elif 'Groq limit reached' in str(exc):
                st.info('This is a provider usage limit, not a Python installation or theme problem. Check your Groq Console → Limits for the exact reset time.')
    if answered: st.rerun()
