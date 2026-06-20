import json
import os
from datetime import datetime, date
import uuid
import streamlit as st

# 할일 데이터 파일 경로
TODO_FILE = "todos.json"

def load_todos():
    """
    JSON 파일에서 할일 목록을 불러오는 함수
    
    Returns:
        list: 할일 목록 (파일이 없거나 오류 시 빈 리스트)
    """
    try:
        if os.path.exists(TODO_FILE):
            with open(TODO_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        return []
    except (json.JSONDecodeError, IOError) as e:
        st.error(f"파일 읽기 오류: {e}")
        return []

def save_todos(todos):
    """
    할일 목록을 JSON 파일에 저장하는 함수
    
    Args:
        todos (list): 저장할 할일 목록
    
    Returns:
        bool: 저장 성공 여부
    """
    try:
        with open(TODO_FILE, 'w', encoding='utf-8') as f:
            json.dump(todos, f, ensure_ascii=False, indent=2)
        return True
    except IOError as e:
        st.error(f"파일 저장 오류: {e}")
        return False

def get_next_id(todos):
    """
    다음 할일 ID를 생성하는 함수
    
    Args:
        todos (list): 기존 할일 목록
    
    Returns:
        int: 다음 할일 ID
    """
    if not todos:
        return 1
    return max(todo['id'] for todo in todos) + 1

def validate_date(date_str):
    """
    날짜 문자열의 유효성을 검증하는 함수
    
    Args:
        date_str (str): 날짜 문자열 (YYYY-MM-DD 형식)
    
    Returns:
        bool: 유효한 날짜인지 여부
    """
    try:
        datetime.strptime(date_str, '%Y-%m-%d')
        return True
    except ValueError:
        return False

def validate_priority(priority_str):
    """
    우선순위의 유효성을 검증하는 함수
    
    Args:
        priority_str (str): 우선순위 문자열
    
    Returns:
        tuple: (유효성, 우선순위 값)
    """
    try:
        priority = int(priority_str)
        if 1 <= priority <= 5:
            return True, priority
        return False, None
    except ValueError:
        return False, None

def get_priority_emoji(priority):
    """
    우선순위에 따른 이모지 반환
    
    Args:
        priority (int): 우선순위 (1-5)
    
    Returns:
        str: 우선순위 이모지
    """
    emojis = {1: "🔴", 2: "🟠", 3: "🟡", 4: "🟢", 5: "🔵"}
    return emojis.get(priority, "⚪")

def format_date(date_str):
    """
    날짜 문자열을 읽기 쉬운 형식으로 포맷팅
    
    Args:
        date_str (str): 날짜 문자열
    
    Returns:
        str: 포맷된 날짜 문자열
    """
    if not date_str:
        return ""
    
    try:
        dt = datetime.fromisoformat(date_str.replace('Z', '+00:00'))
        return dt.strftime('%Y-%m-%d %H:%M')
    except:
        return date_str

def add_todo_ui(todos):
    """
    새로운 할일을 추가하는 UI
    """
    st.subheader("➕ 새 할일 추가")
    
    col1, col2 = st.columns([3, 1])
    with col1:
        text = st.text_input("할일 내용", key="new_todo_text", placeholder="할일을 입력하세요...")
    
    col1, col2 = st.columns(2)
    with col1:
        due_date = st.date_input("마감일 (선택사항)", value=None, key="new_todo_due")
        due = due_date.strftime('%Y-%m-%d') if due_date else None
    
    with col2:
        priority = st.select_slider("우선순위", options=[1, 2, 3, 4, 5], value=3, key="new_todo_priority")
        st.caption(f"{get_priority_emoji(priority)} {['매우 낮음', '낮음', '중간', '높음', '매우 높음'][priority-1]}")
    
    if st.button("✅ 할일 추가", key="add_todo_btn"):
        if not text.strip():
            st.error("❌ 할일 내용을 입력해야 합니다.")
        else:
            new_todo = {
                'id': get_next_id(todos),
                'text': text,
                'created_at': datetime.now().isoformat(),
                'due': due,
                'priority': priority,
                'done': False,
                'done_at': None
            }
            
            todos.append(new_todo)
            
            if save_todos(todos):
                st.success(f"✅ 할일이 추가되었습니다! (ID: {new_todo['id']}) {get_priority_emoji(priority)}")
                st.session_state.todos = todos
                st.rerun()
            else:
                st.error("❌ 할일 저장에 실패했습니다.")

def list_todos_ui(todos):
    """
    할일 목록을 표시하는 UI
    """
    st.subheader("📝 할일 조회")
    
    if not todos:
        st.info("📝 등록된 할일이 없습니다.")
        return
    
    # 필터 옵션
    filter_option = st.radio(
        "필터 옵션",
        options=["전체 할일", "미완료 할일", "완료된 할일"],
        horizontal=True
    )
    
    # 필터링
    if filter_option == "전체 할일":
        filtered_todos = todos
    elif filter_option == "미완료 할일":
        filtered_todos = [todo for todo in todos if not todo['done']]
    else:
        filtered_todos = [todo for todo in todos if todo['done']]
    
    if not filtered_todos:
        st.info(f"📝 {filter_option}이 없습니다.")
        return
    
    # 우선순위와 마감일 순으로 정렬
    filtered_todos.sort(key=lambda x: (x['done'], -x['priority'], x['due'] or '9999-12-31'))
    
    st.write(f"**{filter_option} ({len(filtered_todos)}개)**")
    
    for todo in filtered_todos:
        with st.container(border=True):
            col1, col2, col3 = st.columns([1, 3, 1])
            
            with col1:
                status = "✅" if todo['done'] else "⭕"
                st.write(f"# {status} [{todo['id']:2d}]")
            
            with col2:
                st.write(f"### {todo['text']}")
                
                # 상세 정보
                details = []
                priority_emoji = get_priority_emoji(todo['priority'])
                details.append(f"**우선순위:** {priority_emoji} {todo['priority']}")
                
                if todo['due']:
                    details.append(f"**마감일:** 📅 {todo['due']}")
                
                details.append(f"**생성:** 📝 {format_date(todo['created_at'])}")
                
                if todo['done'] and todo['done_at']:
                    details.append(f"**완료:** ✅ {format_date(todo['done_at'])}")
                
                st.caption(" | ".join(details))
            
            with col3:
                col_edit, col_del = st.columns(2)
                with col_edit:
                    if not todo['done']:
                        if st.button("완료", key=f"complete_{todo['id']}", use_container_width=True):
                            complete_todo_action(todos, todo['id'])
                with col_del:
                    if st.button("삭제", key=f"delete_{todo['id']}", use_container_width=True):
                        st.session_state[f"confirm_delete_{todo['id']}"] = True
                
                if st.session_state.get(f"confirm_delete_{todo['id']}", False):
                    col_yes, col_no = st.columns(2)
                    with col_yes:
                        if st.button(f"삭제 확인", key=f"confirm_yes_{todo['id']}", use_container_width=True):
                            delete_todo_action(todos, todo['id'])
                    with col_no:
                        if st.button(f"취소", key=f"confirm_no_{todo['id']}", use_container_width=True):
                            st.session_state[f"confirm_delete_{todo['id']}"] = False
                            st.rerun()

def complete_todo_action(todos, todo_id):
    """
    할일을 완료 처리하는 액션 함수
    """
    for todo in todos:
        if todo['id'] == todo_id:
            if todo['done']:
                st.error("❌ 이미 완료된 할일입니다.")
                return
            
            # 완료 처리
            todo['done'] = True
            todo['done_at'] = datetime.now().isoformat()
            
            if save_todos(todos):
                st.success(f"✅ 할일 '{todo['text']}'이(가) 완료되었습니다!")
                st.session_state.todos = todos
                st.rerun()
            else:
                st.error("❌ 할일 저장에 실패했습니다.")
            return
    
    st.error("❌ 해당 번호의 할일을 찾을 수 없습니다.")

def delete_todo_action(todos, todo_id):
    """
    할일을 삭제하는 액션 함수
    """
    for i, todo in enumerate(todos):
        if todo['id'] == todo_id:
            deleted_todo = todos.pop(i)
            
            if save_todos(todos):
                st.success(f"🗑️  할일 '{deleted_todo['text']}'이(가) 삭제되었습니다.")
                st.session_state.todos = todos
                st.session_state[f"confirm_delete_{todo_id}"] = False
                st.rerun()
            else:
                st.error("❌ 할일 저장에 실패했습니다.")
                todos.insert(i, deleted_todo)  # 원복
            return
    
    st.error("❌ 해당 번호의 할일을 찾을 수 없습니다.")

def clear_done_todos_ui(todos):
    """
    완료된 할일을 일괄 삭제하는 UI
    """
    st.subheader("🧹 완료된 할일 정리")
    
    done_todos = [todo for todo in todos if todo['done']]
    
    if not done_todos:
        st.info("📝 완료된 할일이 없습니다.")
        return
    
    st.write(f"**완료된 할일 ({len(done_todos)}개)**")
    
    for todo in done_todos:
        st.write(f"✅ [{todo['id']:2d}] {todo['text']}")
    
    col1, col2 = st.columns(2)
    with col1:
        if st.button("🗑️  모두 삭제", key="clear_done_btn", use_container_width=True):
            st.session_state.confirm_clear_done = True
    
    with col2:
        if st.session_state.get("confirm_clear_done", False):
            if st.button("🗑️  삭제 확인", key="confirm_clear_done_btn", use_container_width=True):
                remaining_todos = [todo for todo in todos if not todo['done']]
                
                if save_todos(remaining_todos):
                    st.success(f"🗑️  완료된 할일 {len(done_todos)}개가 삭제되었습니다.")
                    st.session_state.todos = remaining_todos
                    st.session_state.confirm_clear_done = False
                    st.rerun()
                else:
                    st.error("❌ 할일 저장에 실패했습니다.")
            
            if st.button("취소", key="cancel_clear_done_btn", use_container_width=True):
                st.session_state.confirm_clear_done = False
                st.rerun()

def main():
    """
    메인 Streamlit 앱: To-Do Manager 웹 인터페이스
    """
    # 페이지 설정
    st.set_page_config(
        page_title="📋 To-Do Manager",
        page_icon="📋",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    # CSS 스타일링
    st.markdown("""
    <style>
    .main {
        padding: 2rem;
    }
    </style>
    """, unsafe_allow_html=True)
    
    # 세션 상태 초기화
    if 'todos' not in st.session_state:
        st.session_state.todos = load_todos()
    
    # 헤더
    st.title("🎉 To-Do Manager에 오신 것을 환영합니다!")
    
    # 통계
    total_todos = len(st.session_state.todos)
    incomplete_todos = len([t for t in st.session_state.todos if not t['done']])
    complete_todos = len([t for t in st.session_state.todos if t['done']])
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("전체 할일", total_todos)
    with col2:
        st.metric("미완료", incomplete_todos)
    with col3:
        st.metric("완료됨", complete_todos)
    
    st.divider()
    
    # 사이드바 네비게이션
    with st.sidebar:
        st.header("📋 메뉴")
        menu = st.radio(
            "선택하세요:",
            options=["➕ 할일 추가", "📝 할일 조회", "🧹 완료된 할일 정리", "ℹ️  정보"],
            label_visibility="collapsed"
        )
    
    # 메뉴별 페이지 표시
    if menu == "➕ 할일 추가":
        add_todo_ui(st.session_state.todos)
    
    elif menu == "📝 할일 조회":
        list_todos_ui(st.session_state.todos)
    
    elif menu == "🧹 완료된 할일 정리":
        clear_done_todos_ui(st.session_state.todos)
    
    elif menu == "ℹ️  정보":
        st.subheader("ℹ️  To-Do Manager 정보")
        st.write("""
        **To-Do Manager**는 할일을 효율적으로 관리하는 웹 애플리케이션입니다.
        
        **주요 기능:**
        - ✅ 할일 추가, 조회, 완료, 삭제
        - 📅 마감일 설정
        - ⭐ 우선순위 관리 (1~5단계)
        - 🗑️  완료된 할일 일괄 삭제
        - 💾 자동 저장
        
        **사용 방법:**
        1. 좌측 사이드바에서 메뉴를 선택하세요
        2. 할일을 추가하고 관리하세요
        3. 모든 변경사항은 자동으로 저장됩니다
        """)

if __name__ == "__main__":
    main()