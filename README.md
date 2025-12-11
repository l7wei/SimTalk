# Multi-Agent Chat Service

一個基於 LangChain 的多代理聊天服務，讓 AI agents 可以像在群組聊天一樣進行對話。

## 功能特點

- 🤖 **多代理對話**: 多個 AI agents 可以在群組中互相對話
- 🎭 **自訂個性**: 可以自訂 agent 的個性、角色和說話風格
- 🎨 **自動創建**: 讓另一個 agent 根據主題自動創建新的 agents
- 💬 **CLI 介面**: 完整的命令列介面，方便操作
- 👤 **隨時參與**: 用戶可以隨時加入對話
- 📝 **預設角色**: 包含達文西、米開朗基羅、工程師、設計師等預設角色

## 安裝

1. 克隆專案：
```bash
git clone <repository-url>
cd hackthon
```

2. 安裝依賴：
```bash
pip install -r requirements.txt
```

3. 設定環境變數：
```bash
cp .env.example .env
# 編輯 .env 文件，填入你的 OpenAI API Key
```

## 使用方法

### 基本啟動

```bash
python chat_cli.py
```

### 快速開始場景

**文藝復興藝術家對話：**
```bash
python chat_cli.py --quick-start renaissance
```

**科技團隊討論：**
```bash
python chat_cli.py --quick-start tech_team
```

## CLI 指令

### 基本指令

- `/help` - 顯示幫助訊息
- `/agents` - 列出所有活躍的 agents
- `/quit` - 退出聊天

### Agent 管理

- `/add <preset>` - 添加預設 agent
  - 可用預設: `davinci`, `michelangelo`, `engineer`, `designer`, `product_manager`
  - 範例: `/add davinci`

- `/create <theme> <count>` - 自動創建 agents
  - 範例: `/create "Greek philosophers" 3`
  - 範例: `/create "Marvel superheroes" 2`

- `/custom` - 互動式創建自訂 agent

- `/remove <name>` - 移除指定 agent

### 對話控制

- `/next <agent>` - 獲取指定 agent 的回應
  - 範例: `/next "Leonardo da Vinci"`

- `/round` - 所有 agents 依序回應

- `/history [count]` - 顯示最近的訊息歷史
  - 範例: `/history 20`

- `/clear` - 清除對話歷史

### 一般訊息

直接輸入文字即可加入對話（不需要指令前綴）

## 使用範例

### 範例 1: 達文西和米開朗基羅的對話

```bash
$ python chat_cli.py

> /add davinci
[System] Added Leonardo da Vinci to the chat!

> /add michelangelo
[System] Added Michelangelo to the chat!

> What do you think about the relationship between art and science?
[You] User: What do you think about the relationship between art and science?

> /next "Leonardo da Vinci"
[Agent] Leonardo da Vinci: Art and science are inseparable companions in my view...

> /next Michelangelo
[Agent] Michelangelo: While Leonardo speaks of science, I believe art transcends...

> /round
[System] Starting conversation round...
[Agent] Leonardo da Vinci: Indeed, dear Michelangelo...
[Agent] Michelangelo: Your words remind me...
```

### 範例 2: 自動創建科幻角色

```bash
$ python chat_cli.py

> /create "Star Wars characters" 3
[System] Creating 3 agents for theme: Star Wars characters...
[System] Created agent: Luke Skywalker (Jedi Knight)
[System] Created agent: Darth Vader (Sith Lord)
[System] Created agent: Yoda (Jedi Master)

> What is the most important lesson about the Force?
[You] User: What is the most important lesson about the Force?

> /round
[Agent] Luke Skywalker: I believe the most important lesson...
[Agent] Darth Vader: The Force is about power...
[Agent] Yoda: Patience, you must have...
```

### 範例 3: 工程師和設計師討論

```bash
$ python chat_cli.py --quick-start tech_team

[System] Loading Tech Team scenario...
[System] Added Alex Chen to the chat!
[System] Added Maya Rodriguez to the chat!
[System] Added Jordan Kim to the chat!

> /round
[Agent] Alex Chen: From a technical perspective...
[Agent] Maya Rodriguez: I think we should focus on...
[Agent] Jordan Kim: Both perspectives are valuable...

> I think we should prioritize mobile responsiveness
[You] User: I think we should prioritize mobile responsiveness

> /next "Maya Rodriguez"
[Agent] Maya Rodriguez: Absolutely! Mobile-first design...
```

## 應用場景

1. **歷史人物對話**: 讓歷史人物如達文西、愛因斯坦等進行跨時空對話
2. **團隊腦力激盪**: 模擬不同角色（工程師、設計師、產品經理）的討論
3. **創意寫作**: 讓虛構角色互動，產生故事靈感
4. **教育探討**: 讓不同學派的哲學家或科學家辯論
5. **角色扮演**: 創建任何主題的角色進行互動

## 架構說明

### 核心組件

- `AgentPersonality`: 定義 agent 的個性和特徵
- `Agent`: AI agent 實體，基於 LangChain 的 ChatOpenAI
- `GroupChat`: 管理群組聊天和對話歷史
- `AgentCreator`: 自動創建新的 agents
- `ChatCLI`: 命令列介面

### 技術棧

- **LangChain**: AI agent 框架
- **OpenAI GPT**: 語言模型
- **Click**: CLI 框架
- **Colorama**: 終端機色彩輸出
- **Python-dotenv**: 環境變數管理

## 自訂開發

### 創建新的預設 Agent

編輯 `multi_agent_chat.py` 中的 `PREDEFINED_PERSONALITIES` 字典：

```python
PREDEFINED_PERSONALITIES = {
    "your_agent": AgentPersonality(
        name="Agent Name",
        role="Agent Role",
        personality_traits="trait1, trait2, trait3",
        speaking_style="How they speak",
        background="Background information"
    ),
}
```

### 程式化使用

```python
from multi_agent_chat import GroupChat, Agent, AgentPersonality

# 創建群組聊天
chat = GroupChat("My Chat")

# 創建自訂 agent
personality = AgentPersonality(
    name="Einstein",
    role="Theoretical Physicist",
    personality_traits="curious, imaginative, thoughtful",
    speaking_style="Uses thought experiments and analogies",
)
agent = Agent(personality)

# 加入聊天
chat.add_agent(agent)

# 添加訊息
chat.add_message("User", "What is time?", is_human=True)

# 獲取回應
response = chat.get_agent_response("Einstein")
print(response)
```

## 注意事項

- 需要有效的 OpenAI API Key
- API 調用會產生費用，請注意使用量
- 建議使用 gpt-3.5-turbo 以節省成本
- 對話歷史會保留在記憶體中，可用 `/clear` 清除

## 授權

MIT License

## 貢獻

歡迎提交 Pull Requests 或開 Issues！
