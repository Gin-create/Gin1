from flask import Flask, render_template, request, redirect, url_for, session, jsonify
import sqlite3
import hashlib
import datetime
import sys
import os

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# 导入百度爬虫模块
from baidu_spider import baidu_search

app = Flask(__name__)
app.secret_key = 'your_secret_key_here'  # 用于session加密

# 数据库连接函数
def get_db_connection():
    conn = sqlite3.connect('data/liaowang.db')
    conn.row_factory = sqlite3.Row
    return conn

# 登录页面
@app.route('/')
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        # 对密码进行MD5加密
        hashed_password = hashlib.md5(password.encode()).hexdigest()
        
        # 连接数据库
        conn = get_db_connection()
        user = conn.execute('SELECT * FROM users WHERE username = ? AND password = ?', 
                          (username, hashed_password)).fetchone()
        conn.close()
        
        if user:
            # 将用户信息存入session
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['role'] = user['role']
            return redirect(url_for('dashboard'))
        else:
            return render_template('login.html', error='用户名或密码错误')
    
    return render_template('login.html')

# 注销功能
@app.route('/logout')
def logout():
    session.pop('user_id', None)
    session.pop('username', None)
    session.pop('role', None)
    return redirect(url_for('login'))

# 后台主页
@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    return render_template('dashboard.html', username=session['username'])

# 百度爬虫API
@app.route('/api/crawl', methods=['POST'])
def crawl():
    if 'user_id' not in session:
        return jsonify({'error': '未登录'}), 401
    
    keyword = request.json.get('keyword', '')
    if not keyword:
        return jsonify({'error': '请提供搜索关键词'}), 400
    
    try:
        # 调用百度爬虫
        results = baidu_search(keyword)
        if results:
            return jsonify({'success': True, 'data': results, 'keyword': keyword})
        else:
            return jsonify({'error': '爬虫获取数据失败'}), 500
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# 保存数据到数据库API
@app.route('/api/save_data', methods=['POST'])
def save_data():
    if 'user_id' not in session:
        return jsonify({'error': '未登录'}), 401
    
    data = request.json.get('data', [])
    if not data:
        return jsonify({'error': '请提供要保存的数据'}), 400
    
    conn = get_db_connection()
    try:
        for item in data:
            conn.execute(
                'INSERT INTO data_repository (keyword, content, source) VALUES (?, ?, ?)',
                (item['keyword'], item['content'], item.get('source', 'baidu'))
            )
        conn.commit()
        return jsonify({'success': True, 'message': '数据保存成功'})
    except Exception as e:
        conn.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        conn.close()

# 获取数据仓库API
@app.route('/api/data_repository', methods=['GET'])
def get_data_repository():
    if 'user_id' not in session:
        return jsonify({'error': '未登录'}), 401
    
    keyword = request.args.get('keyword', '')
    date = request.args.get('date', '')
    
    conn = get_db_connection()
    query = 'SELECT * FROM data_repository WHERE 1=1'
    params = []
    
    if keyword:
        query += ' AND keyword LIKE ?'
        params.append(f'%{keyword}%')
    
    if date:
        query += ' AND DATE(created_at) = ?'
        params.append(date)
    
    query += ' ORDER BY created_at DESC'
    
    data = conn.execute(query, params).fetchall()
    conn.close()
    
    # 转换为JSON格式
    result = []
    for item in data:
        result.append({
            'id': item['id'],
            'keyword': item['keyword'],
            'content': item['content'],
            'source': item['source'],
            'created_at': item['created_at'],
            'status': item['status']
        })
    
    return jsonify({'success': True, 'data': result})

# 获取单条数据API
@app.route('/api/data_repository/<int:id>', methods=['GET'])
def get_single_data(id):
    if 'user_id' not in session:
        return jsonify({'error': '未登录'}), 401
    
    conn = get_db_connection()
    data = conn.execute('SELECT * FROM data_repository WHERE id = ?', (id,)).fetchone()
    conn.close()
    
    if data:
        return jsonify({'success': True, 'data': {
            'id': data['id'],
            'keyword': data['keyword'],
            'content': data['content'],
            'source': data['source'],
            'created_at': data['created_at'],
            'status': data['status']
        }})
    else:
        return jsonify({'error': '数据不存在'}), 404

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)