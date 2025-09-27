# GraphRAG（图谱增强检索生成）

<p align="center"><img src="image/logo.png" alt="logo" width="220"></p>

GraphRAG 是一个把知识图谱（Neo4j 等）的结构化事实与大语言模型（LLM）结合的检索增强生成系统（RAG）。它先用 Cypher 从图数据库检索证据，再由 LLM 基于证据组织自然语言答案；同时支持文本、图片、语音等多模态输入。

## 功能特性
- 图谱增强：将实体与关系作为一等公民，先查图谱、后生成答案，减少幻觉
- 多模态输入：文本/图片/语音（图片为直连模型示例）
- 模型可切换：通义 Qwen、OpenAI、智谱 GLM，易于扩展
- 模块解耦：改写 → 生成 Cypher → 图谱查询 → 结果格式化 → 答案生成
- 便捷前端：Streamlit 界面，支持主题切换与消息气泡样式

## 目录结构（关键文件）
- `web_ui.py`：前端页面（Streamlit）
- `web_ui_func.py`：前端交互与会话状态
- `api.py`：前端与后端编排（调用 GraphRAG 实例）
- `GRAPH_RAG.py`（或 `KGB_RAG.py`）：核心业务类
- `module.py`：改写/生成/查询/格式化/生成答案五个模块
- `graph_database.py`：Neo4j 访问封装（使用 `session.execute_read`）
- `config/*.py`：模型与 Neo4j 配置
- `prompt.py`：提示词与 Schema 占位

## 环境要求
- Python 3.9+（建议 3.9/3.10）
- Neo4j 5.x（默认 Bolt 端口 7687）

## 安装与启动
```bash
# 1) 安装依赖（建议虚拟环境）
pip install -r requirements.txt

# 2) 配置密钥与地址（编辑以下文件）
#   config/openai_config.py
#   config/tongyi_config.py
#   config/zhipu_config.py
#   config/neo4j_config.py   # url、username、password

# 3) 启动前端
streamlit run web_ui.py --logger.level=info
```

提示：不要把真实 API Key 提交到仓库。建议用环境变量或仅本地配置。

## 工作流
1. 改写问题（`QueryRewriter`）
2. 生成 Cypher（`CypherGenerator`）
3. 查询图谱（`CypherQuerier` → `graph_database.GraphData`）
4. 格式化数据（`Formatter`）
5. 组织答案（`AnswerGenerator`）

检索不到相关事实时会回退到纯 LLM 作答以保证可用性。

## 配置说明
- 模型：在 `config/openai_config.py`、`config/tongyi_config.py`、`config/zhipu_config.py` 填入密钥与模型名
- Neo4j：在 `config/neo4j_config.py` 填写 `url/username/password`
- Schema：`prompt.py` 的 `SCHEMA` 用于指导 Cypher 生成。可参考 `graph_database.get_schema()` 的思路从数据库导出后人工精简填入，以提升准确性

## 调试与测试
- 开发日志与热重载：
```bash
streamlit run web_ui.py --logger.level=debug --server.runOnSave=true
```
- 断点：在代码中加入 `breakpoint()` 可进入 pdb
- 快速测试：可在 `web_ui.py` 里设置一次性测试问题并用会话变量确保只触发一次，避免死循环

## 常见问题（FAQ）
- ALSA 音频告警（无声卡/容器）：
```bash
PULSE_RUNTIME_PATH=/dev/null ALSA_RUNTIME_DIR=/dev/null streamlit run web_ui.py
```
- Neo4j 5.x 废弃 `read_transaction`：
  已改为 `session.execute_read(...)`（见 `graph_database.py`）
- Neo4j 启动失败：前台查看日志 `neo4j console --verbose`，检查端口冲突、权限、磁盘空间与内存
- `session_state has no attribute "inputBar"`：
  确保在 `web_ui_func.session_init()` 初始化 `inputBar`

## 扩展
- 图数据库：可在 `graph_database.py` 中替换驱动/查询以接入其他图数据库
- 模型：在 `config/` 下新增配置，并在 `api.py` 扩展选择逻辑
- 前端：Streamlit 容易调整布局/主题（已提供浅色/深色主题与气泡样式）

## 免责声明
本项目用于研究与教学示例。请勿将密钥/敏感数据提交到公共仓库；生产环境务必启用鉴权、TLS 与审计。

## 致谢
- [Streamlit](https://streamlit.io/)
- [LangChain](https://github.com/langchain-ai/langchain)
- [Neo4j](https://neo4j.com/)
