from flask import Flask, render_template, request, redirect, session
from datetime import datetime
import json
import os

app = Flask(__name__)
app.secret_key = 'secret123'

DATA_FILE = 'notices.json'
USER_DATA_FILE = 'users.json'

# 🔹 사용자 데이터 불러오기
def load_users():
    if os.path.exists(USER_DATA_FILE):
        with open(USER_DATA_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    # 파일이 없으면 기본 계정 생성 후 저장
    default_users = {
        "student1": "1234",
        "admin": "admin"
    }
    with open(USER_DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(default_users, f, ensure_ascii=False, indent=4)
    return default_users

# 🔹 사용자 데이터 저장
def save_users():
    with open(USER_DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(users, f, ensure_ascii=False, indent=4)

# 🔹 공지 데이터 불러오기
def load_notices():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return []

# 🔹 공지 데이터 저장
def save_notices():
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(notices, f, ensure_ascii=False, indent=4)

# 초기 로드
users = load_users()
notices = load_notices()


# 로그인
@app.route('/', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        id = request.form['id']
        pw = request.form['pw']

        if id in users and users[id] == pw:
            session['user'] = id
            return redirect('/notice')
        else:
            return "<script>alert('로그인 실패: 아이디나 비밀번호를 확인해주세요.'); history.back();</script>"

    return render_template('login.html')


# 공지 목록
@app.route('/notice', methods=['GET', 'POST'])
def notice():
    if 'user' not in session:
        return redirect('/')

    # 작성
    if request.method == 'POST':
        if session.get('user') != 'admin':
            return "권한 없음"

        dt = request.form['datetime']
        title = request.form['title']
        content = request.form['content']

        notices.append({
            "datetime": dt,
            "title": title,
            "content": content
        })

        save_notices()  # ⭐ 저장
        return redirect('/notice')

    # 필터 + 최신순
    now = datetime.now()
    visible_notices = []

    for n in notices:
        notice_time = datetime.strptime(n["datetime"], "%Y-%m-%dT%H:%M")
        if notice_time <= now:
            visible_notices.append(n)

    visible_notices.reverse()

    return render_template('noti.html', notices=visible_notices, user=session['user'])


# 상세
@app.route('/notice/<int:index>')
def detail(index):
    if 'user' not in session:
        return redirect('/')

    now = datetime.now()
    visible_notices = []

    for n in notices:
        notice_time = datetime.strptime(n["datetime"], "%Y-%m-%dT%H:%M")
        if notice_time <= now:
            visible_notices.append(n)

    visible_notices.reverse()

    if 0 <= index < len(visible_notices):
        return render_template('detail.html', notice=visible_notices[index])

    return "존재하지 않음"


# 삭제
@app.route('/delete/<int:index>')
def delete(index):
    if 'user' not in session:
        return redirect('/')

    if session.get('user') != 'admin':
        return "권한 없음"

    now = datetime.now()
    visible_notices = []

    for n in notices:
        notice_time = datetime.strptime(n["datetime"], "%Y-%m-%dT%H:%M")
        if notice_time <= now:
            visible_notices.append(n)

    visible_notices.reverse()

    if 0 <= index < len(visible_notices):
        target = visible_notices[index]
        notices.remove(target)
        save_notices()  # ⭐ 저장

    return redirect('/notice')


# 수정
@app.route('/edit/<int:index>', methods=['GET', 'POST'])
def edit(index):
    if 'user' not in session:
        return redirect('/')

    if session.get('user') != 'admin':
        return "권한 없음"

    now = datetime.now()
    visible_notices = []

    for n in notices:
        notice_time = datetime.strptime(n["datetime"], "%Y-%m-%dT%H:%M")
        if notice_time <= now:
            visible_notices.append(n)

    visible_notices.reverse()

    if 0 <= index < len(visible_notices):
        notice = visible_notices[index]

        if request.method == 'POST':
            notice['title'] = request.form['title']
            notice['content'] = request.form['content']
            save_notices()  # ⭐ 저장
            return redirect('/notice')

        return render_template('edit.html', notice=notice)

    return "존재하지 않음"


# 마이페이지 (비밀번호 변경)
@app.route('/mypage', methods=['GET', 'POST'])
def mypage():
    if 'user' not in session:
        return redirect('/')

    user_id = session['user']

    if request.method == 'POST':
        current_pw = request.form['current_pw']
        new_pw = request.form['new_pw']
        confirm_pw = request.form['confirm_pw']

        # 1. 현재 비밀번호 확인
        if users[user_id] != current_pw:
            return "<script>alert('현재 비밀번호가 틀렸습니다.'); history.back();</script>"
        
        # 2. 새 비밀번호 일치 확인
        if new_pw != confirm_pw:
            return "<script>alert('새 비밀번호가 일치하지 않습니다.'); history.back();</script>"
        
        # 3. 비밀번호 변경 및 저장
        users[user_id] = new_pw
        save_users()
        return "<script>alert('비밀번호가 성공적으로 변경되었습니다.'); location.href='/notice';</script>"

    return render_template('mypage.html', user=user_id)


# 로그아웃
@app.route('/logout')
def logout():
    session.pop('user', None)
    return redirect('/')


if __name__ == '__main__':
    app.run(debug=True, use_reloader=False)