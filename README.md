# Multi-Agent Chat Service

一個基於 LangChain 的多代理聊天服務，讓 AI agents 可以像在群組聊天一樣進行對話。

## 功能特點

- 🤖 **多代理對話**: 多個 AI agents 可以在群組中互相對話
- 🎭 **自訂個性**: 可以自訂 agent 的個性、角色和說話風格
- 🎨 **自動創建**: 讓另一個 agent 根據主題自動創建新的 agents
- 💬 **CLI 介面**: 完整的命令列介面，方便操作
- 👤 **隨時參與**: 用戶可以隨時加入對話
- 📝 **預設角色**: 包含達文西、米開朗基羅、工程師、設計師等預設角色
- 🎯 **@ 提及功能**: agents 可以互相 @ 並自動回應被提及
- 🔄 **自動對話模式**: agents 會在用戶發言後自動開始討論
- 🎲 **智能參與**: 未主動參與的 agents 也會隨機加入對話
- 🌍 **多語言支援**: 支援中文、英文、日文、西班牙文、法文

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

### 帶選項啟動

```bash
# 中文介面 + 自動對話模式
python chat_cli.py --language zh --auto

# 英文介面
python chat_cli.py --language en
```

### 快速開始場景

**文藝復興藝術家對話：**
```bash
python chat_cli.py --quick-start renaissance --language zh
```

**科技團隊討論（自動模式）：**
```bash
python chat_cli.py --quick-start tech_team --language zh --auto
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

- `/auto [on|off]` - 開啟/關閉自動對話模式
  - 開啟後，agents 會在你發送訊息後自動開始討論

- `/history [count]` - 顯示最近的訊息歷史
  - 範例: `/history 20`

- `/clear` - 清除對話歷史

### 語言設定

- `/language <code>` - 設定介面和 agents 的語言
  - 可用語言: `en` (英文), `zh` (中文), `ja` (日文), `es` (西班牙文), `fr` (法文)
  - 範例: `/language zh`

### @ 提及功能

直接在訊息中使用 @ 來提及 agents：
- `@agent_name` - 提及單個 agent（agent 會自動回應）
- `@"Agent Name"` - 提及名稱中有空格的 agent
- 範例: `@davinci 你對這個問題有什麼看法？`

### 一般訊息

直接輸入文字即可加入對話（不需要指令前綴）。如果開啟自動模式，agents 會自動開始討論。

## 使用範例

### 範例 1: 使用 @ 提及功能

```bash
$ python chat_cli.py --language zh

> /add davinci
[System] 已將 Leonardo da Vinci 加入聊天！

> /add michelangelo
[System] 已將 Michelangelo 加入聊天！

> @"Leonardo da Vinci" 你對藝術與科學的關係有什麼看法？
[You] User: @"Leonardo da Vinci" 你對藝術與科學的關係有什麼看法？
[Agent] Leonardo da Vinci: 藝術與科學在我看來是密不可分的...

> @Michelangelo 你同意達文西的看法嗎？
[You] User: @Michelangelo 你同意達文西的看法嗎？
[Agent] Michelangelo: 雖然我尊重達文西的科學追求，但我相信藝術超越了...
```

### 範例 2: 自動對話模式

```bash
$ python chat_cli.py --language zh --auto

> /add engineer
[System] 已將 Alex Chen 加入聊天！

> /add designer
[System] 已將 Maya Rodriguez 加入聊天！

> /add product_manager
[System] 已將 Jordan Kim 加入聊天！

> 我們需要為移動用戶開發新功能
[You] User: 我們需要為移動用戶開發新功能

# agents 自動開始討論（無需 /round）
[Agent] Alex Chen: 從技術角度來看，我們可以...
[Agent] Maya Rodriguez: 我認為應該專注於使用者體驗...
[Agent] Jordan Kim: 兩個觀點都很有價值，我建議...
[Agent] Alex Chen: @Maya 你提到的使用者體驗確實很重要...

# 討論一段時間後，agents 會詢問你
[Agent] Jordan Kim: @User 你有什麼想法？

> 我同意 Maya 的看法，應該以移動優先
[You] User: 我同意 Maya 的看法，應該以移動優先
[Agent] Maya Rodriguez: 太好了！那麼我們可以從...
[Agent] Alex Chen: 好的，我會開始研究技術實作...
```

### 範例 3: 自動創建科幻角色

```bash
$ python chat_cli.py --language zh

> /create "星際大戰角色" 3
[System] 正在為主題「星際大戰角色」創建 3 個代理...
[System] 已創建代理：Luke Skywalker (Jedi Knight)
[System] 已創建代理：Darth Vader (Sith Lord)
[System] 已創建代理：Yoda (Jedi Master)

> 關於原力最重要的教訓是什麼？
[You] User: 關於原力最重要的教訓是什麼？

> /round
[Agent] Luke Skywalker: 我相信最重要的教訓是...
[Agent] Darth Vader: 原力關乎力量...
[Agent] Yoda: 耐心，你必須有...
```

### 範例 4: 多語言切換

```bash
# 以英文啟動
$ python chat_cli.py --language en --auto

> /add davinci
[System] Added Leonardo da Vinci to the chat!

> What is creativity?
[You] User: What is creativity?
[Agent] Leonardo da Vinci: Creativity is the bridge between imagination and reality...

# 切換為中文
> /language zh
[System] 語言已設定為：中文

> 創意是什麼？
[You] User: 創意是什麼？
[Agent] Leonardo da Vinci: 創意是想像力與現實之間的橋樑...

# 切換為日文
> /language ja
[System] 語言已設定為：日本語

> 創造性とは何ですか？
[You] User: 創造性とは何ですか？
[Agent] Leonardo da Vinci: 創造性とは、想像力と現実の間の架け橋です...
```

## 應用場景

1. **歷史人物對話**: 讓歷史人物如達文西、愛因斯坦等進行跨時空對話
2. **團隊腦力激盪**: 模擬不同角色（工程師、設計師、產品經理）的討論
3. **創意寫作**: 讓虛構角色互動，產生故事靈感
4. **教育探討**: 讓不同學派的哲學家或科學家辯論
5. **角色扮演**: 創建任何主題的角色進行互動
6. **語言學習**: 使用不同語言與 agents 對話來練習語言能力

## 架構說明

### 核心組件

- `AgentPersonality`: 定義 agent 的個性和特徵
- `Agent`: AI agent 實體，基於 LangChain 的 ChatOpenAI，支援多語言
- `GroupChat`: 管理群組聊天和對話歷史
- `AgentCreator`: 自動創建新的 agents
- `ChatCLI`: 命令列介面，支援 @ 提及和自動對話模式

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
