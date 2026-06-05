# 多模态智能体协助平台

## 快速启动

### Docker

```bash
cp .env.example .env  # 填写 DEEPSEEK_API_KEY
docker compose up -d
```

访问 http://localhost:5173

### 本地开发

```bash
# 后端
cd backend
pip install -e ".[dev]"
uvicorn app.main:app --reload

# 前端
cd frontend
npm install
npm run dev
```
