# Meeting Minutes Generator (会议纪要生成器)

一个轻量级 Python 脚本，通过阿里云 DashScope（通义千问）API 将会议录音文字自动转换为结构化 Markdown 会议纪要。

## 快速开始

### 前提条件

- Python 3.8+
- 阿里云 DashScope API Key（[开通指引](https://help.aliyun.com/zh/dashscope/developer-reference/activate-dashscope-and-create-an-api-key)）

### 安装与运行

```bash
# 1. 克隆仓库
git clone https://github.com/Beastars-awsl/meeting-minutes-py-hardcode-prompt-dashscope.git
cd meeting-minutes-py-hardcode-prompt-dashscope

# 2. 设置 API Key
export ALIYUN_API_KEY="your-api-key-here"

# 3. 运行脚本
python meeting_minutes.py
```

运行后会在当前目录生成 `output.md`，包含结构化的会议纪要。

### 环境变量

| 变量 | 默认值 | 说明 |
|------|--------|------|
| `ALIYUN_API_KEY` | — | **必填**。DashScope API Key |
| `DASHSCOPE_BASE_URL` | `https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions` | API 端点，兼容 OpenAI 格式 |
| `DASHSCOPE_MODEL` | `qwen-plus` | 通义千问模型名 |

## 工程架构

```
meeting-minutes-py-hardcode-prompt-dashscope/
├── meeting_minutes.py      # 主入口脚本
├── output.md               # 生成的会议纪要（示例输出）
├── .gitignore
└── README.md
```

### 代码结构

脚本采用**线性流水线**架构，三个核心函数各司其职：

```
  会议原文 (MEETING_TEXT)
         │
         ▼
  ┌──────────────────┐
  │  build_messages() │   ① 构建消息：组装 System Prompt + 用户输入
  └────────┬─────────┘
           │ messages list
           ▼
  ┌──────────────────┐
  │ call_dashscope()  │   ② API 调用：HTTP POST → JSON 解析 → 提取 content
  └────────┬─────────┘
           │ Markdown 文本
           ▼
  ┌──────────────────┐
  │      main()       │   ③ 输出写入：写 output.md + 控制台提示
  └──────────────────┘
```

### 各模块说明

| 函数 | 职责 | 关键细节 |
|------|------|----------|
| `build_messages(meeting_text)` | 组装请求体 | System Prompt 规定了输出的 Markdown 结构（会议主题、参会人员、讨论要点、决议事项、待办任务），temperature 固定 0.2 以保证稳定性 |
| `call_dashscope(api_key, messages)` | 发送 API 请求 | 使用标准库 `urllib.request`（零外部依赖）；处理 HTTP 错误、网络错误、响应解析异常三种失败场景 |
| `main()` | 流程编排 | 读取环境变量 → 调用上游函数 → 写入文件。输出文件名硬编码为 `output.md` |

### 数据流

```
meeting_text (硬编码字符串)
    → [build_messages] → messages (list[dict])
    → [call_dashscope]  → response (OpenAI 兼容格式 JSON)
    → [main]            → output.md (Markdown 文件)
```

### 关键设计决策

1. **零外部依赖**：仅使用 Python 标准库（`json`、`os`、`urllib`），无需 pip install
2. **硬编码 prompt**：System Prompt 和数据（`MEETING_TEXT`）直接写在代码中，适合快速验证 API 连通性和格式效果
3. **DashScope OpenAI 兼容模式**：请求格式与 OpenAI Chat Completion API 一致，方便未来切换到其他兼容服务

## 输出示例

生成的文件 `output.md` 包含以下结构：

```markdown
# 会议纪要

## 会议主题
项目进度同步与近期任务协调会（2024年第X周）

## 参会人员
- 张三（项目经理）
- 李四（前端开发）
- 赵六（算法工程师）

## 讨论要点
- 用户登录模块已开发完成，本周进入前后端联调阶段
- 联调过程中发现接口文档存在字段不一致问题
- ...

## 决议事项
- 接口文档问题须由李四与王五协同确认
- ...

## 待办任务
| 任务描述 | 责任人 | 截止时间 | 输出物 |
|----------|--------|----------|--------|
| ...      | ...    | ...      | ...    |
```

## License

MIT
