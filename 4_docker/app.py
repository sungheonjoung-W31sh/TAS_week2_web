from flask import Flask, render_template, request, session, redirect
import pymysql
import os

app = Flask(__name__)
app.secret_key = "my-secret-key-1234"

@app.route('/')
def login_home():
    return render_template("login.html")

@app.route("/login", methods=["POST"])
def login():
    input_id = request.form.get("id")
    input_pw = request.form.get("pw")
    conn = pymysql.connect(
        host=os.environ.get('DB_HOST', 'localhost'),
        user=os.environ.get('DB_USER', 'root'),
        password=os.environ.get('DB_PASSWORD', '1111'),
        db=os.environ.get('DB_NAME', 'testdb')
    )
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE name=%s AND password=%s", (input_id, input_pw))
    result = cursor.fetchone()
    conn.close()

    if result:
        session['username'] = input_id
        return redirect('/home')   # 로그인 성공하면 /home으로 이동
    else:
        return "<script>alert('ID 혹은 PW가 일치하지 않습니다'); location.href='/';</script>"

@app.route("/logout")
def logout():
    session.clear()   # 세션 비우기
    return redirect('/')

@app.route("/home", methods=["GET", "POST"])
def home():
    if 'username' not in session:
        return "<script>alert('로그인이 필요합니다.'); location.href='/';</script>"

    username = session['username']

    conn = pymysql.connect(
        host=os.environ.get('DB_HOST', 'localhost'),
        user=os.environ.get('DB_USER', 'root'),
        password=os.environ.get('DB_PASSWORD', '1111'),
        db=os.environ.get('DB_NAME', 'testdb')
    )
    cursor = conn.cursor()
    cursor.execute("SELECT id, title, writer FROM posts ORDER BY id DESC")
    posts = cursor.fetchall()
    conn.close()

    return render_template("home.html", username=username, posts=posts)

@app.route("/sign_up", methods=["GET", "POST"])
def sign_up():
    if request.method == "POST":
        new_id = request.form.get("id")
        new_pw = request.form.get("pw")
        new_pw_check = request.form.get("pw_check")

        if new_pw == new_pw_check:
            conn = pymysql.connect(
                host=os.environ.get('DB_HOST', 'localhost'),
                user=os.environ.get('DB_USER', 'root'),
                password=os.environ.get('DB_PASSWORD', '1111'),
                db=os.environ.get('DB_NAME', 'testdb')
            )
            cursor = conn.cursor()
            cursor.execute("INSERT INTO users (name, password) VALUES (%s, %s)", (new_id, new_pw))
            conn.commit()
            conn.close()
            return "<script>alert('회원가입 완료!'); location.href='/';</script>"
        else:
            return "<script>alert('비밀번호가 일치하지 않습니다.'); location.href='/sign_up';</script>"

    return render_template("sign_up.html")

@app.route("/change_info", methods=["GET", "POST"])
def change_info():
    if 'username' not in session:
        return "<script>alert('로그인이 필요합니다.'); location.href='/';</script>"

    username = session['username']  

    if request.method == "POST":
        change_pw = request.form.get("pw")
        change_pw_check = request.form.get("pw_check")
        if change_pw == change_pw_check:
            conn = pymysql.connect(
                host=os.environ.get('DB_HOST', 'localhost'),
                user=os.environ.get('DB_USER', 'root'),
                password=os.environ.get('DB_PASSWORD', '1111'),
                db=os.environ.get('DB_NAME', 'testdb')
            )
            cursor = conn.cursor()
            cursor.execute("UPDATE users SET password=%s WHERE name=%s", (change_pw, username))
            conn.commit()
            conn.close()
            return "<script>alert('수정 완료!'); location.href='/';</script>"
        else:
            return "<script>alert('비밀번호가 일치하지 않습니다.'); location.href='/change_info';</script>"

    return render_template("change_info.html", username=username)

@app.route("/delete", methods=["POST"])
def delete():
    username = session['username']
    
    conn = pymysql.connect(
                host=os.environ.get('DB_HOST', 'localhost'),
                user=os.environ.get('DB_USER', 'root'),
                password=os.environ.get('DB_PASSWORD', '1111'),
                db=os.environ.get('DB_NAME', 'testdb')
            )
    cursor = conn.cursor()
    cursor.execute("DELETE FROM users WHERE name=%s", (username,))
    conn.commit()
    conn.close()
    
    session.clear()
    return "<script>alert('회원 탈퇴가 완료되었습니다.'); location.href='/';</script>"

