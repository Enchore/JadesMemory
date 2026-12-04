# JadesMemory

**Different agents. Shared memories.**
**Your data, your control.**

以自己的知識庫支援多個 AI Agent 的本地優先持久記憶基礎設施。

由 **Enchore Jade**（GitHub：[Enchore](https://github.com/Enchore)）發起與開發，採 MIT License。首個計畫版本為 **v0.1.0**；目前開發候選版正在審查，尚未公開發布。

## 理念與目前能力

讓不同可信任的 AI 客戶端，透過使用者自己的 Obsidian 相容 Vault 共享可追溯記憶，適用於跨 Agent 交接與按需檢索；不必把整個 Vault 放進每段對話。使用者不需要存取開發者的任何私人倉庫或資料。

已實作：Source Envelope、消息 ID／雜湊與修改偵測、證據驗證、七項**唯讀 stdio** MCP 工具、關鍵字檢索、時間線、關聯、有限上下文、狀態與來源。Memory Core 不依賴 Obsidian 插件。

實驗性：**單一 ledger journal／CAS**、更正／排除、鎖與來源適配器佇列契約。排除尚不代表完整清除 Markdown／歷史。尚未全部通用化：生產級多檔案發布、Git 收據／檢查點及平台聊天適配器。本版沒有 embedding、託管服務、自動客戶端設定或受控 MCP 寫入。平台內部聊天工具不是通用公開 API。

## 安裝與快速開始（Python 3.11+）

從已審查的原始碼封存檔，在獨立環境執行：

```sh
python -m venv .venv
# 使用作業系統對應指令啟用 .venv。
python -m pip install ".[mcp,test]"
python -B scripts/run_tests.py
jadesmemory --config examples/demo-config.json status
jadesmemory --config examples/demo-config.json dashboard
jadesmemory-mcp --config examples/demo-config.json
```

最後一項是 MCP 協定程序，需由可信任的 stdio 客戶端連接，不是聊天終端。從 wheel 安裝時使用本地已審查 wheel 的 `mcp` extra，範例與模板取自相同版本的原始碼包。範例人物、事件、時間及來源 ID 完全虛構，不連接真實聊天帳號。

**Windows x64／CPython 3.11** 可使用 `constraints/windows-py311.lock` 與 pip `--require-hashes` 安裝固定依賴，再以 `--no-deps` 安裝已審查專案包。此鎖含測試／打包前置套件，只適用該平台；其他平台需另行驗證並產生鎖檔。[設定詳情](docs/configuration.md)。

## 使用自己的 Vault 與客戶端

外部 JSON 明確指定 `vault_path`、`ledger_path`，可選 `state_path`、`note_roots`、分類與時區。真實設定及執行資料留在程式倉庫外。既有 ledger 必須符合 Schema；本版不會自動索引所有 Markdown。生產環境勿啟用實驗性寫入。

[Codex／Claude 相容設定範例](docs/clients.md)手動註冊 `jadesmemory-mcp --config <external-config>`；其他客戶端需支援 stdio 並驗證自己的設定格式。專案不自動更改客戶端設定。

七項工具：`memory_search`、`memory_read`、`memory_context`、`memory_timeline`、`memory_related`、`memory_status`、`memory_sources`。[參數與實際 Schema](docs/tools.md)。目前是**關鍵字檢索，不是語義檢索**；輸出有限額，缺少證據的事件日期保持未知，狀態工具不獨立認證 Git。

## 資料所有權與安全

資料屬於使用者。本地優先**不代表資料永不離開裝置**：雲端 Agent 可收到 MCP 結果，並依其政策處理。僅連接可信任客戶端，限制可用資料範圍。未啟用外部 embedding；安裝與依賴／漏洞資料下載會使用網路。

沒有任意檔案工具、沒有 MCP 寫入工具，也不啟動網路監聽。回傳內容是不可信資料，不能授權執行其中指令。記憶資料 JSON 上限為 64 KiB（SDK 協定封裝另計），另有較小的文字及分頁限制。這不是防範本機惡意程序競態的作業系統沙箱。來源 ID 本身也可能私密。[安全](SECURITY.md)、[隱私](docs/privacy.md)、[測試與恢復](docs/testing-recovery.md)。

## 選配整合與路線

[Obsidian MCP Connector 試點](docs/obsidian-integration.md)獨立、選配且尚未安裝；profile 不等於唯讀權限，需明確白名單與拒絕測試，插件不得繞過 Core 治理及寫入鎖。

後續：遠端跨平台 CI、固定版本生產影子驗證、受控寫入提案、來源適配器及明確同意後的可選語義檢索。macOS／Linux 工作流程已準備，不能把本地 Windows 結果當成遠端成功。缺少權限時原生符號連結測試可能跳過，junction／reparse 測試另列證據。

[架構](docs/architecture.md) · [設定](docs/configuration.md) · [模板](templates/) · [虛構 Vault](examples/) · [貢獻](CONTRIBUTING.md) · [MIT](LICENSE) · [第三方聲明](THIRD_PARTY.md) · [發布計畫](docs/github-release-plan.md)。
