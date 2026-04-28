# 短链接生成和管理工具

## 项目结构

```
- backend/  # Flask后端
  - app.py      # 主应用文件
  - models.py   # 数据库模型
  - utils.py    # 工具函数
- frontend/  # Vue 3前端
  - src/        # 源代码
    - App.vue   # 根组件
    - main.js   # 入口文件
  - package.json    # 前端依赖
  - vite.config.js  # Vite配置
  - index.html      # 入口HTML
- requirements.txt  # 后端依赖
- README.md         # 运行说明
```

## 安装和运行

### 后端（Flask）

1. 进入backend目录
2. 安装依赖：`pip install -r requirements.txt`
3. 运行后端服务：`python app.py`
4. 后端服务将在 http://localhost:5000 运行

### 前端（Vue 3）

1. 进入frontend目录
2. 安装依赖：`npm install`
3. 运行前端开发服务器：`npm run dev`
4. 前端服务将在 http://localhost:3000 运行

## 功能说明

### 首页（无需登录）
- 在输入框中输入长链接，点击"生成"按钮
- 系统会返回一个6位的短链接（格式：http://localhost:5000/abc123）
- 短链接会唯一且固定长度为6位
- 如果同一个长链接已经生成过，直接返回已有的短码

### 短链接跳转
- 访问 http://localhost:5000/<短码> 时，会301重定向到原长链接
- 同时访问次数会加1
- 如果短码不存在或已被禁用，返回404

### 管理后台
- 点击"登录"按钮，使用账号 admin / 123456 登录
- 登录后可以进入控制台查看所有生成的短链接
- 支持按原链接搜索
- 支持禁用短链接（软删除）

## 技术栈

- 后端：Flask + SQLite + SQLAlchemy
- 前端：Vue 3 + Element Plus + Axios
- 构建工具：Vite
