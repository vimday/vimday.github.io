"""Build the English and Simplified Chinese pages."""

import json
import re
from datetime import date
from hashlib import sha256
from html import escape
from pathlib import Path
from urllib.parse import urljoin, urlsplit

ROOT = Path(__file__).resolve().parents[1]
WORDMARK = (ROOT / "assets" / "brand.svg").read_text(encoding="utf-8").strip()
REPORT_CONTENT = ROOT / "content" / "research"
LEGAL_CONTENT = ROOT / "content" / "legal"
SITE_URL = "https://alphawink.com"
CONTACT = "hi@alphawink.com"
GITHUB = "https://github.com/vimday"
ROUTES = ("", "products/", "about/")
NAV_ROUTES = ("", "research/", "products/", "about/")
ENGINEERING_ROUTE = "engineering/"
LEGAL_ROUTES = ("privacy", "terms")
LEGAL_UPDATED = "2026-12-08"
SITE_UPDATED = "2026-12-16"
SECURITY_TXT_EXPIRES = "2027-12-01T00:00:00Z"
OG_IMAGE = "assets/og.png"
LOGO = "apple-touch-icon.png"
# Company profiles shown in the footer and listed as sameAs in structured data.
# Add the LinkedIn company page here once it exists.
ORG_PROFILES = (
    ("GitHub", "https://github.com/AlephTX"),
)
ADDRESS = {
    "streetAddress": "Hong Kong Industrial Building, 444-452 Des Voeux Road West",
    "addressLocality": "Sai Wan",
    "addressRegion": "Hong Kong",
    "addressCountry": "HK",
}
SITEMAP = {}
PROJECTS = (
    ("aleph", "aleph-tx", "AlephTX", "https://github.com/AlephTX/aleph-tx",
     "blob/main/docs/QUICKSTART.md", "commit/7d3e8e4e58b066eddd92a05bbd65b91ccab307cc", "tree/main/docs"),
    ("oasis", "oasis-agent", "Oasis Agent", "https://github.com/vimday/oasis-agent",
     "#quickstart", "commit/784d7b81343641407c232afe77556a3bc34a7109", "tree/main/docs"),
    ("movie", "alpha-movie", "Alpha Movie", "https://github.com/vimday/alpha-movie",
     "#跑通一部-12-秒短片的计划", "commit/32f2abdf222afcccf0bcd036f1f90ee4c5b23c26", "tree/main/docs"),
)
# Repository facts shown on Products. Refresh with `git rev-list --count origin/main`.
REPO_FACTS_AS_OF = "2026-12-16"
REPO_FACTS = {
    "aleph": {"commits": "770+", "since": "2026-02", "languages": "Rust · Go · Python", "license": "MIT"},
    "oasis": {"commits": "460+", "since": "2026-09", "languages": "Python · Solidity · Rust", "license": None},
    "movie": {"commits": None, "since": "2026-12", "languages": "Python · JavaScript", "license": "MIT"},
}
ASSETS = {
    path: f"{path}?v={sha256((ROOT / path).read_bytes()).hexdigest()[:10]}"
    for path in (
        "assets/site.css",
        "assets/brand.js",
        "assets/film.js",
        "feed.js",
        *(f"assets/film/alphawink-{lang}{suffix}.mp4"
          for lang in ("en", "zh") for suffix in ("", "-portrait")),
        "favicon.ico",
        "favicon-32x32.png",
        "favicon-96x96.png",
        "apple-touch-icon.png",
    )
}

