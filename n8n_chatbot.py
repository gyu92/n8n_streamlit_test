import streamlit as st
import requests
import uuid
import time

# 페이지 설정
st.set_page_config(
    page_title="N8N 챗봇",
    page_icon="💬",
    layout="wide"
)

# N8N 웹훅 URL
N8N_WEBHOOK_URL = "https://gyu92.app.n8n.cloud/webhook/0232a9b6-1cb4-409b-a415-f97d033bf51a"

# 세션 상태 초기화
if "messages" not in st.session_state:
    st.session_state.messages = []

if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())

# 제목
st.title("💬 N8N 챗봇")
st.markdown("---")

# 대화 기록 표시
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# 사용자 입력 처리
if prompt := st.chat_input("메시지를 입력하세요..."):
    # 사용자 메시지 추가
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)
    
    # 챗봇 응답 생성
    with st.chat_message("assistant"):
        try:
            # N8N 웹훅에 요청 전송
            params = {
                "chatInput": prompt,
                "sessionId": st.session_state.session_id
            }
            
            response = requests.get(
                N8N_WEBHOOK_URL,
                params=params,
                timeout=60
            )
            
            # 응답 처리
            if response.status_code == 200:
                response_data = response.json()
                assistant_response = response_data.get("output", "응답을 받을 수 없습니다.")
                
                # 스트리밍 형식으로 텍스트 출력
                def stream_text(text):
                    """텍스트를 단어 단위로 스트리밍하는 제너레이터"""
                    words = text.split(' ')
                    for i, word in enumerate(words):
                        if i == 0:
                            yield word
                        else:
                            yield ' ' + word
                        time.sleep(0.02)  # 각 단어 사이 약간의 지연
                
                # 스트리밍으로 표시
                st.write_stream(stream_text(assistant_response))
                
                # 대화 기록에 추가 (원본 텍스트 저장)
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": assistant_response
                })
            else:
                error_msg = f"오류가 발생했습니다. (상태 코드: {response.status_code})"
                st.error(error_msg)
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": error_msg
                })
                
        except requests.exceptions.RequestException as e:
            error_msg = f"요청 중 오류가 발생했습니다: {str(e)}"
            st.error(error_msg)
            st.session_state.messages.append({
                "role": "assistant",
                "content": error_msg
            })
        except Exception as e:
            error_msg = f"예상치 못한 오류가 발생했습니다: {str(e)}"
            st.error(error_msg)
            st.session_state.messages.append({
                "role": "assistant",
                "content": error_msg
            })

# 사이드바에 세션 정보 표시
with st.sidebar:
    st.header("세션 정보")
    st.write(f"**세션 ID:**")
    st.code(st.session_state.session_id, language=None)
    
    st.markdown("---")
    
    if st.button("🗑️ 대화 기록 지우기"):
        st.session_state.messages = []
        st.session_state.session_id = str(uuid.uuid4())
        st.rerun()
    
    st.markdown("---")
    st.caption("💡 새로운 세션을 시작하려면 '대화 기록 지우기' 버튼을 클릭하세요.")

