# DOIT - 编程练习系统

一个全栈 Web 应用，用于 Python 编程练习，支持代码执行、AI 点评和挑战模式。

## 功能特点

- **用户认证**：注册、登录（JWT 令牌）
- **题库系统**：22 道 Python 题目（初级到高级）
- **代码执行**：Docker 沙箱，资源受限环境
- **AI 代码点评**：规则引擎 + 多 AI 提供商支持
- **挑战模式**：限时挑战，计分系统
- **进度追踪**：提交历史和个人分析

## 技术栈

**后端**
- FastAPI 0.109.0
- SQLAlchemy 2.0 + SQLite
- Docker 代码执行
- JWT 认证
- Pydantic v2

**前端**
- Vue 3 + Element Plus
- Vite 构建工具
- Axios API 调用
- Vue Router

## 快速开始

### 环境要求
- Python 3.13+
- Node.js 20+
- Docker（运行中）
- 推荐 4GB+ 可用内存

### 安装与运行

```bash
# 1. 后端
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 5000 --reload

# 2. 前端（新终端）
cd frontend
npm install
npm run dev
```

打开浏览器访问 http://localhost:5173。

### 初始数据
数据库 (`backend/app.db`) 已预加载 22 道 Python 题目。如需重新导入：

```bash
cd backend
source ../venv/bin/activate
python load_problems_direct.py
```

## 配置说明

### 后端环境变量 (.env)
创建 `backend/.env`：
```env
DATABASE_URL=sqlite:///./app.db
SECRET_KEY=your-secret-key-here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
ENCRYPTION_KEY=generate-with: python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
OPENAI_API_KEY=your-key-here  # optional
```

### AI 提供商
在应用内注册后配置：
- OpenAI (GPT-4/3.5)
- Anthropic Claude
- DeepSeek
- Ollama（本地）

## 项目结构

```
├── backend/
│   ├── app/
│   │   ├── api/          # 路由
│   │   ├── core/         # 配置、数据库、JWT、安全
│   │   ├── models/       # SQLAlchemy 模型
│   │   ├── schemas/      # Pydantic 模式
│   │   ├── services/     # 业务逻辑
│   │   └── main.py       # FastAPI 入口
│   ├── requirements.txt
│   └── app.db            # SQLite 数据库
├── frontend/
│   ├── src/
│   │   ├── views/        # Vue 页面
│   │   ├── services/     # API 客户端
│   │   └── router/       # 路由
│   └── vite.config.js
├── problems/              # 题目 JSON 文件
├── nsjail-configs/        # （未使用，已切换为 Docker）
└── load_problems_direct.py
```

## API 接口

| 方法 | 端点 | 描述 |
|------|------|------|
| POST | /auth/register | 用户注册 |
| POST | /auth/login | 用户登录 |
| GET | /problems/ | 题目列表（支持过滤） |
| GET | /problems/{id} | 获取题目详情 |
| POST | /submit | 提交代码并执行 |
| GET | /submissions/history | 用户提交历史 |
| POST | /ai-config | AI 配置管理 |
| POST | /challenge/start | 开始挑战 |
| GET | /health | 健康检查 |

## 题目分类

- **basics**: 5 题（算术、条件、循环）
- **data_structures**: 5 题（列表、字典、字符串）
- **oop**: 3 题（类、封装）
- **algorithms**: 6 题（二分查找、动态规划、排序、LCS）
- **stdlib**: 3 题（文件 IO、JSON、日期时间）

## 开发说明

### Docker 执行环境
- 镜像：`python:3.13-alpine`
- 内存限制：128MB
- 网络：禁用
- 文件系统：只读
- 超时：10 秒

### 内存优化
如果可用内存低于 500MB，建议：
- 停止其他服务
- 关闭调试模式：移除 `--reload`
- 降低日志级别：`--log-level warning`

### 已测试兼容性
- Python 3.13
- FastAPI 0.109.0
- SQLAlchemy 2.0.49
- Docker 20.10+
- Node.js 20+ (npm 10+)

## 许可证

MIT

## 贡献

1. Fork 本仓库
2. 创建功能分支
3. 提交修改
4. 发起 Pull Request

---

**注意**：本项目在资源受限环境下开发。生产部署建议：
- 使用 PostgreSQL 替代 SQLite
- 添加 Redis 缓存
- Nginx 反向代理
- 启用 HTTPS/TLS
- API 限流
- 完整的测试套件
- CI/CD 流水线