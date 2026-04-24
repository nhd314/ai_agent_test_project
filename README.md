# 智能体平台

一个基于 Vue3 + FastAPI 的前后端分离智能体平台。

## 项目结构

```
.
├── frontend/          # Vue3 前端项目
│   ├── src/
│   │   ├── components/    # 组件
│   │   ├── views/         # 页面
│   │   ├── stores/        # 状态管理
│   │   ├── utils/         # 工具函数
│   │   └── types/         # TypeScript 类型定义
│   ├── package.json
│   └── vite.config.ts
├── backend/           # Python 后端项目
│   ├── app/
│   │   ├── models/        # 数据模型
│   │   ├── routers/       # API 路由
│   │   ├── services/      # 业务逻辑
│   │   ├── core/          # 核心配置
│   │   └── __init__.py
│   ├── main.py
│   └── requirements.txt
└── README.md
```

## 技术栈

### 前端
- Vue 3
- TypeScript
- Vite
- Element Plus
- Pinia (状态管理)
- Vue Router (路由)
- Axios (HTTP 客户端)

### 后端
- FastAPI
- Python 3.8+
- Pydantic
- Uvicorn
- SQLAlchemy ORM
- JWT 认证
- OpenAI API 集成

## 功能特性

- 🤖 多种类型的 AI 智能体支持
- 💬 实时对话功能
- 👤 用户认证和授权
- 📊 会话管理
- 🔧 智能体配置管理
- 🚀 RESTful API 设计

## 快速开始

### 环境要求

- Node.js 16+
- Python 3.8+
- npm 或 yarn

### 安装依赖

#### 前端
```bash
cd frontend
npm install
```

#### 后端
```bash
cd backend
pip install -r requirements.txt
```

### 配置环境变量

复制后端环境变量模板：
```bash
cd backend
cp .env.example .env
```

编辑 `.env` 文件，配置必要的参数：
```env
OPENAI_API_KEY=your-openai-api-key-here
SECRET_KEY=your-secret-key-change-in-production
```

### 启动项目

#### 启动后端
```bash
cd backend
python start.py
```
后端将在 http://localhost:8000 启动

#### 启动前端
```bash
cd frontend
npm run dev
```
前端将在 http://localhost:3000 启动

## API 文档

启动后端后，访问 http://localhost:8000/docs 查看 Swagger API 文档。

## 开发指南

### 添加新的智能体类型

1. 在 `backend/app/models/agent.py` 中定义智能体配置模型
2. 在 `backend/app/services/agent_service.py` 中实现相关逻辑
3. 在前端添加对应的 UI 组件

### 扩展 AI 能力

1. 集成新的 AI 模型或服务
2. 实现自定义的 Agent 策略
3. 添加提示词模板和优化

## 许可证

MIT License