COPY = {
    "en": {
        "nav": ("Home", "Research", "Products", "About"),
        "skip": "Skip to content",
        "nav_label": "Site navigation",
        "footer": {
            "summary": "Trading and filmmaking software, built in Hong Kong.",
            "contact": "Contact",
            "address_label": "Hong Kong address",
            "address": "Hong Kong Industrial Building, 444-452 Des Voeux Road West, Sai Wan, Hong Kong",
            "copyright": "© 2026 AlphaWink. All rights reserved.",
            "links": "Site information",
        },
        "not_found": {
            "title": "Page not found",
            "intro": "This address does not match a page on alphawink.com. It may have moved when we reorganised the site.",
            "home": "Go to the homepage",
            "products": "Products",
        },
        "legal": {
            "updated": "Last updated",
            "privacy": ("Privacy Policy", "How AlphaWink handles information from site visits and email inquiries."),
            "terms": ("Terms of Service", "The terms for using AlphaWink’s website, research and project materials."),
        },
        "research": {
            "archive": "Research archive",
            "archive_intro": "Investigations into trading, market structure and risk.",
            "back": "All research",
            "read": "Read the report",
            "updated": "Updated",
            "contents": "In this report",
            "moved": "This report is now part of the full investigation.",
        },
        "alpha": {
            "title_tag": "AlphaWink · Software for trading and film",
            "title": "AlphaWink builds tools for traders and filmmakers.",
            "lead": "Replay a market, check a trade on-chain, or edit a film.",
            "intro": "Explore AlephTX for market replay, Oasis Agent for on-chain research and risk checks, and Alpha Movie for short film production.",
            "film": {
                "name": "Inside AlphaWink",
                "watch": "Play Inside AlphaWink, 30 seconds",
                "image": "Layers of blue paper rise and fall like a market chart. A red sheet marks one moment.",
                "play": "Play cover animation",
                "pause": "Pause cover animation",
                "close": "Close film",
                "controls": ("Play", "Pause", "Mute", "Unmute", "Enter fullscreen", "Exit fullscreen", "Seek"),
                "retry": "Open the film directly",
                "credit": "Made with Alpha Movie",
                "transcript": "Film transcript",
                "description": "A 30-second look at market replay, on-chain risk checks and a frame-by-frame edit across three AlphaWink products.",
                "text": (
                    "A boat crosses the harbour. Its wake becomes a wave of paper. AlephTX replays the market in the order updates arrived. In this example, an order came in 68 milliseconds before the next quote.",
                    "A red glass block comes into focus. Oasis Agent checks a decision against a specific block. At block 21,304,626, the example order would raise exposure from 92 to 104, above the limit of 100. The order is held.",
                    "A strip of film unrolls. Alpha Movie brings the storyboard and the cut together for frame-by-frame review. The shots in this film appear on its timeline. Music fades as the AlphaWink name appears.",
                ),
            },
            "explore": "Explore",
            "browse": "All products",
            "contact": "Contact us",
            "featured": "Selected research",
            "method": "From market data to execution",
            "steps": (
                ("Capture market events", "Stream order books, trades and funding from decentralized venues.", "WebSocket feeds"),
                ("Archive the evidence", "Seal timestamped events, chain state and transaction receipts.", "Block hash · SHA-256"),
                ("Replay and simulate", "Rebuild liquidity in arrival order and test fills before trading.", "Arrival-ordered tapes"),
                ("Execute under limits", "Place supervised orders with separate keys, journals and a stop state.", "Risk gates · STOP"),
            ),
            "feed": "Research notes",
            "filters": {"all": "All", "markets": "Market mechanics", "data": "Robotics data", "tools": "Research methods"},
            "empty": "No notes in this category yet.",
            "source": "Original source",
            "risk": "What to watch",
        },
        "products": {
            "title": "Our products",
            "intro": "We use AlephTX and Oasis Agent to research and trade on-chain markets. We made our homepage film with Alpha Movie. All three projects are on GitHub.",
            "source": "View on GitHub",
            "start": "Quickstart",
            "changes": "Recent work",
            "commit": "View change",
            "facts_label": "Repository",
            "facts": ("Commits", "Since", "Languages", "License"),
            "docs": "Technical documentation",
            "roadmap": "Trading roadmap",
            "directions": (
                ("Now · Self-hosted", "AlephTX is MIT-licensed and Oasis Agent’s source is public on GitHub. Traders deploy them on their own servers and keep their own keys and funds."),
                ("Next · Hosted version", "We run the software in supervised live trading on our own accounts first. Once the strategies hold up, we plan a hosted version for individual traders."),
                ("Infrastructure", "We are moving capture and execution to cloud regions in Tokyo, close to venue servers. Event archives go to object storage, and replay runs on parallel compute workers."),
            ),
            "access_title": "Work with AlphaWink",
            "access_intro": "Running AlephTX or Oasis Agent yourself, or interested in the hosted version? Tell us which venues and data sources you need.",
            "access": "Contact the team",
            "aleph": {
                "short": "Replay order books and trades in the order they reached your strategy.",
                "topic": "Perpetual futures",
                "summary": "Market data capture, causal replay and supervised execution for perpetual futures venues, written in Rust and Go.",
                "architecture": {
                    "title": "Replay what the strategy could know",
                    "summary": "An analysis query wants a convenient view of market events. A simulation needs the order and timing in which each input became available, gaps included. AlephTX keeps a separate representation for each job.",
                    "detail": "The live path connects a Go WebSocket feeder to the Rust engine over versioned shared memory. A separate capture path records when each event arrived, seals raw files with SHA-256 manifests and produces Parquet partitions for queries and arrival-ordered tapes for replay.",
                    "steps": ("Go WebSocket feeder", "Versioned shared memory", "Rust strategy engine"),
                    "flow": "Live data path",
                    "links": (
                        ("IPC protocol", "https://github.com/AlephTX/aleph-tx/blob/main/docs/DUAL_TRACK_IPC.md"),
                        ("Data and replay design", "https://github.com/AlephTX/aleph-tx/blob/main/docs/QUANT_DATA_LAKEHOUSE.md"),
                    ),
                },
                "status": "MIT licensed",
                "capabilities": (
                    ("Record", "Capture depth, public trades and funding from Lighter, Hyperliquid, Arcus, Extended and other perpetuals venues on Tokyo hosts. Each sealed archive is read back and verified before the local copy is removed."),
                    ("Replay", "Admit events at the time they became available, advance passive queues with public trade prints and attribute fees, funding and post-fill markouts."),
                    ("Execute with supervision", "Orders pass a risk check and are journaled before dispatch. Exposure stays reserved until the venue confirms a terminal state."),
                ),
                "scope": "Supervised live mode covers Lighter market making with Hyperliquid hedges. Strategies are judged on continuous 10-hour windows, with parameters frozen before the sealed evaluation.",
                "recent": "Execution now runs WebSocket-first on Lighter and Hyperliquid, with a REST fallback, request-rate breakers and reconciliation for orders whose outcome is uncertain.",
            },
            "oasis": {
                "short": "Trace a trading decision to the block behind it and check risk before execution.",
                "topic": "On-chain evidence and risk",
                "summary": "On-chain research and execution with block-pinned evidence, deterministic replay and risk limits enforced outside the strategy.",
                "architecture": {
                    "title": "Make replay safe to retry",
                    "summary": "A worker can die after claiming a job. A chain reorganization can invalidate its inputs. The replay scheduler needs recovery from both while keeping stale results out of the evidence record.",
                    "detail": "Oasis Agent commits replay jobs and coverage state together in SQLite. Workers retry under fenced leases. Completion is idempotent, and chain reorganizations invalidate affected work. Retained provider payloads tie each replay to its original inputs.",
                    "steps": ("Block-pinned inputs", "SQLite replay queue", "Evidence report"),
                    "flow": "Replay data path",
                    "links": (
                        ("Queue and recovery design", "https://github.com/vimday/oasis-agent/blob/main/docs/verification/CYCLE_OUTBOX_20261114.md"),
                        ("Feature pipeline", "https://github.com/vimday/oasis-agent/blob/main/docs/architecture/LP_MARKET_FEATURE_PIPELINE.md"),
                    ),
                },
                "status": "Public repository",
                "capabilities": (
                    ("Reconstruct evidence", "Retain each provider response and replay from pinned chain state, including the exact pre-transaction state when it is available."),
                    ("Measure before trading", "On Base, BSC, Ethereum and Robinhood Chain, measure route depth and gas in read-only shadow runs, and inclusion latency from a Tokyo host."),
                    ("Gate execution", "Live canaries need explicit authorization and run within configured bounds. Journals keep receipts, recovery records and the STOP state."),
                ),
                "scope": "The quickstart runs an offline benchmark. Live runs, such as the bounded Base liquidity canary, need fresh evidence and operator approval. The capability index links each result to the evidence and conditions behind it.",
                "recent": "Recent work measured transaction inclusion latency on four chains from Tokyo and added Aerodrome concentrated-liquidity pools to Base route discovery.",
            },
            "movie": {
                "short": "Plan a short film shot by shot, review the cut and compare different openings.",
                "topic": "Short film production",
                "status": "MIT licensed",
                "summary": "Open-source tools for making AI short films, from the first storyboard to a frame-by-frame review of the final cut.",
                "architecture": {
                    "title": "One storyboard for the whole film",
                    "summary": "Two shots can share one take. A single shot can combine generated footage, recorded dialogue and a locally drawn screen. Alpha Movie keeps the edit and the list of material to produce in one JSON file.",
                    "detail": "For Inside AlphaWink we edited nine shots on a 720-frame timeline. The two language versions share the same animation and score. We can change the words on screen without making a new take.",
                    "steps": ("Storyboard", "Production plan", "Frame review"),
                    "flow": "From script to cut",
                    "links": (
                        ("Watch Inside AlphaWink", "../#film"),
                        ("Production guide", "https://github.com/vimday/alpha-movie/blob/main/docs/hybrid-production.md"),
                        ("Testing openings", "https://github.com/vimday/alpha-movie/blob/main/docs/audience-loop.md"),
                    ),
                },
                "capabilities": (
                    ("Plan", "Check dialogue timing, export subtitles and estimate the generation cost of each take before submitting anything."),
                    ("Review", "Step through an offline copy of the film one frame at a time. Mark a change against the exact shot and version."),
                    ("Compare", "Cut several openings against the same soundtrack, collect blind feedback and compare audience retention."),
                ),
                "scope": "The Python tools run locally. The sample storyboard needs no account or API key. Generating footage with an external service is optional and can incur charges.",
                "recent": "The first public release includes a 12-second example, a planner, an offline review page and tools for testing openings. We’re working toward a single workflow that also assembles the rough cut, mixes sound and exports different formats.",
            },
        },
        "about": {
            "title": "About AlphaWink",
            "intro": "We are a self-funded software company in Hong Kong. We build tools for on-chain trading, market research and short film production.",
            "company_title": "What we do",
            "company": (
                "We build software that captures order books, trades and chain state from decentralized markets, archives that data with verifiable hashes and replays it in the order it arrived. Traders use the replays to research liquidity and test execution before they risk capital.",
                "Our source code is public on GitHub. Traders deploy our products on their own infrastructure, with their own keys and funds. We run the same software in supervised live trading on our own accounts. Once the strategies hold up in live trading, we plan a hosted version for individual traders.",
                "We also build Alpha Movie, an open-source toolkit for planning and reviewing short films. We used it to make the film on our homepage.",
            ),
            "facts": (
                ("Company", "AlphaWink"),
                ("Based in", "Hong Kong"),
                ("Funding", "Self-funded"),
                ("Products", "AlephTX · Oasis Agent · Alpha Movie"),
                ("Contact", CONTACT),
            ),
            "facts_label": "Company facts",
            "founder": "Founder · Neo",
            "founder_intro": "I lead engineering at AlphaWink. Before AlphaWink, I built embodied AI data platforms and AI infrastructure, including workflows that turn multimodal robot data into datasets teams can validate and reuse.",
            "scope": "AlphaWink builds trading software and publishes technical research. AlphaWink does not operate an exchange, hold customer assets, manage funds on behalf of others or provide investment advice.",
            "contact": "Contact AlphaWink",
            "github": "GitHub profile",
            "work_areas": (
                ("Data platforms",
                 "Video and sensor records can each look valid and still disagree. I built quality checks for each stream and for consistency across modalities.",
                 "Automated rules covered repeatable checks. I used sampling to review what the rules could miss and kept the inspection results traceable for dataset delivery."),
                ("AI infrastructure",
                 "Automated labeling needs to support both streaming video and batch inference. I used model versioning and idempotent execution to make reruns predictable.",
                 "I used resource isolation and rate limits to manage contention. The tradeoff was how much batch work to admit while giving streaming tasks enough capacity."),
                ("Workflow graph engine",
                 "I built a graph engine from scratch for robot data processing. Each step is a node that declares which steps must finish before it can run.",
                 "The node boundary is a tradeoff. Smaller steps are easier to reuse and inspect, and a finer graph has more dependencies to maintain."),
                ("Advertising platform",
                 "I developed Go services for budget and order workflows, using gRPC for service interfaces and MySQL for business state.",
                 "I worked on real-time status tracking and retries for failed synchronization. Retrying helps restore visibility, and repeated updates have to preserve a consistent order state."),
            ),
            "work": "Engineering experience",
            "notes": "Engineering notes",
            "projects": "See system designs",
            "moved": "Neo’s engineering experience",
            "tools": "Daily tools",
            "stack": (
                ("Coding agents", "Codex · Claude Code · MCP"),
                ("Terminal", "Herdr · Neovim · Linux · Git"),
                ("Systems", "Go · Rust · Python · Kubernetes · Docker"),
            ),
        },
    },
    "zh": {
        "nav": ("首页", "研究", "产品", "关于"),
        "skip": "跳到正文",
        "nav_label": "网站导航",
        "footer": {
            "summary": "在香港开发交易与短片制作工具。",
            "contact": "联系邮箱",
            "address_label": "香港地址",
            "address": "香港西环德辅道西444-452号香港工业大厦",
            "copyright": "© 2026 AlphaWink. 保留所有权利。",
            "links": "站点信息",
        },
        "not_found": {
            "intro": "这个地址没有对应的页面，可能在网站调整时已经移动。",
            "home": "中文首页",
        },
        "legal": {
            "updated": "最后更新",
            "privacy": ("隐私政策", "AlphaWink 如何处理网站访问和邮件联系涉及的信息。"),
            "terms": ("服务条款", "适用于 AlphaWink 网站、研究与项目资料的使用条款。"),
        },
        "research": {
            "archive": "研究归档",
            "archive_intro": "关于交易、市场结构和风险的深度研究。",
            "back": "全部研究",
            "read": "阅读全文",
            "updated": "更新于",
            "contents": "本文目录",
            "moved": "这篇报告已并入完整研究。",
        },
        "alpha": {
            "title_tag": "AlphaWink · 交易与短片制作工具",
            "title": "AlphaWink 为交易者和创作者开发软件。",
            "lead": "<span>回放行情，</span><span>核对链上风险，</span><span>逐帧审看一部短片。</span>",
            "intro": "用 AlephTX 回放行情，借助 Oasis Agent 追溯链上证据、检查交易风险，用 Alpha Movie 制作短片。",
            "film": {
                "name": "走进 AlphaWink",
                "watch": "播放《走进 AlphaWink》，时长 30 秒",
                "image": "蓝色纸张起伏如行情曲线，一页朱红标出其中一刻。",
                "play": "播放封面动画",
                "pause": "暂停封面动画",
                "close": "关闭影片",
                "controls": ("播放", "暂停", "静音", "取消静音", "进入全屏", "退出全屏", "播放进度"),
                "retry": "直接打开影片",
                "credit": "由 Alpha Movie 制作",
                "transcript": "影片文字版",
                "description": "30 秒认识三款产品，从回放行情、核对链上风险，到逐帧审看这支短片。",
                "text": (
                    "帆船驶过海面，水波化成层叠的纸页。AlephTX 按行情抵达的顺序回放市场。示例中，订单先到，68 毫秒后才收到下一笔报价。",
                    "一枚红色玻璃方块落入画面。Oasis Agent 回到指定区块核对风险。示例中，在区块 21,304,626 下单会让敞口从 92 升到 104，超过 100 的限额。系统拦下了这笔订单。",
                    "胶片展开。Alpha Movie 把分镜和成片放在同一条时间轴上，方便逐帧审看。短片里的镜头再次出现。画面落在 AlphaWink 字标上，音乐淡出。",
                ),
            },
            "explore": "了解",
            "browse": "全部产品",
            "contact": "联系我们",
            "featured": "研究选读",
            "method": "从行情数据到执行",
            "steps": (
                ("实时采集", "持续采集去中心化市场的订单簿、公开成交与资金费率。", "WebSocket 行情"),
                ("归档证据", "封存带时间戳的事件、链上状态和交易回执。", "区块哈希 · SHA-256"),
                ("回放与模拟", "按数据到达顺序还原流动性，在交易前检验成交假设。", "按到达顺序记录"),
                ("受控执行", "以分离的密钥、执行日志和停止状态下单。", "风控闸门 · STOP"),
            ),
            "feed": "研究笔记",
            "filters": {"all": "全部", "markets": "市场机制", "data": "机器人数据", "tools": "研究方法"},
            "empty": "这个分类还没有笔记。",
            "source": "原始来源",
            "risk": "需要留意",
        },
        "products": {
            "title": "我们的产品",
            "intro": "我们用 AlephTX 和 Oasis Agent 研究链上市场、执行交易，也用 Alpha Movie 制作了首页短片。三个项目的源代码都在 GitHub 公开。",
            "source": "GitHub 源码",
            "start": "快速开始",
            "changes": "近期更新",
            "commit": "查看提交",
            "facts_label": "代码仓库",
            "facts": ("提交", "始于", "语言", "许可"),
            "docs": "技术文档",
            "roadmap": "交易系统路线图",
            "directions": (
                ("现在 · 自主部署", "AlephTX 采用 MIT 许可，Oasis Agent 的源代码在 GitHub 公开。交易者部署在自己的服务器上，密钥和资金由自己掌管。"),
                ("下一步 · 托管版本", "我们先用自有账户在监督下实盘运行这些软件。策略经过实盘检验后，再推出面向个人交易者的托管版本。"),
                ("基础设施", "行情采集与执行将迁到东京的云区域，靠近交易平台的服务器。事件归档存入对象存储，回放在并行计算节点上运行。"),
            ),
            "access_title": "与 AlphaWink 联系",
            "access_intro": "如果你在自己部署 AlephTX 或 Oasis Agent，或对托管版本感兴趣，欢迎告诉我们你需要哪些交易平台和数据源。",
            "access": "联系团队",
            "aleph": {
                "short": "按行情到达策略的先后顺序，回放订单簿和成交记录。",
                "topic": "永续合约",
                "summary": "面向永续合约平台的行情采集、因果回放与受监督执行，核心由 Rust 和 Go 实现。",
                "architecture": {
                    "title": "只回放策略当时能看到的数据",
                    "summary": "分析查询需要易用的数据视图，模拟则要还原每条输入对策略可见的时点和顺序，采集缺口也要保留。AlephTX 为两种用途各保留一份数据表示。",
                    "detail": "实时链路中，Go 行情进程通过版本化共享内存向 Rust 引擎供数。独立的采集链路记录每个事件的到达时间，用 SHA-256 清单封存原始文件，再分别生成供查询的 Parquet 分区和按到达顺序排列的回放文件。",
                    "steps": ("Go WebSocket 行情进程", "版本化共享内存", "Rust 策略引擎"),
                    "flow": "实时数据链路",
                    "links": (
                        ("进程间通信协议", "https://github.com/AlephTX/aleph-tx/blob/main/docs/DUAL_TRACK_IPC.md"),
                        ("数据与回放设计", "https://github.com/AlephTX/aleph-tx/blob/main/docs/QUANT_DATA_LAKEHOUSE.md"),
                    ),
                },
                "status": "MIT 许可",
                "capabilities": (
                    ("采集", "在东京主机上采集 Lighter、Hyperliquid、Arcus、Extended 等永续平台的盘口深度、公开成交与资金费率。每份封存归档都先回读校验，再删除本地副本。"),
                    ("回放", "按事件实际可用的时间放行，用公开成交推进被动挂单队列，再核算手续费、资金费与成交后的价格偏移。"),
                    ("受监督执行", "订单在发出前先通过风控检查并写入日志。直到交易平台确认终态，相应敞口才会释放。"),
                ),
                "scope": "受监督实盘模式覆盖 Lighter 做市与 Hyperliquid 对冲。策略按连续 10 小时窗口评估，封存评估前先冻结参数。",
                "recent": "Lighter 与 Hyperliquid 的执行改为优先走 WebSocket，保留 REST 兜底，并加入请求频率熔断，以及对结果不确定订单的对账。",
            },
            "oasis": {
                "short": "回到决策依据的链上区块，核对证据，在执行前检查风险。",
                "topic": "链上证据与风控",
                "summary": "链上研究与执行：固定区块的证据、可复现的回放，以及在策略之外独立执行的风控限制。",
                "architecture": {
                    "title": "让回放在失败后安全重试",
                    "summary": "工作进程可能在领取任务后退出，链重组也可能让输入失效。回放调度既要能恢复任务，也要防止过期结果被写入证据记录。",
                    "detail": "Oasis Agent 在同一个 SQLite 事务中提交回放任务和覆盖状态。工作进程通过带校验的租约重试，重复完成操作保持幂等，遇到链重组则使受影响的任务失效。每次回放都能追溯到留存的原始数据响应。",
                    "steps": ("固定区块的输入", "SQLite 回放队列", "证据报告"),
                    "flow": "回放数据链路",
                    "links": (
                        ("队列与恢复设计", "https://github.com/vimday/oasis-agent/blob/main/docs/verification/CYCLE_OUTBOX_20261114.md"),
                        ("特征数据管线", "https://github.com/vimday/oasis-agent/blob/main/docs/architecture/LP_MARKET_FEATURE_PIPELINE.md"),
                    ),
                },
                "status": "公开仓库",
                "capabilities": (
                    ("还原证据", "保留每个数据源的原始响应，按固定的链上状态回放。有条件时精确恢复交易前状态。"),
                    ("先测量再交易", "在 Base、BSC、Ethereum 和 Robinhood Chain 上，以只读影子运行测量路由深度与 gas，并从东京主机实测进块时延。"),
                    ("审核后执行", "小范围实盘验证需要明确授权，并在配置的限制内运行。日志保留回执、恢复记录和停止状态。"),
                ),
                "scope": "快速开始可以离线运行基准案例。实盘运行（例如有边界的 Base 流动性验证）需要当期证据与操作者批准。能力索引列出每项结论对应的证据和条件。",
                "recent": "近期从东京实测了四条链的交易进块时延，并把 Aerodrome 集中流动性池加入 Base 的路由发现。",
            },
            "movie": {
                "short": "把剧本拆成分镜，逐帧审片，再请观众盲看几个不同的开场。",
                "topic": "短片制作",
                "status": "MIT 开源",
                "summary": "面向 AI 短片的开源制作工具。从剧本、分镜、取材计划到逐帧审片，整部片子共用一条时间轴。",
                "architecture": {
                    "title": "一份分镜，贯穿整部短片",
                    "summary": "两个镜头可以共用一条素材，一个镜头也可以由生成画面、单独录制的对白和本地绘制的屏幕组成。Alpha Movie 用一份 JSON 分镜记录剪辑顺序和每个镜头需要的素材。",
                    "detail": "首页的《走进 AlphaWink》有 9 个镜头、720 帧。中英文版共用动画和配乐。修改屏幕上的一句话，只需重新排字，无须重新取材。",
                    "steps": ("剧本分镜", "取材计划", "逐帧审片"),
                    "flow": "短片制作流程",
                    "links": (
                        ("观看《走进 AlphaWink》", "../#film"),
                        ("分镜与后期手册", "https://github.com/vimday/alpha-movie/blob/main/docs/hybrid-production.md"),
                        ("试剪与复盘手册", "https://github.com/vimday/alpha-movie/blob/main/docs/audience-loop.md"),
                    ),
                },
                "capabilities": (
                    ("规划取材", "核对台词时长、导出字幕，提交生成任务前就能按每条素材估算费用。"),
                    ("逐帧审片", "用离线审片页逐帧查看成片，批注会指向具体的镜头和版本。"),
                    ("比较开场", "沿用同一条音轨试剪不同开场，收集匿名反馈，比较观众留存。"),
                ),
                "scope": "Python 工具在本地运行。示例分镜无需账号或密钥就能跑通。创作者可以自行选择外部生成服务，使用这些服务可能产生费用。",
                "recent": "首个公开版本包含 12 秒短片示例、取材规划、离线审片和开场盲测工具。接下来，我们计划把自动粗剪、混音和多画幅导出也接到这条时间轴上。",
            },
        },
        "about": {
            "title": "关于 AlphaWink",
            "intro": "AlphaWink 是一家由创始团队自筹资金运营的香港软件公司。我们为链上交易、市场研究和短片制作开发工具。",
            "company_title": "我们做什么",
            "company": (
                "我们开发的软件从去中心化市场采集订单簿、成交和链上状态，用可校验的哈希归档，再按数据实际到达的顺序回放。交易者用这些回放研究流动性，在投入资金前检验执行方案。",
                "我们的源代码在 GitHub 公开。交易者把产品部署在自己的基础设施上，使用自己的密钥和资金。我们也用自有账户在监督下实盘运行同一套软件。策略经过实盘检验后，我们计划推出面向个人交易者的托管版本。",
                "我们还开发了开源短片制作工具 Alpha Movie，供创作者规划分镜、逐帧审片。首页的介绍短片就是用它制作的。",
            ),
            "facts": (
                ("公司", "AlphaWink"),
                ("所在地", "香港"),
                ("资金", "自筹资金"),
                ("产品", "AlephTX · Oasis Agent · Alpha Movie"),
                ("联系", CONTACT),
            ),
            "facts_label": "公司信息",
            "founder": "创始人 · Neo",
            "founder_intro": "我负责 AlphaWink 的工程。此前，我搭建过具身智能数据平台与 AI 基础设施，包括将多模态机器人数据处理成可校验、可复用的数据集。",
            "scope": "AlphaWink 开发交易软件并发布技术研究。AlphaWink 不运营交易所，不托管客户资产，不提供代客资金管理，也不提供投资建议。",
            "contact": "联系 AlphaWink",
            "github": "GitHub 主页",
            "work_areas": (
                ("数据平台",
                 "机器人视频和传感器记录可能各自正常，合在一起却对不上。我把质检拆成视频检查、传感器检查和跨模态一致性检查。",
                 "用自动化规则覆盖可重复检查的问题，用抽检补足规则覆盖不到的情况。交付数据集时保留可追溯的质检结果。"),
                ("AI 基础设施",
                 "自动标注既要处理流式视频，也要承载批量推理。我用模型版本管理和幂等执行，让同一批任务重跑时的行为可预期。",
                 "通过资源隔离和限流控制竞争。取舍在于允许多少批量任务并发，同时为流式任务留够资源。"),
                ("图流程引擎",
                 "我从零搭建了面向机器人数据处理的图流程引擎。每个处理步骤都是一个节点，显式声明哪些步骤完成后自己才能运行。",
                 "节点划得细，处理逻辑更容易复用和定位，编排层要维护的依赖也更多。节点粒度是这里的设计取舍。"),
                ("广告平台",
                 "我用 Go 开发预算与订单相关的后端服务，用 gRPC 定义服务接口，在 MySQL 中建模业务状态。",
                 "我参与了实时状态跟踪和同步失败后的重试。重试有助于补齐状态更新，重复处理时仍要保持订单状态一致。"),
            ),
            "work": "工程经历",
            "notes": "工程笔记",
            "projects": "查看产品架构",
            "moved": "Neo 的工程经历",
            "tools": "日常工具",
            "stack": (
                ("编程 Agent", "Codex · Claude Code · MCP"),
                ("终端环境", "Herdr · Neovim · Linux · Git"),
                ("系统开发", "Go · Rust · Python · Kubernetes · Docker"),
            ),
        },
    },
}


