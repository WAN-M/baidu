# HUGGINGFACE 模型监控系统

一个基于 FastAPI 的 Web 监控系统，定时追踪 Hugging Face 指定模型的 `Likes` 和 `Downloads`。

## 已实现能力
- 定时采集: 每 10 秒异步从 Hugging Face API 拉取模型指标。
- 后端接口:
  - `GET /api/models` 查看监控模型列表
  - `POST /api/models` 新增模型监控
  - `GET /api/metrics/current` 查看最新指标
- 数据存储: SQLite 持久化采样结果（含 UTC 时间戳）。
- 前端页面: 无刷新轮询更新当前指标表格。
- 错误处理: 覆盖 API 速率限制、无效模型 ID、网络异常等场景。

## 项目结构
```
.
├── app/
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
├── design.md
├── environment.yml
├── models.json
└── requirements.txt
```

## Conda 环境准备
```bash
conda env create -f environment.yml
conda activate hf-monitor
```

## 启动方式
```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

浏览器访问:
- `http://127.0.0.1:8000/`

## 扩展监控模型
方式 1: 编辑 `models.json` 中的 `models` 列表。  
方式 2: 在 UI 顶部输入框直接新增 Repo ID。  

新增后无需修改核心代码，后续定时任务会自动采集。
