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
python chat_cli.py --quick-start renaissance --language zh
```

這會載入達文西和米開朗基羅，並開始一段預設的對話。

#### 科技團隊討論
```bash
python chat_cli.py --quick-start tech_team --language zh --auto
```

這會載入工程師、設計師和產品經理三個角色，並開啟自動對話模式。

#### 選擇語言
```bash
python chat_cli.py --language en  # 英文
python chat_cli.py --language zh  # 中文（預設）
python chat_cli.py --language ja  # 日文
```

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

2. 開啟自動對話模式（agents 會在你發言後自動討論）：
```
> /auto on
```

3. 開始對話並使用 @ 提及特定 agent：
```
> @"Leonardo da Vinci" 你對藝術與科學的關係有什麼看法？
```

4. 讓特定 agent 回應：
```
> /next "Leonardo da Vinci"
```

5. 或者直接輸入訊息，agents 會自動開始討論：
```
> 我覺得藝術和科學都很重要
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
- `/auto [on|off]` - 開啟/關閉自動對話模式
- `/history [count]` - 顯示歷史訊息
- `/clear` - 清除對話歷史

### 語言設定
- `/language <code>` - 設定語言 (en=英文, zh=中文, ja=日文, es=西班牙文, fr=法文)

### 提及功能
- `@agent_name` - 在訊息中提及特定 agent，該 agent 會自動回應
- `@"Agent Name With Spaces"` - 提及名稱中有空格的 agent

### 其他
- `/help` - 顯示幫助訊息
- `/quit` - 退出程式

## 範例對話流程

### 基本對話範例

```bash
# 啟動程式（中文介面）
$ python chat_cli.py --language zh

# 添加兩個藝術家
> /add davinci
[System] 已將 Leonardo da Vinci 加入聊天！

> /add michelangelo
[System] 已將 Michelangelo 加入聊天！

# 查看當前的 agents
> /agents
[System] 活躍代理 (2):
  • Leonardo da Vinci - Renaissance polymath
  • Michelangelo - Renaissance sculptor and painter

# 開啟自動對話模式
> /auto on
[System] 自動對話模式已開啟。代理將在您發送訊息後自動開始討論。

# 使用 @ 提及特定 agent
> @"Leonardo da Vinci" 你對藝術與科學的關係有什麼看法？
[You] User: @"Leonardo da Vinci" 你對藝術與科學的關係有什麼看法？
[Agent] Leonardo da Vinci: 藝術與科學是同一枚硬幣的兩面...
[Agent] Michelangelo: 雖然達文西談論科學，但我相信藝術超越了...
[Agent] Leonardo da Vinci: 的確，親愛的米開朗基羅...

# agents 會自動討論幾輪後詢問你的意見
[Agent] Michelangelo: @User 你有什麼想法？

# 你可以隨時加入對話
> 我認為兩者都很重要，需要平衡
[You] User: 我認為兩者都很重要，需要平衡
[Agent] Leonardo da Vinci: 說得好...
[Agent] Michelangelo: 我同意...

# 查看歷史
> /history 5

# 離開
> /quit
[System] 感謝聊天！再見！
```

### 自動對話模式範例

自動對話模式讓 agents 在你發言後自動開始討論，模擬真實的群組對話體驗：

```bash
# 使用 --auto 選項啟動
$ python chat_cli.py --quick-start tech_team --language zh --auto

[System] 載入科技團隊場景...
[System] 已將 Alex Chen 加入聊天！
[System] 已將 Maya Rodriguez 加入聊天！
[System] 已將 Jordan Kim 加入聊天！

# 直接輸入你的想法
> 我們需要為移動用戶開發新功能
[You] User: 我們需要為移動用戶開發新功能

# agents 會自動開始討論（無需使用 /round）
[Agent] Alex Chen: 從技術角度來看...
[Agent] Maya Rodriguez: 我認為應該專注於...
[Agent] Jordan Kim: 兩個觀點都很有價值...
[Agent] Alex Chen: @Maya 你提到的使用者體驗很重要...
[Agent] Maya Rodriguez: 是的，而且我們應該...

# 討論幾輪後，agents 會詢問你的意見
[Agent] Jordan Kim: @User 你有什麼想法？

# 你隨時可以加入
> 我同意 Maya 的看法，應該以移動優先
[You] User: 我同意 Maya 的看法，應該以移動優先
[Agent] Maya Rodriguez: 太好了！那麼我們可以...

# 關閉自動模式
> /auto off
[System] 自動對話模式已關閉。
```

## 新功能說明

### 🎯 @ 提及功能
- 在訊息中使用 `@agent_name` 可以直接提及並觸發特定 agent 回應
- 支援名稱中有空格的 agent：`@"Agent Name"`
- agents 也會在對話中互相 @，使對話更自然
- agents 會在討論一段時間後 @ 你，邀請你參與討論

### 🤖 自動對話模式
- 開啟後，agents 會在你發送訊息後自動開始討論
- agents 會進行 2-3 輪的自動討論
- 每輪有 1-3 個 agents 隨機參與
- 未主動參與的 agents 也有 30% 機會隨機加入對話
- 討論後有 60% 機會會詢問你的意見

### 🌍 多語言支援
- 支援 5 種語言：中文（zh）、英文（en）、日文（ja）、西班牙文（es）、法文（fr）
- 使用 `--language` 選項啟動時設定，或使用 `/language` 指令切換
- agents 會自動用選定的語言回應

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