def read_notes():
    notes = json.loads((ROOT / "opportunities.json").read_text(encoding="utf-8"))
    ids = set()
    for number, entry in enumerate(notes, 1):
        entry.setdefault("id", f"note-{number}")
        slug = entry["id"]
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", slug) or slug in ids:
            raise ValueError("Invalid or duplicate research note ID")
        ids.add(slug)
        date.fromisoformat(entry["date"])
        if entry["category"] not in ("markets", "data", "tools"):
            raise ValueError(f"Invalid category for {slug}")
        url = urlsplit(entry["source"])
        if url.scheme != "https" or not url.hostname or url.username or url.password:
            raise ValueError(f"Invalid source URL for {slug}")
        for locale in COPY:
            for field in ("title", "summary", "risk"):
                if not entry[locale][field].strip():
                    raise ValueError(f"Empty {field} for {slug} ({locale})")
    return sorted(notes, key=lambda note: note["date"], reverse=True)


def read_reports():
    reports = json.loads((REPORT_CONTENT / "index.json").read_text(encoding="utf-8"))
    ids = set()
    for report in reports:
        slug = report["id"]
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", slug) or slug in ids:
            raise ValueError(f"Invalid or duplicate report ID: {slug}")
        ids.add(slug)
        published = date.fromisoformat(report["date"])
        if "updated" in report and date.fromisoformat(report["updated"]) < published:
            raise ValueError(f"Update precedes publication: {slug}")
        for locale in COPY:
            for field in ("title", "summary", "topic"):
                if not report[locale][field].strip():
                    raise ValueError(f"Empty {field} for {slug} ({locale})")
    for report in reports:
        if "redirect" in report:
            previous = report["redirect"]["from"]
            if previous in ids or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", previous):
                raise ValueError(f'Invalid previous report ID: {previous}')
            ids.add(previous)
    if sum(report.get("featured") is True for report in reports) > 1:
        raise ValueError("Only one report can be featured on the homepage")
    return sorted(reports, key=lambda report: report["date"], reverse=True)


