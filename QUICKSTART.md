# 快速開始指南 (Quick Start Guide)

這份指南將幫助你快速開始使用多代理聊天服務。

## 前置準備

### 1. 安裝依賴套件

```bash
pip install -r requirements.txt
```

### 2. 設定 OpenAI API Key

複製範例環境變數檔案：
```bash
cp .env.example .env
```

編輯 `.env` 檔案，加入你的 OpenAI API Key：
```
OPENAI_API_KEY=sk-your-api-key-here
MODEL_NAME=gpt-3.5-turbo
```

> **注意**: 你需要一個有效的 OpenAI API Key。可以在 [OpenAI 平台](https://platform.openai.com/) 取得。

## 使用方式

### 方式一: 快速開始場景

最簡單的開始方式是使用預設場景：

#### 文藝復興藝術家對話
```bash
python chat_cli.py --quick-start renaissance
```

這會載入達文西和米開朗基羅，並開始一段預設的對話。

#### 科技團隊討論
```bash
python chat_cli.py --quick-start tech_team
```

這會載入工程師、設計師和產品經理三個角色。

### 方式二: 從零開始

```bash
python chat_cli.py
```

然後使用指令來建立你的聊天室：

1. 添加預設 agent：
```
> /add davinci
> /add michelangelo
```

2. 開始對話：
```
> Hello! What do you think about the relationship between art and science?
```

3. 讓特定 agent 回應：
```
> /next "Leonardo da Vinci"
```

4. 讓所有 agent 依序回應：
```
> /round
```

### 方式三: 自動創建 Agents

讓 AI 根據主題自動創建角色：

```
> /create "Greek philosophers" 3
```

這會創建 3 個希臘哲學家角色並加入聊天。

### 方式四: 自訂 Agent

互動式創建自訂 agent：

```
> /custom
```

系統會逐步詢問你 agent 的名稱、角色、個性等資訊。

## 常用指令

### Agent 管理
- `/agents` - 查看所有活躍的 agents
- `/add <preset>` - 添加預設 agent (davinci, michelangelo, engineer, designer, product_manager)
- `/remove <name>` - 移除 agent
- `/create <theme> <count>` - 自動創建 agents

### 對話控制
- `/next <agent>` - 指定 agent 回應
- `/round` - 所有 agents 輪流回應
- `/history [count]` - 顯示歷史訊息
- `/clear` - 清除對話歷史

### 其他
- `/help` - 顯示幫助訊息
- `/quit` - 退出程式

## 範例對話流程

```bash
# 啟動程式
$ python chat_cli.py

# 添加兩個藝術家
> /add davinci
[System] Added Leonardo da Vinci to the chat!

> /add michelangelo
[System] Added Michelangelo to the chat!

# 查看當前的 agents
> /agents
[System] Active agents (2):
  • Leonardo da Vinci - Renaissance polymath
  • Michelangelo - Renaissance sculptor and painter

# 開始對話
> What are your thoughts on the relationship between art and science?
[You] User: What are your thoughts on the relationship between art and science?

# 讓達文西回應
> /next "Leonardo da Vinci"
[Agent] Leonardo da Vinci: Art and science are two sides of the same coin...

# 讓米開朗基羅回應
> /next Michelangelo
[Agent] Michelangelo: While I respect Leonardo's scientific pursuits...

# 繼續對話
> That's fascinating! How do you both approach creativity?

# 讓兩位都回應
> /round
[Agent] Leonardo da Vinci: ...
[Agent] Michelangelo: ...

# 查看歷史
> /history 5

# 離開
> /quit
```

## 進階使用：程式化使用

如果你想在程式碼中使用這個系統，可以參考 `examples.py`：

```bash
python examples.py
```

這會執行幾個示範場景，展示如何在程式中使用 API。

## 應用場景範例

### 1. 歷史人物討論
創建歷史上的偉人進行對話：
```
> /create "Renaissance artists and inventors" 3
> What would you create if you lived in modern times?
> /round
```

### 2. 虛構角色互動
讓虛構角色互動：
```
> /create "Harry Potter characters" 4
> How would you defeat Voldemort?
> /round
```

### 3. 專業團隊討論
模擬專業團隊的討論：
```
> /add engineer
> /add designer
> /add product_manager
> We need to build a new feature for mobile users
> /round
```

### 4. 哲學辯論
讓不同學派的哲學家辯論：
```
> /create "Famous philosophers from different schools" 3
> What is the meaning of a good life?
> /round
```

## 疑難排解

### 問題：ModuleNotFoundError
**解決方案**: 確保已安裝所有依賴
```bash
pip install -r requirements.txt
```

### 問題：API Key Error
**解決方案**: 確保 `.env` 檔案中有設定 `OPENAI_API_KEY`

### 問題：Agent 回應太慢
**解決方案**: 
- 使用 `gpt-3.5-turbo` 而不是 `gpt-4` (在 `.env` 中設定)
- 減少對話歷史長度

### 問題：對話沒有連貫性
**解決方案**: 
- 確保使用 `/round` 讓所有 agents 都能看到完整對話
- 不要清除歷史太頻繁

## 提示與技巧

1. **給 Agents 明確的角色**: 創建自訂 agent 時，給予清楚的個性和說話風格
2. **使用情境設定**: 開始對話時可以先設定情境，例如「我們現在在文藝復興時期的佛羅倫斯...」
3. **適時使用 /next**: 如果想要特定 agent 回應，使用 `/next` 而不是 `/round`
4. **保持對話主題**: Agent 的回應會更有針對性如果對話有明確主題
5. **實驗不同主題**: `/create` 功能可以快速嘗試各種主題和角色組合

## 下一步

- 閱讀 `README.md` 了解更多細節
- 查看 `examples.py` 了解程式化使用方式
- 嘗試創建自己的自訂 agents
- 探索不同的對話場景

祝你使用愉快！
