# HUGGINGFACE 模型监控系统设计文档

## 1. 技术选型
- 后端框架: FastAPI
- 异步 HTTP 客户端: httpx
- 定时任务: APScheduler（AsyncIOScheduler）
- 数据存储: SQLite（标准库 sqlite3）
- 前端: 原生 HTML/CSS/JS（轮询更新）
- 启动服务: uvicorn

## 2. 目录结构
```
.
├── app/
│   ├── __init__.py
│   ├── api.py
│   ├── config.py
│   ├── db.py
│   ├── hf_client.py
│   ├── main.py
│   ├── scheduler.py
│   ├── service.py
│   └── static/
│       ├── index.html
│       ├── style.css
│       └── app.js
├── models.json
├── requirements.txt
├── environment.yml
└── README.md
```

## 3. 核心模块与函数设计

### 3.1 配置模块 `app/config.py`
- `load_model_ids() -> list[str]`
  - 从 `models.json` 读取模型列表。
- `save_model_ids(model_ids: list[str]) -> None`
  - 将模型列表持久化到 `models.json`。

### 3.2 数据库模块 `app/db.py`
- `init_db() -> None`
  - 初始化 SQLite 表结构。
- `insert_metric(repo_id: str, likes: int, downloads: int, fetched_at: str) -> None`
  - 插入采样记录。
- `get_latest_metrics() -> list[dict]`
  - 查询每个模型最近一条记录。
- `get_history(repo_id: str, limit: int = 100) -> list[dict]`
  - 查询模型历史时间序列。
- `list_known_models() -> list[str]`
  - 查询数据库中已出现的模型。

### 3.3 Hugging Face 客户端 `app/hf_client.py`
- `fetch_model_metrics(client: httpx.AsyncClient, repo_id: str) -> dict`
  - 调用 Hugging Face API 获取 `likes/downloads`。
  - 对 404、429、5xx 做可读错误信息。

### 3.4 业务服务 `app/service.py`
- `collect_once(repo_id: str, client: httpx.AsyncClient) -> dict`
  - 拉取单模型指标并写入 DB。
- `collect_all(model_ids: list[str]) -> dict`
  - 并发拉取全部模型，返回成功/失败统计。

### 3.5 调度模块 `app/scheduler.py`
- `start_scheduler(model_provider: Callable[[], list[str]]) -> AsyncIOScheduler`
  - 每 10 秒触发一次采集任务。
- `stop_scheduler(scheduler: AsyncIOScheduler) -> None`
  - 安全停止调度器。

### 3.6 API 模块 `app/api.py`
- `GET /api/models`
  - 返回当前配置的模型列表。
- `POST /api/models`
  - 新增模型 ID（仅更新配置，不改核心逻辑）。
- `GET /api/metrics/current`
  - 返回所有模型最新值。
- `GET /api/metrics/history/{repo_id}?limit=100`
  - 返回指定模型历史趋势数据。

### 3.7 应用入口 `app/main.py`
- FastAPI 生命周期钩子中初始化 DB、启动调度任务。
- 挂载静态目录与路由。

## 4. 并发与实时策略
- 采集层使用 `asyncio.gather` 并发请求多个模型。
- 调度器运行在主事件循环中，不阻塞主线程。
- 前端采用每 10 秒轮询当前值与历史趋势，无页面刷新。

## 5. 错误处理策略
- API 返回统一 JSON 错误信息（HTTPException）。
- Hugging Face 请求失败时记录错误但不影响其他模型采集。
- 模型 ID 校验：空字符串、重复值拒绝。

## 6. 可扩展性
- 新增模型通过 `POST /api/models` 或修改 `models.json` 即可。
- 后续可扩展:
  - 增加告警阈值
  - 增加认证
  - 替换存储为 PostgreSQL