def report_path(report):
    return f'research/{report["id"]}/'


def report_meta(report, locale):
    topic = escape(report[locale]["topic"])
    day = report["date"]
    return f'<div class="report-meta"><span>{topic}</span><time datetime="{day}">{day}</time></div>'


def icon(name, size=20):
    """One stroke weight for the site and player controls."""
    shapes = {
        "play": '<path d="M6 4.8a1 1 0 0 1 1.5-.86l12 7.2a1 1 0 0 1 0 1.72l-12 7.2a1 1 0 0 1-1.5-.86Z" fill="currentColor" stroke="none"/>',
        "pause": '<path d="M6 4h4v16H6zM14 4h4v16h-4z" fill="currentColor" stroke="none"/>',
        "film": '<rect x="2" y="4" width="20" height="16" rx="2"/><path d="M6 4v16M18 4v16M2 9h4m-4 6h4m12 0h4m-4-6h4M6 12h12"/>',
        "close": '<path d="M5 5l14 14M19 5 5 19"/>',
        "sound": '<path d="M3 9h4l5-4v14l-5-4H3zM16 8q4 4 0 8M19 5q7 7 0 14"/>',
        "mute": '<path d="M3 9h4l5-4v14l-5-4H3zM16 9l6 6m0-6-6 6"/>',
        "full": '<path d="M4 10V4h6m4 0h6v6M4 14v6h6m4 0h6v-6"/>',
        "exit": '<path d="M10 4v6H4m10-6v6h6M4 14h6v6m4 0v-6h6"/>',
        "arrow": '<path d="M3 12h17m-7-7 7 7-7 7"/>',
        "up": '<path d="M12 20V4m-7 7 7-7 7 7"/>',
        "aleph": '<path d="M2 8c7 0 8-8 14-4l6 4M2 12c7 0 8-8 14-4l6 4M2 16c7 0 8-8 14-4l6 4M2 20c7 0 8-8 14-4l6 4"/>',
        "oasis": '<path d="M2 7l10-5 10 5-10 5ZM2 12l10 5 10-5M2 17l10 5 10-5"/>',
        "movie": '<rect x="2" y="5" width="20" height="14" rx="2"/><path d="M7 5v14M17 5v14M2 10h5M2 14h5m10-4h5m-5 4h5"/>',
    }
    return (f'<svg class="i-{name}" width="{size}" height="{size}" viewBox="0 0 24 24" '
            'fill="none" stroke="currentColor" stroke-width="1.65" stroke-linecap="round" '
            f'stroke-linejoin="round" aria-hidden="true">{shapes[name]}</svg>')


