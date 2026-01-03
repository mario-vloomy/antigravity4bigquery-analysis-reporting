```mermaid
sequenceDiagram
    participant User
    participant Main as Workflow Script
    participant Planner as Planner Agent
    participant SQLGen as SQL Generator Agent
    participant BQ as BigQuery System
    participant Analyst as Data Analyst Agent
    participant ChartGen as Chart Generator Agent
    participant Reporter as Reporter Agent
    participant FS as File System

    User->>Main: 自然言語で依頼
    
    Note over Main: [1] 計画フェーズ
    Main->>Planner: 依頼内容を構造化
    Planner-->>Main: 分析プラン

    Note over Main: [2] データ抽出フェーズ
    Main->>SQLGen: プランを元にSQL作成
    SQLGen-->>Main: SQLクエリ

    Note over Main: [3] クエリ実行フェーズ
    Main->>System: SQL実行
    System-->>Main: CSVデータ

    Note over Main: [4] 分析・可視化フェーズ
    Main->>Analyst: CSVデータを分析
    Analyst-->>Main: インサイト（洞察）
    
    Main->>ChartGen: グラフ作成指示
    ChartGen-->>Main: 画像ファイルパス (.png)

    Note over Main: [5] レポート化フェーズ
    Main->>Reporter: 全情報を統合して執筆
    Reporter-->>Main: レポート本文 (Markdown)

    Note over Main: アーティファクト保存
    Main->>FileSys: .md 保存
    Main->>System: PDF変換 (xhtml2pdf)
    System->>FileSys: .pdf 保存
```