from flask import Flask, request, redirect, jsonify, render_template, make_response
from flask_cors import CORS
from models import db, ShortLink
from utils import generate_short_code, create_response

# 初始化Flask应用
app = Flask(__name__)
CORS(app)  # 允许跨域请求

# 配置数据库
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///shortlink.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# 初始化数据库
db.init_app(app)

# 全局变量，用于存储登录状态
logged_in = False

# 初始化数据库表
with app.app_context():
    db.create_all()

# 首页：短链接生成
@app.route('/api/generate', methods=['POST'])
def generate():
    data = request.get_json()
    original_url = data.get('url')
    
    if not original_url:
        return jsonify(create_response(code=1, msg="请输入长链接"))
    
    # 检查是否已存在相同的长链接
    existing_link = ShortLink.query.filter_by(original_url=original_url, is_active=True).first()
    if existing_link:
        return jsonify(create_response(data={"short_code": existing_link.short_code}))
    
    # 生成新的短码
    while True:
        short_code = generate_short_code()
        # 检查短码是否已存在
        if not ShortLink.query.filter_by(short_code=short_code).first():
            break
    
    # 创建新的短链接记录
    new_link = ShortLink(
        original_url=original_url,
        short_code=short_code
    )
    
    db.session.add(new_link)
    db.session.commit()
    
    return jsonify(create_response(data={"short_code": short_code}))

# 短链接跳转
@app.route('/<short_code>', methods=['GET'])
def redirect_to_original(short_code):
    link = ShortLink.query.filter_by(short_code=short_code, is_active=True).first()
    
    if not link:
        return "短链接不存在或已失效", 404
    
    # 增加访问次数
    link.visits += 1
    db.session.commit()
    
    # 301重定向
    return redirect(link.original_url, code=301)

# 登录接口
@app.route('/api/login', methods=['POST'])
def login():
    global logged_in
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')
    
    if username == 'admin' and password == '123456':
        logged_in = True
        return jsonify(create_response(data={"token": "admin_token"}))
    else:
        return jsonify(create_response(code=1, msg="用户名或密码错误"))

# 检查登录状态
@app.route('/api/check_login', methods=['GET'])
def check_login():
    global logged_in
    return jsonify(create_response(data={"logged_in": logged_in}))

# 登出接口
@app.route('/api/logout', methods=['POST'])
def logout():
    global logged_in
    logged_in = False
    return jsonify(create_response())

# 获取短链接列表
@app.route('/api/links', methods=['GET'])
def get_links():
    global logged_in
    if not logged_in:
        return jsonify(create_response(code=1, msg="请先登录"))
    
    # 搜索功能
    search = request.args.get('search', '')
    query = ShortLink.query
    
    if search:
        query = query.filter(ShortLink.original_url.contains(search))
    
    links = query.order_by(ShortLink.created_at.desc()).all()
    
    # 转换为字典列表
    link_list = []
    for link in links:
        link_list.append({
            "id": link.id,
            "original_url": link.original_url,
            "short_code": link.short_code,
            "created_at": link.created_at.strftime('%Y-%m-%d %H:%M:%S'),
            "visits": link.visits,
            "is_active": link.is_active
        })
    
    return jsonify(create_response(data=link_list))

# 软删除短链接
@app.route('/api/links/<int:id>', methods=['DELETE'])
def delete_link(id):
    global logged_in
    if not logged_in:
        return jsonify(create_response(code=1, msg="请先登录"))
    
    link = ShortLink.query.get(id)
    if not link:
        return jsonify(create_response(code=1, msg="短链接不存在"))
    
    # 软删除：标记为禁用
    link.is_active = False
    db.session.commit()
    
    return jsonify(create_response())

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