def film_figure(locale, root, here):
    film = COPY[locale]["alpha"]["film"]
    media = f"{root}assets/film"
    wide = root + ASSETS[f"assets/film/alphawink-{locale}.mp4"]
    portrait = root + ASSETS[f"assets/film/alphawink-{locale}-portrait.mp4"]
    transcript = "".join(f"<p>{escape(line)}</p>" for line in film["text"])
    cues = "".join(
        f'<button type="button" data-time="{start}">{name}</button>'
        for start, (_, _, name, *_) in zip((2, 10, 18), PROJECTS, strict=True)
    )
    end_links = "".join(
        f'<a href="{here}products/#{slug}">{name} {icon("arrow", 15)}</a>'
        for _, slug, name, *_ in PROJECTS
    )
    play, pause, mute, sound, full, leave, seek = film["controls"]
    return f"""
      <figure class="film" id="film">
        <div class="stage">
          <picture>
            <source media="(max-width: 40rem)" srcset="{media}/paper-narrow.webp">
            <img src="{media}/paper-wide.webp" alt="{film["image"]}" width="1920" height="1080" fetchpriority="high">
          </picture>
          <video class="ambient" muted loop playsinline preload="none" aria-hidden="true"
                 data-wide="{media}/paper-wide.mp4" data-small="{media}/paper-narrow.mp4"></video>
          <a class="watch-film" href="{wide}"
             data-portrait="{portrait}" aria-label="{film["watch"]}">
            <span class="play-mark">{icon("play", 26)}</span>
            <span class="film-name">{film["name"]}</span>
            <span class="duration">0:30</span>
          </a>
          <button type="button" class="loop-toggle" hidden data-play="{film["play"]}" data-pause="{film["pause"]}">
            {icon("play", 18)}{icon("pause", 18)}
          </button>
        </div>
        <figcaption>
          <a href="{here}products/#alpha-movie">{icon("film", 17)} {film["credit"]}</a>
          <details>
            <summary>{film["transcript"]}</summary>
            {transcript}
          </details>
        </figcaption>
      </figure>
      <dialog class="cinema" aria-label="{film["name"]}">
        <div class="player">
          <video controls playsinline preload="none" aria-label="{film["name"]}"></video>
          <div class="theatre-head">
            <span>{film["name"]}</span>
            <button type="button" class="dismiss" aria-label="{film["close"]}" autofocus>{icon("close", 25)}</button>
          </div>
          <button type="button" class="resume" aria-label="{play}">{icon("play", 32)}</button>
          <div class="transport">
            <div class="track">
              <div class="scrub-preview" hidden><span></span></div>
              <input type="range" aria-label="{seek}" min="0" max="30" step="0.1" value="0">
            </div>
            <div class="controls">
              <button type="button" class="playback" aria-label="{play}" data-alt="{pause}">{icon("play")}{icon("pause")}</button>
              <time>0:00</time><span class="total">/ 0:30</span>
              <div class="chapters">{cues}</div>
              <button type="button" class="volume" aria-label="{mute}" data-alt="{sound}">{icon("sound")}{icon("mute")}</button>
              <button type="button" class="fullscreen" aria-label="{full}" data-alt="{leave}">{icon("full")}{icon("exit")}</button>
            </div>
          </div>
          <nav class="next-products" aria-label="{COPY[locale]["nav"][2]}" hidden>{end_links}</nav>
          <a class="film-error" href="{wide}" hidden>{film["retry"]} ↗</a>
        </div>
      </dialog>
      <script src="{root}{ASSETS["assets/film.js"]}" defer></script>"""


def home_products(locale, root, here):
    copy = COPY[locale]
    entries, pictures = [], []
    for index, (key, slug, name, *_) in enumerate(PROJECTS):
        link = f"{here}products/#{slug}"
        image = f'<img src="{root}assets/film/{slug}.webp" width="1376" height="768" alt="" loading="lazy">'
        entries.append(f"""
          <details name="projects"{" open" if index == 0 else ""}>
            <summary>{icon(key, 28)}<h3>{name}</h3></summary>
            <div>
              {image}
              <p>{copy["products"][key]["short"]}</p>
              <a class="text-link" href="{link}">{copy["alpha"]["explore"]} {name} {icon("arrow")}</a>
            </div>
          </details>""")
        pictures.append(f'<a href="{link}" aria-label="{name}">{image}</a>')
    return f"""
    <section class="home-products section" aria-labelledby="products-title">
      <div class="section-header">
        <h2 id="products-title">{copy["nav"][2]}</h2>
        <a class="text-link" href="{here}products/">{copy["alpha"]["browse"]} {icon("arrow")}</a>
      </div>
      <div class="showcase">
        <div class="project-list">{"".join(entries)}
        </div>
        <div class="exhibit">{"".join(pictures)}</div>
      </div>
    </section>"""


def home(locale, root, here, notes, reports):
    copy = COPY[locale]["alpha"]
    research = COPY[locale]["research"]
    lead = next((r for r in reports if r.get("featured")), None)
    selection = [lead] if lead else []
    selection.extend(r for r in reports if r is not lead)
    stories = "".join(f"""
        <a href="{here}{report_path(report)}">
          <div class="cover"><img src="{root}assets/prints/{report["id"]}.webp" alt="" width="880" height="580" loading="lazy"></div>
          {report_meta(report, locale)}
          <h3>{escape(report[locale]["title"])}</h3>
        </a>""" for report in selection[:3])
    note_ids = " ".join(note["id"] for note in notes)
    return f"""
    <section class="home-hero" aria-labelledby="title">
      <div class="home-intro">
        <h1 id="title">{copy["title"]}</h1> <p>{copy["lead"]}</p>
      </div>{film_figure(locale, root, here)}
    </section>{home_products(locale, root, here)}
    <section class="section home-feature" id="reports" aria-labelledby="reports-title">
      <div class="section-header">
        <h2 id="reports-title">{copy["featured"]}</h2>
        <a class="text-link" href="{here}research/">{research["back"]} {icon("arrow")}</a>
      </div>
      <div class="stories">{stories}
      </div>
    </section>
    <script src="{root}{ASSETS["feed.js"]}" data-home-notes="{escape(note_ids, quote=True)}" defer></script>"""


def research_archive(reports, notes, locale):
    copy = COPY[locale]["research"]
    root = "../../" if locale == "zh" else "../"
    entries = "".join(f"""
      <article class="report-entry">
        <img class="report-print" src="{root}assets/prints/{report["id"]}.webp" alt="" width="880" height="580" loading="lazy">
        {report_meta(report, locale)}
        <h2><a href="../{report_path(report)}">{escape(report[locale]["title"])}</a></h2>
        <p>{escape(report[locale]["summary"])}</p>
      </article>""" for report in reports)
    notes_copy = COPY[locale]["alpha"]
    notes_link = f'<a class="text-link" href="#feed">{notes_copy["feed"]} <span aria-hidden="true">↓</span></a>' if notes else ""
    intro = page_intro(copy["archive"], copy["archive_intro"], extra=notes_link)
    return intro + f'<div class="research-archive">{entries}</div>' + research_notes(locale, root, notes, notes_copy)


