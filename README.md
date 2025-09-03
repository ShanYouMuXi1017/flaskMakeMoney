# Flask + Vue3 前后端分离Demo框架

这是一个基于Flask和Vue3的前后端分离项目框架，包含用户认证、权限管理等基础功能。

## 技术栈

### 后端
- **框架**: Flask 3.0
- **数据库**: MySQL (通过SQLAlchemy ORM)
- **认证**: JWT (Flask-JWT-Extended)
- **跨域**: Flask-CORS
- **数据库迁移**: Flask-Migrate
- **密码加密**: Werkzeug

### 前端
- **框架**: Vue 3 (Composition API)
- **构建工具**: Vite
- **UI组件库**: Element Plus
- **状态管理**: Pinia
- **路由**: Vue Router 4
- **HTTP客户端**: Axios

## 项目结构

```
flask-vue-demo/
├── backend/                 # 后端Flask应用
│   ├── app/
│   │   ├── __init__.py     # 应用工厂
│   │   ├── models/         # 数据模型
│   │   ├── views/          # 视图/路由
│   │   └── utils/          # 工具函数
│   ├── config/             # 配置文件
│   ├── migrations/         # 数据库迁移文件
│   ├── requirements.txt    # Python依赖
│   ├── run.py             # 应用启动文件
│   └── .env               # 环境变量
└── frontend/               # 前端Vue应用
    ├── src/
    │   ├── api/           # API接口
    │   ├── components/    # 可复用组件
    │   ├── views/         # 页面组件
    │   ├── router/        # 路由配置
    │   ├── stores/        # 状态管理
    │   ├── utils/         # 工具函数
    │   ├── App.vue        # 根组件
    │   └── main.js        # 入口文件
    ├── public/            # 静态文件
    ├── package.json       # Node.js依赖
    └── vite.config.js     # Vite配置
```

## 功能特性

### 已实现功能
- ✅ 用户注册和登录
- ✅ JWT令牌认证
- ✅ 用户权限管理
- ✅ 密码修改
- ✅ 响应式界面设计
- ✅ RESTful API设计
- ✅ 统一的错误处理
- ✅ 数据分页
- ✅ 路由守卫

### 可扩展功能
- 📝 文章管理系统
- 👥 用户管理界面
- 📊 数据统计
- 🔍 搜索功能
- 📱 移动端适配

## 快速开始

### 环境要求
- Python 3.8+
- Node.js 16+
- MySQL 8.0+

### 1. 克隆项目
```bash
git clone <项目地址>
cd flask-vue-demo
```

### 2. 后端设置

#### 安装Python依赖
```bash
cd backend
pip install -r requirements.txt
```

#### 配置数据库
1. 创建MySQL数据库
```sql
CREATE DATABASE flask_vue_demo CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

2. 修改 `.env` 文件中的数据库连接配置
```env
DEV_DATABASE_URL=mysql+pymysql://用户名:密码@localhost:3306/flask_vue_demo?charset=utf8mb4
```

#### 启动后端服务
```bash
python run.py
```

后端服务将在 `http://localhost:5000` 启动

### 3. 前端设置

#### 安装Node.js依赖
```bash
cd frontend
npm install
```

#### 启动前端开发服务器
```bash
npm run dev
```

前端应用将在 `http://localhost:3000` 启动

### 4. 默认账户
系统会自动创建一个默认管理员账户：
- 用户名: `admin`
- 密码: `admin123`

## API接口文档

### 认证相关接口

#### POST /api/auth/register
用户注册
```json
{
  "username": "用户名",
  "email": "邮箱",
  "password": "密码"
}
```

#### POST /api/auth/login
用户登录
```json
{
  "username": "用户名或邮箱",
  "password": "密码"
}
```

#### GET /api/auth/me
获取当前用户信息（需要JWT令牌）

#### POST /api/auth/change-password
修改密码（需要JWT令牌）
```json
{
  "old_password": "原密码",
  "new_password": "新密码"
}
```

### 其他接口

#### GET /api/health
系统健康检查

#### GET /api/users
获取用户列表（需要JWT令牌）

#### GET /api/posts
获取文章列表

## 开发指南

### 后端开发

#### 添加新的API端点
1. 在 `app/views/` 目录下创建新的蓝图文件
2. 定义路由和处理函数
3. 在 `app/views/__init__.py` 中注册蓝图

#### 添加新的数据模型
1. 在 `app/models/__init__.py` 中定义新的模型类
2. 运行数据库迁移命令更新数据库结构

#### 使用装饰器
- `@validate_json('field1', 'field2')`: 验证JSON请求参数
- `@jwt_required_with_user`: JWT认证，返回当前用户
- `@admin_required`: 管理员权限验证

### 前端开发

#### 添加新页面
1. 在 `src/views/` 目录下创建新的Vue组件
2. 在 `src/router/index.js` 中添加路由配置

#### API调用
使用 `src/api/index.js` 中定义的API函数：
```javascript
import { authAPI, userAPI } from '@/api'

// 登录
const response = await authAPI.login(credentials)

// 获取用户列表
const users = await userAPI.getUsers({ page: 1, per_page: 10 })
```

#### 状态管理
使用Pinia进行状态管理：
```javascript
import { useAuthStore } from '@/stores/auth'

const authStore = useAuthStore()
console.log(authStore.isAuthenticated)
```

## 部署指南

### 生产环境配置

#### 后端部署
1. 设置环境变量 `FLASK_ENV=production`
2. 配置生产数据库连接
3. 使用Gunicorn等WSGI服务器运行应用

#### 前端部署
1. 构建生产版本：`npm run build`
2. 将 `dist` 目录部署到Web服务器
3. 配置Nginx反向代理

## 安全注意事项

1. **更改默认密钥**: 生产环境中必须更改 `SECRET_KEY` 和 `JWT_SECRET_KEY`
2. **HTTPS**: 生产环境应使用HTTPS
3. **数据库安全**: 使用强密码，限制数据库访问权限
4. **CORS配置**: 根据实际需求配置CORS
5. **定期更新依赖**: 保持依赖包的更新

## 贡献指南

1. Fork 项目
2. 创建功能分支 (`git checkout -b feature/新功能`)
3. 提交更改 (`git commit -am '添加新功能'`)
4. 推送到分支 (`git push origin feature/新功能`)
5. 创建 Pull Request

## 许可证

此项目采用 MIT 许可证 - 查看 [LICENSE](LICENSE) 文件了解详情。

## 支持

如果你在使用过程中遇到问题，请：
1. 查看文档和FAQ
2. 搜索已有的issue
3. 创建新的issue并提供详细信息

## 更新日志

### v1.0.0 (2024-09-02)
- 初始版本发布
- 实现用户认证功能
- 基础的前后端分离架构
- Vue3 + Element Plus UI界面
- JWT令牌认证
- MySQL数据库支持
