\# LangGraph Data Agent · 数据分析智能助手



> 基于 \*\*LangGraph + Streamlit + 通义千问\*\* 构建的 AI 数据分析 Agent：

> 上传 Excel/CSV 使用自然语言查询私有数据，无需手写 pandas；不上传文件也可直接提问获取公开统计数据，自动输出表格、柱状图、饼图。



\[!\[Live Demo](https://img.shields.io/badge/Live%20Demo-Streamlit-FF4B4B)](https://xxx-langgraph-data-agent.streamlit.app)



🖼 界面预览

< img src="docs/demo-home.png" width="80%" />

< img src="docs/demo-result-1.png" width="80%" />

< img src="docs/demo-result-2.png" width="80%" />

< img src="docs/demo-result-3.png" width="80%" />

< img src="docs/demo-result-4.png" width="80%" />

< img src="docs/demo-result-5.png" width="80%" />

< img src="docs/demo-chart.png" width="80%" />



\## 一、项目解决什么问题



日常业务分析常见痛点：拿到数据表，想做简单统计还要手写 pandas 或者 SQL。

本项目将「自然语言指令 → 生成代码 → 执行计算 → 产出可视化与结论」交给 Agent 自动流转：

\- 上传销售、订单表格，直接用中文提问统计需求；

\- 无文件模式，直接查询公开统计数据，自动绘图；

\- 全网页交互，不需要在命令行编写代码。





\## 二、核心功能



\### 模式一：上传表格分析（私有数据）

1\. 上传 `.xlsx` / `.csv`，页面预览前10行；

2\. 输入中文分析需求；

3\. Agent 自动生成并执行 pandas 代码，返回结果表和分析结论；

4\. 结果支持一键下载 CSV（utf-8-sig，Excel打开中文不乱码）。



\### 模式二：直接提问（公开统计数据）

1\. 不上传文件，直接输入问题，可指定饼图/柱状图；

2\. 模型输出 Markdown 表格，程序自动解析绘图数据渲染图表；

3\. 图表配套数据同样支持下载。





\## 三、技术架构



用户输入（自然语言）

│

▼

Streamlit 前端

│

▼

LangGraph 工作流

┌──────────────┐

│  Node 1      │  generate\_code：结合表字段 + 需求，让大模型输出 pandas 代码

├──────────────┤

│  Node 2      │  run\_code：exec 执行代码，try/except 兜住运行异常

├──────────────┤

│  Node 3      │  summarize：把结果表转成文本，生成中文分析结论

└──────────────┘

│

▼

结果表 + 图表 + 结论文本 → 前端渲染 / 下载



\### 关键设计点

\- 状态化Agent：使用TypedDict维护AgentState，节点之间传递结构化状态，流程可追踪、方便后续新增节点扩展；

\- 失败兜底：代码执行全部包裹 try-except，报错信息友好展示，页面不会直接崩溃；

\- 双环境兼容：本地读取 `.env`，云端Streamlit读取secrets，一套代码两处运行；

\- 图表自动解析：正则匹配标签与数值列表，自动绘制饼图/柱状图。





\## 四、技术栈

\- 前端：Streamlit

\- Agent编排：LangGraph

\- 大模型：通义千问（OpenAI兼容接口）

\- 数据处理：pandas

\- 可视化：matplotlib

\- 配置管理：python-dotenv



\## 五、目录结构

langgraph-data-agent/

├── docs/

│   ├── demo-home.png

│   ├── demo-result.png

│   └── demo-chart.png

├── aqq\_agent.py        # 主程序

├── README.md

├── requirements.txt

├── .env.example        # 环境变量模板（上传github）

├── .gitignore

└── LICENSE



\## 六、本地快速启动

1\. 克隆仓库

```bash

git clone https://github.com/你的用户名/langgraph-data-agent.git

cd langgraph-data-agent

2. 安装依赖

python -m venv venv

\# Windows

venv\\Scripts\\activate

pip install -r requirements.txt

3. 配置密钥

LLM\_BASE\_URL=https://dashscope.aliyuncs.com/compatible-mode/v1

LLM\_API\_KEY=sk-xxxxxxxxxxxxxxxxxxxxxxxx

LLM\_MODEL\_NAME=qwen3-flash

4. 启动服务

python -m streamlit run aqq\_agent.py

访问：http://localhost:8501

&#x20;

\##七、部署到 Streamlit Community Cloud

&#x20;

1. 仓库设置为 Public，推送到 GitHub；



2. 打开 share.streamlit.io，New app，选择本仓库，主文件填  aqq\_agent.py ；



3. Advanced → Secrets，填入：

LLM\_BASE\_URL = "https://dashscope.aliyuncs.com/compatible-mode/v1"

LLM\_API\_KEY = "sk-xxxxxxxxxxxxxxxxxxxxxxxx"

LLM\_MODEL\_NAME = "qwen3-flash"

4. 点击 Deploy，等待部署完成，拿到在线 Demo 链接，替换文档顶部的链接。

&#x20;

\##八、限制说明

&#x20;

\- 直接提问模式依赖模型内置知识库，不能联网获取实时数据；



\- exec执行代码仅适合演示、可信环境，生产环境需要增加代码沙箱；



\- 适合万行以内中小型数据表；大数据建议接入数据库。

&#x20;

\##九、后续规划

1\.接入搜索工具，支持实时联网查询

2\.新增SQL节点，对接数据库

3\.支持导出Word/HTML分析报告

4\.增加折线图、散点图类型

5\.代码沙箱提升安全性



\##License

MIT