def report_body(report, locale):
    copy = COPY[locale]["research"]
    fields = report[locale]
    root = "../../../" if locale == "zh" else "../../"
    body = (REPORT_CONTENT / report["id"] / f"{locale}.html").read_text(encoding="utf-8")
    body = body.replace('src="/assets/', f'src="{root}assets/')
    headings = re.findall(r'<h2 id="([a-z0-9-]+)">([^<]+)</h2>', body)
    anchors = dict(headings)
    if "redirect" in report and report["redirect"]["section"] not in anchors:
        raise ValueError(f'Missing redirect heading for {report["id"]} ({locale})')
    if "receipt" in report and "cost" not in anchors:
        raise ValueError(f'Missing receipt cost heading for {report["id"]} ({locale})')
    contents = "".join(f'<li><a href="#{anchor}">{title}</a></li>' for anchor, title in headings)
    updated = ""
    if "updated" in report:
        day = report["updated"]
        updated = f'<p class="report-updated">{copy["updated"]} <time datetime="{day}">{day}</time></p>'
    return f"""
    <article class="report" aria-labelledby="title">
      <header class="report-intro">
        <a class="text-link report-back" href="../"><span aria-hidden="true">←</span> {copy["back"]}</a>
        {report_meta(report, locale)}
        <h1 id="title">{escape(fields["title"])}</h1>
        <p class="report-deck">{escape(fields["summary"])}</p>{updated}
      </header>
      <div class="report-layout">
        <nav class="report-toc" aria-labelledby="contents-title">
          <p id="contents-title">{copy["contents"]}</p>
          <ul>{contents}</ul>
        </nav>
        <div class="report-prose">
          <img class="report-cover" src="{root}assets/prints/{report["id"]}.webp" width="880" height="580" alt="">
{body}
          <div class="report-end"><a class="text-link" href="../"><span aria-hidden="true">←</span> {copy["back"]}</a></div>
        </div>
      </div>
    </article>"""


def render_notes(notes, locale, copy):
    filters = copy["filters"]
    cards = []
    for entry in notes:
        slug = entry["id"]
        category = entry["category"]
        day = escape(entry["date"])
        source = escape(entry["source"], quote=True)
        note = {key: escape(value) for key, value in entry[locale].items()}
        cards.append(f"""
      <article class="note-card" id="{slug}" data-category="{category}">
        <div class="note-meta"><time datetime="{day}">{day}</time><span>{filters[category]}</span></div>
        <div class="note-content">
          <h3>{note["title"]}</h3>
          <p>{note["summary"]}</p>
          <p class="risk"><strong>{copy["risk"]}</strong> {note["risk"]}</p>
          <a class="text-link" href="{source}">{copy["source"]} <span aria-hidden="true">↗</span></a>
        </div>
      </article>""")
    return "".join(cards)


def research_notes(locale, root, notes, copy):
    if not notes:
        return ""
    categories = {entry["category"] for entry in notes}
    filters = "\n".join(
        f'        <button type="button" data-filter="{key}" aria-pressed="{str(key == "all").lower()}">{label}</button>'
        for key, label in copy["filters"].items()
        if key == "all" or key in categories
    )
    return f"""
    <section class="section" id="feed" aria-labelledby="feed-title">
      <div class="section-header">
        <h2 id="feed-title">{copy["feed"]}</h2>
        <div id="filters" class="filters" role="group" aria-label="{copy["feed"]}" hidden>
{filters}
        </div>
      </div>
      <div id="notes" class="note-index">{render_notes(notes, locale, copy)}
      </div>
      <p id="empty" class="empty" hidden>{copy["empty"]}</p>
    </section>
    <script src="{root}{ASSETS["feed.js"]}" defer></script>"""


def page_intro(title, intro, eyebrow="", extra="", *, masthead=False):
    label = f'<p class="kicker">{eyebrow}</p>' if eyebrow else ""
    classes = "page-intro masthead" if masthead else "page-intro"
    return f"""
    <section class="{classes}" aria-labelledby="title">
      {label}
      <h1 id="title">{title}</h1>
      <p class="intro">{intro}</p>
      {extra}
    </section>"""


def products(locale, root):
    copy = COPY[locale]["products"]
    process = COPY[locale]["alpha"]
    sequence = "".join(
        f'<li><h3>{title}</h3><p>{description}</p><span>{detail}</span></li>'
        for title, description, detail in process["steps"]
    )
    cards = []
    for key, slug, name, repo, start, recent, docs in PROJECTS:
        fields = copy[key]
        architecture = fields["architecture"]
        quickstart = repo + start if start.startswith("#") else f"{repo}/{start}"
        stages = "".join(f"<li>{stage}</li>" for stage in architecture["steps"])
        design_links = "\n".join(
            f'              <a class="text-link" href="{url}">{label} <span aria-hidden="true">↗</span></a>'
            for label, url in architecture["links"]
        )
        capabilities = "".join(
            f"<div><dt>{escape(title)}</dt><dd>{escape(detail)}</dd></div>"
            for title, detail in fields["capabilities"]
        )
        repo_facts = REPO_FACTS[key]
        fact_values = (repo_facts["commits"], repo_facts["since"], repo_facts["languages"], repo_facts["license"])
        facts = "".join(
            f"<div><dt>{label}</dt><dd>{escape(value)}</dd></div>"
            for label, value in zip(copy["facts"], fact_values)
            if value
        )
        cards.append(f"""
      <article class="product" id="{slug}" aria-labelledby="{slug}-title">
        <header class="product-heading">
          <h2 id="{slug}-title">{name}</h2>
          <img class="product-plate" src="{root}assets/film/{slug}.webp" width="1376" height="768" loading="lazy" alt="">
          <p>{escape(fields["summary"])}</p>
          <dl class="repo-facts" aria-label="{copy["facts_label"]} · {name} · {REPO_FACTS_AS_OF}">{facts}</dl>
          <div class="product-actions">
            <a class="product-source" href="{repo}" aria-label="{copy["source"]} · {name}">{copy["source"]} <span aria-hidden="true">↗</span></a>
            <a class="text-link" href="{quickstart}">{copy["start"]}</a>
          </div>
          <figure class="case-flow">
            <figcaption>{architecture["flow"]}</figcaption>
            <ol role="list">{stages}</ol>
          </figure>
        </header>
        <div class="product-content">
          <section class="case-copy" aria-labelledby="{slug}-design">
            <h3 id="{slug}-design">{architecture["title"]}</h3>
            <p>{architecture["summary"]}</p>
            <p>{architecture["detail"]}</p>
            <div class="product-docs">
{design_links}
            </div>
          </section>
          <dl class="product-capabilities">{capabilities}</dl>
          <p class="product-scope">{escape(fields["scope"])}</p>
          <div class="product-update">
            <h3>{copy["changes"]}</h3>
            <p>{escape(fields["recent"])}</p>
            <div class="product-docs">
              <a class="text-link" href="{repo}/{recent}">{copy["commit"]} <span aria-hidden="true">↗</span></a>
              <a class="text-link" href="{repo}/{docs}">{copy["docs"]} <span aria-hidden="true">↗</span></a>
            </div>
          </div>
        </div>
      </article>""")
    names = "".join(f'<a class="text-link" href="#{slug}">{name} <span aria-hidden="true">↓</span></a>'
                    for _, slug, name, *_ in PROJECTS)
    directions = "\n".join(
        f"      <div><h3>{title}</h3><p>{detail}</p></div>" for title, detail in copy["directions"]
    )
    return page_intro(copy["title"], copy["intro"]) + f"""
    <div class="product-jump">{names}</div>
    <div class="product-list">{"".join(cards)}
    </div>
    <section class="section" id="research-walkthrough" aria-labelledby="method-title">
      <h2 id="method-title">{process["method"]}</h2>
      <ol class="sequence">{sequence}</ol>
    </section>
    <section class="section editorial-split" aria-labelledby="roadmap-title">
      <h2 id="roadmap-title">{copy["roadmap"]}</h2>
      <div class="roadmap-entries">
{directions}
      </div>
    </section>
    <section class="section editorial-split access-section" aria-labelledby="access-title">
      <h2 id="access-title">{copy["access_title"]}</h2>
      <div>
        <p>{copy["access_intro"]}</p>
        <a class="hero-link" href="mailto:{CONTACT}">{copy["access"]} <span aria-hidden="true">↗</span></a>
      </div>
    </section>"""


