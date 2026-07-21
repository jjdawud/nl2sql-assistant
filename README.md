# NL2SQL Assistant

基于大模型的智能数据查询系统，通过自然语言自动生成并执行 SQL 查询。

## 项目简介

NL2SQL Assistant 是一个端到端的自然语言查询系统，用户无需掌握 SQL 语法，只需用自然语言描述需求，系统即可自动：

- 理解用户查询意图
- 召回相关的表、字段、指标信息
- 生成符合业务语义的 SQL 语句
- 执行查询并返回结果

## 技术架构

```
用户查询 → 关键词提取 → 多路召回(字段/取值/指标) → 重排序 → LLM过滤 → SQL生成 → 验证校正 → 执行查询
```

### 核心技术栈

| 组件 | 技术选型 | 说明 |
|------|---------|------|
| Web框架 | FastAPI | 高性能异步 API |
| Agent编排 | LangGraph | 状态机式 Agent 流程控制 |
| LLM集成 | LangChain | 统一 LLM 调用接口 |
| 向量检索 | Qdrant | 字段/指标语义召回 |
| 全文检索 | Elasticsearch | 字段取值召回 |
| 数据库 | MySQL + SQLAlchemy | 异步数据库操作 |
| Embedding | BGE-large-zh-v1.5 | 中文向量模型 |
| Rerank | BGE-reranker-v2-m3 | Cross-Encoder 重排序 |

### Agent 执行流程

1. **extract_keywords** - 提取查询关键词
2. **recall_column / recall_value / recall_metric** - 并行召回字段、取值、指标
3. **merge_retrieved_info** - 合并召回结果
4. **rerank** - Cross-Encoder 重排序
5. **filter_table / filter_metric** - LLM 过滤无关信息
6. **add_extra_context** - 补充数据库元信息
7. **generate_sql** - 生成 SQL
8. **validate_sql** - 语法验证
9. **correct_sql** - 错误校正（验证失败时）
10. **execute_sql** - 执行查询

## 项目结构

```
nl2sql-assistant/
├── app/
│   ├── agent/           # Agent 核心逻辑
│   │   ├── nodes/       # 各节点实现
│   │   ├── graph.py     # 执行图编排
│   │   ├── state.py     # 状态定义
│   │   └── context.py   # 上下文依赖
│   ├── api/             # API 层
│   ├── clients/         # 外部服务客户端
│   ├── repositories/    # 数据访问层
│   ├── entities/        # 业务实体
│   ├── models/          # ORM 模型
│   ├── services/        # 业务服务
│   └── static/          # 前端页面
├── conf/                # 配置文件
├── prompts/             # Prompt 模板
├── docker/              # Docker 部署文件
└── main.py              # 应用入口
```

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

或使用 uv：

```bash
uv sync
```

### 2. 配置环境

编辑 `conf/app_config.yaml`，配置数据库、Qdrant、ES、LLM 等服务地址。

### 3. 构建知识库

```bash
python app/scripts/build_meta_knowledge.py -c conf/meta_config.yaml
```

### 4. 启动服务

```bash
uvicorn main:app --host 0.0.0.0 --port 8000
```

访问 http://localhost:8000 即可使用。

## Docker 部署

```bash
docker-compose -f docker/docker-compose.yaml up -d
```

## 效果示例

**用户输入：**
> 统计2024年各地区的销售总额

**系统输出：**
```sql
SELECT region, SUM(amount) as total_sales
FROM sales
WHERE YEAR(order_date) = 2024
GROUP BY region
ORDER BY total_sales DESC
```

| region | total_sales |
|--------|-------------|
| 华东 | 1,234,567 |
| 华南 | 987,654 |
| ... | ... |

## License

MIT License