@app.route("/post/<int:post_id>")
def post_detail(post_id):
    if 'username' not in session:
        return "<script>alert('로그인이 필요합니다.'); location.href='/';</script>"
    
    username = session['username']
    
    conn = pymysql.connect(
        host=os.environ.get('DB_HOST', 'localhost'),
        user=os.environ.get('DB_USER', 'root'),
        password=os.environ.get('DB_PASSWORD', '1111'),
        db=os.environ.get('DB_NAME', 'testdb')
    )
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM posts WHERE id=%s", (post_id,))
    post = cursor.fetchone()
    conn.close()

    return render_template("post.html", post=post, username=username)

@app.route("/create_post", methods=["GET", "POST"])
def create_post():
    if 'username' not in session:
        return "<script>alert('로그인이 필요합니다.'); location.href='/';</script>"
        
    username = session['username']
        
    if request.method == "POST":
        title = request.form.get("title")
        content = request.form.get("content")
        username = session['username']

        conn = pymysql.connect(
            host=os.environ.get('DB_HOST', 'localhost'),
            user=os.environ.get('DB_USER', 'root'),
            password=os.environ.get('DB_PASSWORD', '1111'),
            db=os.environ.get('DB_NAME', 'testdb')
        )
        cursor = conn.cursor()
        cursor.execute("INSERT INTO posts (title, content, writer) VALUES (%s, %s, %s)", (title, content, username))
        conn.commit()
        conn.close()

        return "<script>alert('글 등록 완료!'); location.href='/home';</script>"

    return render_template("create_post.html", username=username)
    
@app.route("/manage", methods=["GET", "POST"])
def manage():
    if session.get('username') != "admin":
        return "<script>alert('관리자만 접근 가능합니다.'); location.href='/home';</script>"
    
    username = session['username']
    
    conn = pymysql.connect(
        host=os.environ.get('DB_HOST', 'localhost'),
        user=os.environ.get('DB_USER', 'root'),
        password=os.environ.get('DB_PASSWORD', '1111'),
        db=os.environ.get('DB_NAME', 'testdb')
    )
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM posts ORDER BY id DESC")
    posts = cursor.fetchall()
    conn.close()

    return render_template("manage.html", posts=posts, username=session.get('username'))


@app.route("/delete_post/<int:post_id>")
def delete_post(post_id):
    if session.get('username') != "admin":
        return "<script>alert('관리자만 접근 가능합니다.'); location.href='/home';</script>"

    conn = pymysql.connect(
        host=os.environ.get('DB_HOST', 'localhost'),
        user=os.environ.get('DB_USER', 'root'),
        password=os.environ.get('DB_PASSWORD', '1111'),
        db=os.environ.get('DB_NAME', 'testdb')
    )
    cursor = conn.cursor()
    cursor.execute("DELETE FROM posts WHERE id=%s", (post_id,))
    conn.commit()
    conn.close()

    return "<script>alert('삭제 완료!'); location.href='/manage';</script>"

@app.route("/edit_post/<int:post_id>", methods=["GET", "POST"])
def edit_post(post_id):
    if session.get('username') != "admin":
        return "<script>alert('관리자만 접근 가능합니다.'); location.href='/home';</script>"
    
    username = session['username']
    
    conn = pymysql.connect(
        host=os.environ.get('DB_HOST', 'localhost'),
        user=os.environ.get('DB_USER', 'root'),
        password=os.environ.get('DB_PASSWORD', '1111'),
        db=os.environ.get('DB_NAME', 'testdb')
    )
    cursor = conn.cursor()

    if request.method == "POST":
        # 수정 처리
        title = request.form.get("title")
        content = request.form.get("content")
        cursor.execute("UPDATE posts SET title=%s, content=%s WHERE id=%s", (title, content, post_id))
        conn.commit()
        conn.close()
        return "<script>alert('수정 완료!'); location.href='/manage';</script>"
    
    # GET일 때: 기존 글 조회해서 수정 폼에 채워 보여주기
    cursor.execute("SELECT * FROM posts WHERE id=%s", (post_id,))
    post = cursor.fetchone()
    conn.close()
    return render_template("edit_post.html", post=post, username=username)
 
if __name__ == "__main__":
    app.run(host='0.0.0.0', port=5000, debug=True)