def about(locale, here, notes):
    locale_copy = COPY[locale]
    copy = locale_copy["about"]
    areas = "\n".join(
        f"        <article><h4>{title}</h4><p>{problem}</p><p>{decision}</p></article>"
        for title, problem, decision in copy["work_areas"]
    )
    stack = "".join(f"<div><dt>{area}</dt><dd>{tools}</dd></div>" for area, tools in copy["stack"])
    archive = ""
    if notes:
        archive = f"""
    <section class="section archive-section" aria-labelledby="archive-title">
      <h2 id="archive-title">{copy["notes"]}</h2>
      <div class="archive-grid">{render_notes(notes, locale, locale_copy["alpha"])}
      </div>
    </section>"""
    contact = f'<a class="text-link" href="mailto:{CONTACT}">{copy["contact"]} <span aria-hidden="true">↗</span></a>'
    company = "".join(f"<p>{paragraph}</p>" for paragraph in copy["company"])
    def fact_value(value):
        return f'<a href="mailto:{value}">{value}</a>' if value == CONTACT else value

    facts = "".join(
        f"<div><dt>{label}</dt><dd>{fact_value(value)}</dd></div>" for label, value in copy["facts"]
    )
    base = "../../" if locale == "zh" else "../"
    return page_intro(copy["title"], copy["intro"], extra=contact) + f"""
    <img class="company-photo" src="{base}assets/film/harbour.webp" width="1376" height="768" alt="">
    <section class="section company-section" aria-labelledby="company-title">
      <div class="editorial-split">
        <h2 id="company-title">{copy["company_title"]}</h2>
        <div class="company-copy">{company}</div>
      </div>
      <dl class="company-facts" aria-label="{copy["facts_label"]}">{facts}</dl>
    </section>
    <section class="section founder-section" aria-labelledby="founder-title">
      <div class="editorial-split">
        <h2 id="founder-title">{copy["founder"]}</h2>
        <div>
          <p>{copy["founder_intro"]}</p>
          <a class="text-link" href="{GITHUB}">{copy["github"]} <span aria-hidden="true">↗</span></a>
        </div>
      </div>
      <div class="section-header">
        <h3 id="work-title">{copy["work"]}</h3>
        <a class="text-link" href="{here}products/">{copy["projects"]} <span aria-hidden="true">→</span></a>
      </div>
      <div class="work-grid">
{areas}
      </div>
    </section>
    <section class="section tool-section" aria-labelledby="tools-title">
      <h2 id="tools-title">{copy["tools"]}</h2>
      <dl class="tool-grid">{stack}</dl>
    </section>{archive}
    <p class="site-scope">{copy["scope"]}</p>"""


def redirect_engineering_page(locale):
    copy = COPY[locale]["about"]
    target = "../about/#founder-title"
    link = f'<a class="text-link" href="{target}">{copy["moved"]} <span aria-hidden="true">→</span></a>'
    write_page(locale, ENGINEERING_ROUTE, copy["moved"], copy["founder_intro"],
               page_intro(copy["moved"], copy["founder_intro"], extra=link), redirect=target)


def render(locale, page, notes, reports):
    copy = COPY[locale]
    path = ROUTES[page]
    name = copy["nav"][NAV_ROUTES.index(path)]
    section = copy[("alpha", "products", "about")[page]]
    description = re.sub(r"<[^>]+>", "", section["intro"])
    root = "../" * (path.count("/") + (locale == "zh")) or "./"
    here = root + ("zh/" if locale == "zh" else "")
    if page == 0:
        market_notes = [note for note in notes if note["category"] != "data"]
        body = home(locale, root, here, market_notes, reports)
    elif page == 1:
        body = products(locale, root)
    else:
        engineering_notes = [note for note in notes if note["category"] == "data"]
        body = about(locale, here, engineering_notes)
    write_page(locale, path, name, description, body, title=section.get("title_tag"))


def write_legal_pages(locale):
    copy = COPY[locale]["legal"]
    updated = f'<p class="legal-date">{copy["updated"]} <time datetime="{LEGAL_UPDATED}">{LEGAL_UPDATED}</time></p>'
    for page in LEGAL_ROUTES:
        title, description = copy[page]
        sections = (LEGAL_CONTENT / f"{page}.{locale}.html").read_text(encoding="utf-8").strip()
        body = page_intro(title, description, extra=updated) + f"""
    <article class="legal-prose" aria-labelledby="title">
      {sections}
    </article>"""
        write_page(locale, f"{page}/", title, description, body)


def structured_data(locale, path):
    """JSON-LD describing the company, the site and, on Products, the software."""
    lang = "zh-Hans" if locale == "zh" else "en"
    organization = {
        "@type": "Organization",
        "@id": f"{SITE_URL}/#organization",
        "name": "AlphaWink",
        "url": f"{SITE_URL}/",
        "logo": f"{SITE_URL}/{LOGO}",
        "email": CONTACT,
        "description": re.sub(r"<[^>]+>", "", COPY["en"]["alpha"]["intro"]),
        "address": {"@type": "PostalAddress", **ADDRESS},
        "sameAs": [url for _, url in ORG_PROFILES],
        "founder": {"@type": "Person", "name": "Neo", "url": GITHUB},
    }
    graph = [
        organization,
        {
            "@type": "WebSite",
            "@id": f"{SITE_URL}/#website",
            "name": "AlphaWink",
            "url": f"{SITE_URL}/",
            "inLanguage": ["en", "zh-Hans"],
            "publisher": {"@id": f"{SITE_URL}/#organization"},
        },
    ]
    if not path:
        film = COPY[locale]["alpha"]["film"]
        graph.append({
            "@type": "VideoObject",
            "name": film["name"],
            "description": film["description"],
            "thumbnailUrl": f"{SITE_URL}/assets/film/inside-alphawink.jpg",
            "contentUrl": f"{SITE_URL}/assets/film/alphawink-{locale}.mp4",
            "uploadDate": "2026-12-16",
            "duration": "PT30S",
            "inLanguage": lang,
            "publisher": {"@id": f"{SITE_URL}/#organization"},
        })
    if path == "products/":
        for key, slug, name, repo, *_ in PROJECTS:
            graph.append({
                "@type": "SoftwareApplication",
                "name": name,
                "url": f"{SITE_URL}/{'zh/' if locale == 'zh' else ''}products/#{slug}",
                "codeRepository": repo,
                "applicationCategory": "MultimediaApplication" if key == "movie" else "FinanceApplication",
                "operatingSystem": "Linux, macOS",
                "isAccessibleForFree": True,
                "description": COPY[locale]["products"][key]["summary"],
                "inLanguage": lang,
                "publisher": {"@id": f"{SITE_URL}/#organization"},
            })
    data = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, separators=(",", ":"))
    return data.replace("</", "<\\/")


def write_page(locale, path, name, description, body, *, redirect=None, title=None, indexed=True, not_found=False):
    copy = COPY[locale]
    lang = "zh-Hans" if locale == "zh" else "en"
    route = ("zh/" if locale == "zh" else "") + path
    # GitHub Pages serves 404.html at any depth, so that page links from the site root.
    root = "/" if not_found else "../" * route.count("/") or "./"
    here = root + ("zh/" if locale == "zh" else "")
    other_lang, other_label = ("en", "English") if locale == "zh" else ("zh-Hans", "中文")
    other = root + ("zh/" if locale == "en" else "") + ("" if not_found else path)
    current = {path: ' aria-current="page"'}
    if path.startswith("research/") and path != "research/":
        current["research/"] = ' aria-current="location"'
    if path == ENGINEERING_ROUTE:
        current["about/"] = ' aria-current="location"'
    nav = [
        f'      <a href="{here}{nav_path}"{current.get(nav_path, "")}>{label}</a>'
        for nav_path, label in zip(NAV_ROUTES, copy["nav"], strict=True)
    ]
    nav_links = "\n".join((nav[2], nav[1], nav[3]))
    footer = copy["footer"]
    legal_links = "\n".join(
        f'        <a href="{here}{page}/"{current.get(page + "/", "")}>{copy["legal"][page][0]}</a>'
        for page in LEGAL_ROUTES
    )
    profiles = " · ".join(
        f'<a href="{url}">{label} <span aria-hidden="true">↗</span></a>' for label, url in ORG_PROFILES
    )
    canonical = f"{SITE_URL}/{route}"
    page_title = title or f"{name} / AlphaWink"
    redirect_head = ""
    if redirect:
        target = escape(redirect, quote=True)
        redirect_head = f'\n  <meta http-equiv="refresh" content="0; url={target}">'
        canonical = urljoin(canonical, redirect.split("#", 1)[0])
        indexed = False
    alternates = ""
    if indexed:
        SITEMAP.setdefault(path, {})[locale] = route
        alternates = "".join(
            f'\n  <link rel="alternate" hreflang="{code}" href="{SITE_URL}/{prefix}{path}">'
            for code, prefix in (("en", ""), ("zh-Hans", "zh/"), ("x-default", ""))
        )
    head_links = f'\n  <link rel="canonical" href="{canonical}">{alternates}' if not not_found else ""
    meta_description = escape(description, quote=True)
    og_locale = "zh_CN" if locale == "zh" else "en_US"
    og_image = "assets/film/inside-alphawink.jpg" if not path else OG_IMAGE
    robots = "" if indexed else '\n  <meta name="robots" content="noindex, follow">'
    social = f"""
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="AlphaWink">
  <meta property="og:title" content="{escape(page_title, quote=True)}">
  <meta property="og:description" content="{meta_description}">
  <meta property="og:url" content="{canonical}">
  <meta property="og:image" content="{SITE_URL}/{og_image}">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta property="og:locale" content="{og_locale}">
  <meta name="twitter:card" content="summary_large_image">
  <script type="application/ld+json">{structured_data(locale, path)}</script>""" if indexed else ""
    html = f"""<!-- Copyright 2025 vimday; SPDX-License-Identifier: Apache-2.0 -->
<!doctype html>
<html lang="{lang}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="{meta_description}">
  <meta name="theme-color" content="#f9f8f4">{robots}
  <title>{escape(page_title)}</title>
  <link rel="icon" href="{root}{ASSETS["favicon.ico"]}" sizes="16x16 32x32 48x48" type="image/x-icon">
  <link rel="icon" href="{root}{ASSETS["favicon-32x32.png"]}" sizes="32x32" type="image/png">
  <link rel="icon" href="{root}{ASSETS["favicon-96x96.png"]}" sizes="96x96" type="image/png">
  <link rel="apple-touch-icon" href="{root}{ASSETS["apple-touch-icon.png"]}" sizes="180x180">
  <link rel="preload" href="{root}assets/fonts/instrument-sans.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="preload" href="{root}assets/fonts/baskervville.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="stylesheet" href="{root}{ASSETS["assets/site.css"]}">
{head_links}{redirect_head}{social}
</head>
<body id="top">
  <a class="skip" href="#main">{copy["skip"]}</a>
  <header class="site-header">
    <div class="bar wrap">
      <a class="brand" href="{here}" aria-label="AlphaWink · {copy["nav"][0]}"{current.get("", "")}>
        {WORDMARK}
      </a>
      <button class="menu-toggle" type="button" aria-controls="navigation" aria-label="{copy["nav_label"]}" aria-expanded="false" hidden>
        <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" aria-hidden="true">
          <path d="M2 8h20M2 16h20"/><path d="M4 4l16 16M4 20 20 4"/>
        </svg>
      </button>
      <nav id="navigation" aria-label="{copy["nav_label"]}">
{nav_links}
      </nav>
      <a class="language" href="{other}" lang="{other_lang}" hreflang="{other_lang}">
        <svg width="17" height="17" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.35" aria-hidden="true">
          <circle cx="10" cy="10" r="8.5"/><ellipse cx="10" cy="10" rx="3.7" ry="8.5"/><path d="M1.5 10h17"/>
        </svg>{other_label}
      </a>
      <a class="contact" href="mailto:{CONTACT}">{copy["alpha"]["contact"]} <span aria-hidden="true">↗</span></a>
    </div>
  </header>
  <main class="wrap" id="main">{body}
  </main>
  <footer class="wrap footer">
    <div class="footer-main">
      <div class="footer-identity">
        <a href="{here}">AlphaWink</a>
        <p>{footer["summary"]}</p>
      </div>
      <div>
        <p class="footer-label">{footer["contact"]}</p>
        <a href="mailto:{CONTACT}">{CONTACT}</a>
        <p class="footer-profiles">{profiles}</p>
      </div>
      <div>
        <p class="footer-label">{footer["address_label"]}</p>
        <address>{footer["address"]}</address>
      </div>
    </div>
    <a class="signature" href="#top" aria-label="{"回到顶部" if locale == "zh" else "Back to top"}">
      {WORDMARK}
      <span>{icon("up", 28)}</span>
    </a>
    <div class="footer-base">
      <p>{footer["copyright"]}</p>
      <nav class="footer-links" aria-label="{footer["links"]}">
{legal_links}
        <a href="{other}" lang="{other_lang}" hreflang="{other_lang}">{other_label}</a>
      </nav>
    </div>
  </footer>
  <script src="{root}{ASSETS["assets/brand.js"]}" defer></script>
</body>
</html>
"""
    if not_found:
        (ROOT / "404.html").write_text(html, encoding="utf-8")
        return
    destination = ROOT / route
    destination.mkdir(parents=True, exist_ok=True)
    (destination / "index.html").write_text(html, encoding="utf-8")


def write_not_found():
    """One 404.html serves every missing path, so it carries an English page with a Chinese line."""
    copy = COPY["en"]["not_found"]
    zh = COPY["zh"]["not_found"]
    extra = (
        f'<p class="intro" lang="zh-Hans">{zh["intro"]}</p>'
        f'<p class="not-found-links"><a class="hero-link" href="/">{copy["home"]} <span aria-hidden="true">→</span></a>'
        f'<a class="text-link" href="/products/">{copy["products"]} <span aria-hidden="true">→</span></a>'
        f'<a class="text-link" href="/zh/" lang="zh-Hans" hreflang="zh-Hans">{zh["home"]} <span aria-hidden="true">→</span></a></p>'
    )
    write_page("en", "404/", copy["title"], copy["intro"],
               page_intro(copy["title"], copy["intro"], extra=extra), indexed=False, not_found=True)


def write_security_txt():
    """RFC 9116 contact file; Expires must be renewed within a year."""
    well_known = ROOT / ".well-known"
    well_known.mkdir(exist_ok=True)
    (well_known / "security.txt").write_text(
        f"Contact: mailto:{CONTACT}\n"
        f"Expires: {SECURITY_TXT_EXPIRES}\n"
        "Preferred-Languages: en, zh\n"
        f"Canonical: {SITE_URL}/.well-known/security.txt\n"
        f"Policy: {SITE_URL}/terms/\n",
        encoding="utf-8",
    )


def write_crawler_files():
    """robots.txt allows every crawler; sitemap.xml lists each indexed page with its translation."""
    (ROOT / "robots.txt").write_text(
        f"# AlphaWink welcomes crawlers. Contact: {CONTACT}\n"
        "User-agent: *\n"
        "Allow: /\n"
        f"\nSitemap: {SITE_URL}/sitemap.xml\n",
        encoding="utf-8",
    )
    entries = []
    for path in sorted(SITEMAP, key=lambda item: (item.count("/"), item)):
        routes = SITEMAP[path]
        links = "".join(
            f'\n    <xhtml:link rel="alternate" hreflang="{code}" href="{SITE_URL}/{routes[locale]}"/>'
            for locale, code in (("en", "en"), ("zh", "zh-Hans"))
            if locale in routes
        )
        for locale in ("en", "zh"):
            if locale in routes:
                entries.append(
                    f"  <url>\n    <loc>{SITE_URL}/{routes[locale]}</loc>\n    <lastmod>{SITE_UPDATED}</lastmod>{links}\n  </url>"
                )
    (ROOT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
        + "\n".join(entries)
        + "\n</urlset>\n",
        encoding="utf-8",
    )


if __name__ == "__main__":
    notes = read_notes()
    reports = read_reports()
    market_notes = [note for note in notes if note["category"] != "data"]
    for locale in COPY:
        for page in range(len(ROUTES)):
            render(locale, page, notes, reports)
        redirect_engineering_page(locale)
        write_legal_pages(locale)
        archive = COPY[locale]["research"]
        write_page(locale, "research/", archive["archive"], archive["archive_intro"], research_archive(reports, market_notes, locale))
        for report in reports:
            fields = report[locale]
            write_page(locale, report_path(report), fields["title"], fields["summary"], report_body(report, locale))
            if "redirect" in report:
                previous = report["redirect"]
                section = escape(previous["section"], quote=True)
                target = f'../{report["id"]}/#{section}'
                label = COPY[locale]["research"]["moved"]
                link = f'<a class="text-link" href="{target}">{escape(fields["title"])}</a>'
                body = page_intro(label, "", extra=link)
                write_page(locale, f'research/{previous["from"]}/', fields["title"], label, body, redirect=target)
    write_not_found()
    write_crawler_files()
    write_security_txt()
