"""Build the English and Simplified Chinese pages."""

import json
import re
from datetime import date
from functools import cache
from hashlib import sha256
from html import escape
from pathlib import Path
from urllib.parse import urljoin, urlsplit

from engraving import engraving
from examples import example

ROOT = Path(__file__).resolve().parents[1]
WORDMARK = (ROOT / "assets" / "brand.svg").read_text(encoding="utf-8").strip()
REPORT_CONTENT = ROOT / "content" / "research"
LEGAL_CONTENT = ROOT / "content" / "legal"
SITE_URL = "https://alphawink.com"
CONTACT = "hi@alphawink.com"
GITHUB = "https://github.com/vimday"
ROUTES = {"": "alpha", "products/": "products", "about/": "about"}
NAV_ROUTES = ("products/", "research/", "about/")
ENGINEERING_ROUTE = "engineering/"
LEGAL_ROUTES = ("privacy", "terms")
LEGAL_UPDATED = "2026-12-08"
SITE_UPDATED = "2026-12-26"
SECURITY_TXT_EXPIRES = "2027-12-01T00:00:00Z"
FILM_POSTER = "assets/film/inside-alphawink.jpg"
LOGO = "apple-touch-icon.png"

FOOTER_PROFILES = (
    ("GitHub", GITHUB),
    ("AlephTX", "https://github.com/AlephTX"),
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
     "blob/main/docs/QUICKSTART.md", "commit/8d1c7e02965b8420fc2fbd907a33140b863d91da", "tree/main/docs"),
    ("oasis", "oasis-agent", "Oasis Agent", "https://github.com/vimday/oasis-agent",
     "#quickstart", "commit/ca7fa02a7df14fb34c4e698ccf239d6ef2219969", "tree/main/docs"),
    ("movie", "alpha-movie", "Alpha Movie", "https://github.com/vimday/alpha-movie",
     "#跑通一部-12-秒短片的计划", "commit/32f2abdf222afcccf0bcd036f1f90ee4c5b23c26", "tree/main/docs"),
)
# Repository facts shown on Products. Refresh with `git rev-list --count origin/main`.
REPO_FACTS_AS_OF = "2026-12-26"
REPO_FACTS = {
    "aleph": {"commits": "837", "since": "2026-02", "languages": "Rust · Go · Python", "license": "MIT"},
    "oasis": {"commits": "539", "since": "2026-09", "languages": "Python · Solidity · Rust", "license": None},
    "movie": {"commits": None, "since": "2026-12", "languages": "Python · JavaScript", "license": "MIT"},
}

COPY = {
    "en": {
        "nav": {"": "Home", "products/": "Products", "research/": "Research", "about/": "About"},
        "menu": "Menu",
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
            "intro": "The page you’re looking for has moved or no longer exists.",
            "home": "Go to the homepage",
            "products": "Products",
        },
        "legal": {
            "updated": "Last updated",
            "privacy": ("Privacy Policy", "How AlphaWink handles information from site visits and email inquiries."),
            "terms": ("Terms of Service", "The terms for using AlphaWink’s website, research and project materials."),
        },
        "research": {
            "archive": "Research",
            "archive_intro": "I follow the order book, transaction receipts and contract code to reconstruct what happened in a market.",
            "back": "All research",
            "read": "Read the report",
            "updated": "Updated",
            "contents": "In this report",
            "moved": "This report is now part of the full investigation.",
        },
        "alpha": {
            "title_tag": "AlphaWink · Trading systems and filmmaking tools by Neo",
            "title": "Markets &amp;<br>moving images.",
            "lead": "I’m Neo, founder of AlphaWink in Hong Kong. I build software for trading, on-chain research and filmmaking.",
            "intro": "Explore Neo’s work at AlphaWink, from replaying market data and researching on-chain trades to making short films with Alpha Movie.",
            "explore": "Explore products",
            "profile": "About me",
            "film_title": "Inside AlphaWink",
            "film": {
                "name": "Inside AlphaWink",
                "watch": "Watch Inside AlphaWink with sound",
                "play": "Play film",
                "pause": "Pause film",
                "transcript": "Film transcript",
                "credit": "Made with Alpha Movie",
                "description": "Inside AlphaWink’s tools for sub-millisecond strategy decisions, on-chain block checks and frame-by-frame film review.",
                "text": (
                    "Light moves across a cinema lens. AlephTX replays each market update. In two local benchmarks, strategy computation averaged under 1 ms per decision. This excludes network and exchange processing time.",
                    "Oasis Agent checks the block before signing. In the example the proposed block is 101, but the independent check finds 102. Signing stops.",
                    "A strip of film advances. Alpha Movie brings the shots from this film onto a timeline for frame-by-frame review. Light glints on the water, then the AlphaWink wordmark appears.",
                ),
            },
            "browse": "All products",
            "contact": "Get in touch",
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
            "title": "Products",
            "intro": "Replay a trade, compare a route or follow a shot through the edit. Each example below comes from a public repository.",
            "source": "View on GitHub",
            "start": "Quickstart",
            "changes": "Engineering notes",
            "progress": "In development",
            "commit": "View change",
            "release": "First public release",
            "facts_label": "Repository",
            "facts": ("Commits", "Since", "Languages", "License"),
            "docs": "Documentation",
            "roadmap": "Trading roadmap",
            "directions": (
                ("Now · Self-hosted", "AlephTX is MIT-licensed and Oasis Agent’s source is public on GitHub. Traders deploy them on their own servers and keep their own keys and funds."),
                ("Next · Hosted version", "We run the software in supervised live trading on our own accounts first. Once the strategies hold up, we plan a hosted version for individual traders."),
                ("Infrastructure", "We are moving capture and execution to cloud regions in Tokyo, close to venue servers. Event archives go to object storage, and replay runs on parallel compute workers."),
            ),
            "access_title": "Work with AlphaWink",
            "access_intro": "Tell me what you’re trying to replay, which chain you work on or where your film workflow slows down.",
            "access": "Email Neo",
            "aleph": {
                "short": "Test two exit rules against the same market and compare fills, costs and exposure.",
                "topic": "Market replay",
                "summary": "Record market data, test execution and supervise orders on perpetual futures venues.",
                "architecture": {
                    "title": "One market, two exits",
                    "summary": "AlephTX feeds the same events to two simulated portfolios. One waits for a passive fill. The other can exit immediately at an available price.",
                    "detail": "In this synthetic test, change where the passive order joins the queue. The wait covers the whole replay and is separate from the strategy’s computation time.",
                    "steps": ("Go WebSocket feeder", "Versioned shared memory", "Rust strategy engine"),
                    "flow": "Live data path",
                    "links": (
                        ("Replay design", "https://github.com/AlephTX/aleph-tx/blob/main/docs/PAIR_BASIS_REPLAY.md"),
                        ("Reconciliation", "https://github.com/AlephTX/aleph-tx/blob/main/docs/PAIR_BASIS_OFFLINE_EVIDENCE.md"),
                    ),
                },
                "capabilities": (
                    ("Record", "Capture depth, public trades and funding from Lighter, Hyperliquid, Arcus, Extended and other perpetuals venues on Tokyo hosts. Each sealed archive is read back and verified before the local copy is removed."),
                    ("Replay", "Admit events at the time they became available, advance passive queues with public trade prints and attribute fees, funding and post-fill markouts."),
                    ("Execute with supervision", "Orders pass a risk check and are journaled before dispatch. Exposure stays reserved until the venue confirms a terminal state."),
                ),
                "scope": "The example tests the simulator with synthetic orders. It does not predict live fills.",
                "recent": "Offline replay now compares exit rules while keeping separate balances, inventory and order histories. A reconciliation tool checks fees and funding in each venue’s settlement currency.",
            },
            "oasis": {
                "short": "Compare routes across liquidity pools at the same block, including gas and protocol fees.",
                "topic": "On-chain routing",
                "summary": "Reconstruct a trade at a specific block and check costs and risk before signing.",
                "architecture": {
                    "title": "When does a fee change the route?",
                    "summary": "Oasis Agent compared single-pool and split trades for 1,581 historical rETH redemptions. The experiment used a single liquidity snapshot and ran twice, with and without the 0.1% Uniswap v4 protocol fee.",
                    "detail": "Choose a measure to see how often the fee affected the simulated outcome.",
                    "steps": ("Block-pinned inputs", "SQLite replay queue", "Evidence report"),
                    "flow": "Replay data path",
                    "links": (
                        ("Routing engine", "https://github.com/vimday/oasis-agent/blob/main/crates/oasis-core/src/cl_multitick.rs"),
                        ("Replay code", "https://github.com/vimday/oasis-agent/blob/main/src/oasis_agent/fastpath/reth_split_backtest.py"),
                    ),
                },
                "capabilities": (
                    ("Reconstruct evidence", "Retain each provider response and replay from pinned chain state, including the exact pre-transaction state when it is available."),
                    ("Measure before trading", "On Base, BSC, Ethereum and Robinhood Chain, measure route depth and gas in read-only shadow runs, and inclusion latency from a Tokyo host."),
                    ("Gate execution", "Live canaries need explicit authorization and run within configured bounds. Journals keep receipts, recovery records and the STOP state."),
                ),
                "scope": "The public quickstart runs offline. Live execution requires separate authorization and risk checks.",
                "recent": "The Rust router walks across liquidity ranges and accounts for the gas used by each route. A Python reference checks its calculations.",
            },
            "movie": {
                "short": "Plan the shots, reuse takes and review the cut one frame at a time.",
                "topic": "Film production",
                "summary": "Turn a script into a production plan, then review each frame and compare different openings.",
                "architecture": {
                    "title": "Six shots from three takes",
                    "summary": "An elevator opens on the seventeenth floor. No one is waiting. In this 12-second storyboard, the courier’s gesture spans two shots and the same floor indicator appears twice.",
                    "detail": "Select a shot to see where its footage comes from. The edit runs to 288 frames.",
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
                "scope": "The public planner runs locally without an account or API key. External generation services may charge for footage.",
                "recent": "I’m working on a local production queue and automatic portrait reframing that follows the subject and resets at each cut. Both are in the studio build only.",
            },
        },
        "about": {
            "title": "About AlphaWink",
            "intro": "I’m Neo, the engineer behind AlphaWink, a self-funded software company in Hong Kong.",
            "company_title": "Why these tools?",
            "company": (
                "I want to be able to stop a system at a particular instant and see what led to the result. For a trading strategy that means knowing which prices had arrived before an order went out. For a film it means tracing a frame back to a shot and a take.",
                "I built AlephTX to replay market events, Oasis Agent to inspect the costs of on-chain trades and Alpha Movie to plan and review short films. The film on the homepage was made with Alpha Movie.",
            ),
            "facts": (
                ("Company", "AlphaWink"),
                ("Based in", "Hong Kong"),
                ("Funding", "Self-funded"),
                ("Products", "AlephTX · Oasis Agent · Alpha Movie"),
                ("Contact", CONTACT),
            ),
            "facts_label": "Company facts",
            "founder": "My background",
            "founder_intro": "Before founding AlphaWink, I built data platforms for robotics. A camera frame and a sensor reading can each look right on their own and still be out of sync. That experience shapes how I build trading systems and film tools today.",
            "scope": "AlphaWink builds trading software and publishes technical research. AlphaWink does not operate an exchange, hold customer assets, manage funds on behalf of others or provide investment advice.",
            "contact": "Email Neo",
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
        "nav": {"": "首页", "products/": "产品", "research/": "研究", "about/": "关于"},
        "menu": "菜单",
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
            "intro": "你访问的页面已移至其他地址或已下线。",
        },
        "legal": {
            "updated": "最后更新",
            "privacy": ("隐私政策", "AlphaWink 如何处理网站访问和邮件联系涉及的信息。"),
            "terms": ("服务条款", "适用于 AlphaWink 网站、研究与项目资料的使用条款。"),
        },
        "research": {
            "archive": "研究",
            "archive_intro": "我从订单簿、交易回执和合约代码入手，还原一笔交易或一次市场事件的来龙去脉。",
            "back": "全部研究",
            "read": "阅读全文",
            "updated": "更新于",
            "contents": "本文目录",
            "moved": "这篇报告已并入完整研究。",
        },
        "alpha": {
            "title_tag": "AlphaWink · Neo 的交易系统与短片制作工具",
            "title": "市场与影像",
            "lead": "我是 Neo，AlphaWink 创始人。我在香港开发交易系统、链上研究工具和短片制作软件。",
            "intro": "了解 Neo 在 AlphaWink 开发的三个项目。用 AlephTX 回放行情，用 Oasis Agent 研究链上交易，用 Alpha Movie 制作短片。",
            "explore": "浏览产品",
            "profile": "关于我",
            "film_title": "走进 AlphaWink",
            "film": {
                "name": "Inside AlphaWink",
                "watch": "观看英文原声版《走进 AlphaWink》",
                "play": "播放影片",
                "pause": "暂停影片",
                "transcript": "影片文字版",
                "credit": "由 Alpha Movie 制作",
                "description": "用一支英文短片认识 AlphaWink 的三款产品，了解亚毫秒级策略决策、链上区块核验和逐帧审片。",
                "text": (
                    "一束光掠过镜头。AlephTX 逐条回放行情。在两项本地基准测试中，单次策略计算的平均耗时均小于 1 毫秒，不含网络传输和交易所处理时间。",
                    "Oasis Agent 在签名前核验区块。示例中，交易请求指定区块 101，独立核验读到的却是区块 102。签名随即中止。",
                    "胶片向前滚动。Alpha Movie 把这支短片的镜头排入时间轴，供创作者逐帧审看。一束光掠过海面，最后出现 AlphaWink 字标。",
                ),
            },
            "browse": "全部产品",
            "contact": "联系我",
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
            "title": "产品",
            "intro": "回放交易、比较链上路径，或逐镜查看一支短片的剪辑。下面的三个例子都取自公开仓库。",
            "source": "GitHub 源码",
            "start": "快速开始",
            "changes": "工程细节",
            "progress": "开发中",
            "commit": "查看提交",
            "release": "首个公开版本",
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
            "access_intro": "欢迎来信聊聊你想回放的行情、正在研究的链，或制作短片时最耗时的环节。",
            "access": "给 Neo 写信",
            "aleph": {
                "short": "用同一段行情对照两种退出方式，比较成交、成本和风险敞口。",
                "topic": "行情回放",
                "summary": "采集永续合约行情，回放交易过程，并在人工监督下执行订单。",
                "architecture": {
                    "title": "一段行情，两种退出方式",
                    "summary": "AlephTX 把同一段行情交给两个模拟组合。一个挂单等待成交，另一个可以按当时的可成交价立即退出。",
                    "detail": "在这组合成行情中，试着改变挂单的排队位置。下方显示整个回放期间的累计等待时间，与策略本身的计算耗时分开统计。",
                    "steps": ("Go WebSocket 行情进程", "版本化共享内存", "Rust 策略引擎"),
                    "flow": "实时数据链路",
                    "links": (
                        ("回放设计", "https://github.com/AlephTX/aleph-tx/blob/main/docs/PAIR_BASIS_REPLAY.md"),
                        ("离线对账", "https://github.com/AlephTX/aleph-tx/blob/main/docs/PAIR_BASIS_OFFLINE_EVIDENCE.md"),
                    ),
                },
                "capabilities": (
                    ("采集", "在东京主机上采集 Lighter、Hyperliquid、Arcus、Extended 等永续平台的盘口深度、公开成交与资金费率。每份封存归档都先回读校验，再删除本地副本。"),
                    ("回放", "按事件实际可用的时间放行，用公开成交推进被动挂单队列，再核算手续费、资金费与成交后的价格偏移。"),
                    ("受监督执行", "订单在发出前先通过风控检查并写入日志。直到交易平台确认终态，相应敞口才会释放。"),
                ),
                "scope": "示例用合成订单检验模拟器，实际成交情况取决于市场。",
                "recent": "离线回放现在能对照两种退出规则，各自跟踪资金、持仓与订单。对账工具还会按各平台的结算币种核对手续费和资金费。",
            },
            "oasis": {
                "short": "固定区块，计入协议费和 Gas，比较不同流动性池的交易路径。",
                "topic": "链上路由",
                "summary": "还原指定区块的交易环境，在签名前核对执行成本和风险。",
                "architecture": {
                    "title": "一笔费用会改变多少次路由？",
                    "summary": "Oasis Agent 用 1,581 笔历史 rETH 赎回，对比单池成交和跨池拆单。两次回放使用同一份流动性快照，一次计入 Uniswap v4 的 0.1% 协议费，另一次忽略这笔费用。",
                    "detail": "切换下方指标，看看这笔费用影响了多少次模拟结果。",
                    "steps": ("固定区块的输入", "SQLite 回放队列", "证据报告"),
                    "flow": "回放数据链路",
                    "links": (
                        ("路由实现", "https://github.com/vimday/oasis-agent/blob/main/crates/oasis-core/src/cl_multitick.rs"),
                        ("回放代码", "https://github.com/vimday/oasis-agent/blob/main/src/oasis_agent/fastpath/reth_split_backtest.py"),
                    ),
                },
                "capabilities": (
                    ("还原证据", "保留每个数据源的原始响应，按固定的链上状态回放。有条件时精确恢复交易前状态。"),
                    ("先测量再交易", "在 Base、BSC、Ethereum 和 Robinhood Chain 上，以只读影子运行测量路由深度与 gas，并从东京主机实测进块时延。"),
                    ("审核后执行", "小范围实盘验证需要明确授权，并在配置的限制内运行。日志保留回执、恢复记录和停止状态。"),
                ),
                "scope": "公开示例在本地离线运行。实盘执行需要单独授权并通过风险检查。",
                "recent": "Rust 路由器逐段计算不同价格区间内的流动性，计入各条路径的 Gas 开销，再用 Python 参考实现核对计算结果。",
            },
            "movie": {
                "short": "从分镜安排拍摄和素材复用，再逐帧审看剪辑。",
                "topic": "短片制作",
                "summary": "从剧本制定拍摄计划，逐帧审片，再让观众盲测不同的开场。",
                "architecture": {
                    "title": "三条素材，剪出六个镜头",
                    "summary": "电梯停在十七楼，门外空无一人。在这份 12 秒的分镜里，快递员的一个动作剪成了两镜，楼层显示窗也出现了两次。",
                    "detail": "点选镜号，查看这 288 帧画面各自用了哪条素材。",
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
                "scope": "公开版在本地即可运行示例，无需账号和密钥。使用外部生成服务可能产生费用。",
                "recent": "我正在开发本地制作队列和竖版自动重构图。取景窗口会跟随主体，在切镜时重新定位。这两项功能目前只在工作室开发版中提供。",
            },
        },
        "about": {
            "title": "关于 AlphaWink",
            "intro": "我是 Neo，工程师，也是 AlphaWink 的创始人。AlphaWink 是一家在香港自筹资金运营的软件公司。",
            "company_title": "为什么做这些工具",
            "company": (
                "我喜欢把一个过程停在某个瞬间，弄清楚结果是怎么来的。回放一笔交易，要知道发单前究竟收到了哪些价格。审看一支短片，要能从一帧画面找到对应的分镜和原始素材。",
                "我做了 AlephTX 回放市场事件，用 Oasis Agent 拆解链上交易的成本，也开发了 Alpha Movie 来规划和审看短片。首页的影片就是用它制作的。",
            ),
            "facts": (
                ("公司", "AlphaWink"),
                ("所在地", "香港"),
                ("资金", "自筹资金"),
                ("产品", "AlephTX · Oasis Agent · Alpha Movie"),
                ("联系", CONTACT),
            ),
            "facts_label": "公司信息",
            "founder": "我的经历",
            "founder_intro": "创办 AlphaWink 之前，我做过机器人数据平台。相机画面和传感器读数单独看都没问题，放在同一条时间轴上却可能错位。这段经历一直影响着我今天设计交易系统和短片工具的方式。",
            "scope": "AlphaWink 开发交易软件并发布技术研究。AlphaWink 不运营交易所，不托管客户资产，不提供代客资金管理，也不提供投资建议。",
            "contact": "给 Neo 写信",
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


@cache
def versioned(path):
    digest = sha256((ROOT / path).read_bytes()).hexdigest()[:10]
    return f"{path}?v={digest}"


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


def report_cover(report):
    return versioned(f'assets/prints/{report["id"]}.webp')


def report_meta(report, locale):
    topic = escape(report[locale]["topic"])
    day = report["date"]
    return f'<div class="report-meta"><span>{topic}</span><time datetime="{day}">{day}</time></div>'


def icon(name, size=20):
    """One stroke weight for the site and player controls."""
    shapes = {
        "play": '<path d="M6 4.8a1 1 0 0 1 1.5-.86l12 7.2a1 1 0 0 1 0 1.72l-12 7.2a1 1 0 0 1-1.5-.86Z" fill="currentColor" stroke="none"/>',
        "pause": '<path d="M6 4h4v16H6zM14 4h4v16h-4z" fill="currentColor" stroke="none"/>',
        "arrow": '<path d="M3 12h17m-7-7 7 7-7 7"/>',
        "globe": '<circle cx="12" cy="12" r="10"/><ellipse cx="12" cy="12" rx="4.3" ry="10"/><path d="M2 12h20"/>',
        "down": '<path d="M12 4v16m-7-7 7 7 7-7"/>',
        "up": '<path d="M12 20V4m-7 7 7-7 7 7"/>',
    }
    return (f'<svg class="i-{name}" width="{size}" height="{size}" viewBox="0 0 24 24" '
            'fill="none" stroke="currentColor" stroke-width="1.65" stroke-linecap="round" '
            f'stroke-linejoin="round" aria-hidden="true">{shapes[name]}</svg>')


def film_figure(locale, root, here):
    film = COPY[locale]["alpha"]["film"]
    wide = root + versioned("assets/film/alphawink-en.mp4")
    portrait = root + versioned("assets/film/alphawink-en-portrait.mp4")
    transcript = "".join(f"<p>{escape(line)}</p>" for line in film["text"])
    return f"""
      <figure class="film" id="film">
        <div class="stage">
          <picture>
            <source media="(max-width: 40rem) and (orientation: portrait)" srcset="{root}{versioned("assets/film/lens-mobile.webp")}">
            <img src="{root}{versioned("assets/film/lens.webp")}" alt="" width="1920" height="816" fetchpriority="high">
          </picture>
          <video muted playsinline loop preload="none" lang="en" aria-label="{film["name"]}"
                 aria-describedby="film-copy" data-wide="{wide}" data-small="{portrait}"></video>
          <a class="film-fallback" href="{wide}" aria-label="{film["watch"]}">{icon("play", 22)}</a>
          <button class="loop-toggle" type="button" hidden aria-label="{film["play"]}"
                  data-play="{film["play"]}" data-pause="{film["pause"]}">
            <svg class="progress" viewBox="0 0 48 48" aria-hidden="true">
              <circle cx="24" cy="24" r="23" pathLength="1"/>
            </svg>
            {icon("play", 20)}{icon("pause", 20)}
          </button>
        </div>
        <figcaption>
          <a href="{here}products/#alpha-movie">
            <strong>{COPY[locale]["alpha"]["film_title"]}</strong>
            <span class="duration">00:30</span>
            <span class="credit">{film["credit"]} ↗</span>
          </a>
          <details>
            <summary>{film["transcript"]}</summary>
            <div id="film-copy">{transcript}<a href="{wide}">{film["watch"]} ↗</a></div>
          </details>
        </figcaption>
      </figure>
      <script src="{root}{versioned("assets/film.js")}" defer></script>"""


def product_plate(root, slug):
    asset = versioned(f"assets/film/{slug}.webp")
    return f'<img class="product-plate" src="{root}{asset}" width="1440" height="1080" loading="lazy" alt="">'


def home_products(locale, root, here):
    copy = COPY[locale]
    cards = "".join(f"""
        <a href="{here}products/#{slug}">
          <div class="plate">{product_plate(root, slug)}</div>
          <span class="product-topic">{copy["products"][key]["topic"]}</span>
          <h3>{name} {icon("arrow", 25)}</h3>
          <p>{copy["products"][key]["short"]}</p>
        </a>""" for key, slug, name, *_ in PROJECTS)
    return f"""
    <section class="home-products section" aria-labelledby="products-title">
      <div class="section-header">
        <h2 id="products-title">{copy["nav"]["products/"]}</h2>
        <a class="text-link" href="{here}products/">{copy["alpha"]["browse"]} {icon("arrow")}</a>
      </div>
      <div class="showcase">{cards}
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
          <div class="cover"><img src="{root}{report_cover(report)}" alt="" width="880" height="580" loading="lazy"></div>
          {report_meta(report, locale)}
          <h3>{escape(report[locale]["title"])}</h3>
          {f'<p>{escape(report[locale]["summary"])}</p>' if report is selection[0] else ""}
        </a>""" for report in selection[:4])
    note_ids = " ".join(note["id"] for note in notes)
    return f"""
    <section class="home-hero" aria-labelledby="title">
      <div class="home-intro">
        <div class="hero-copy">
          <h1 id="title">{copy["title"]}</h1>
          <p>{copy["lead"]}</p>
          <div class="hero-actions">
            <a href="#products-title">{copy["explore"]} {icon("down", 18)}</a>
            <a href="{here}about/">{copy["profile"]} {icon("arrow", 18)}</a>
          </div>
        </div>
        <div class="engraving" aria-hidden="true">
          <img src="{root}{versioned("assets/wink.svg")}" alt="" width="620" height="455" fetchpriority="high">
        </div>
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
    <script src="{root}{versioned("feed.js")}" data-home-notes="{escape(note_ids, quote=True)}" defer></script>"""


def research_archive(reports, notes, locale):
    copy = COPY[locale]["research"]
    root = "../../" if locale == "zh" else "../"
    entries = "".join(f"""
      <article class="report-entry">
        <img class="report-print" src="{root}{report_cover(report)}" alt="" width="880" height="580" loading="lazy">
        {report_meta(report, locale)}
        <h2><a href="../{report_path(report)}">{escape(report[locale]["title"])}</a></h2>
        <p>{escape(report[locale]["summary"])}</p>
      </article>""" for report in reports)
    notes_copy = COPY[locale]["alpha"]
    notes_link = f'<a class="text-link" href="#feed">{notes_copy["feed"]} <span aria-hidden="true">↓</span></a>' if notes else ""
    intro = page_intro(copy["archive"], copy["archive_intro"], extra=notes_link, masthead=True)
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
          <img class="report-cover" src="{root}{report_cover(report)}" width="880" height="580" alt="">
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
    <script src="{root}{versioned("feed.js")}" defer></script>"""


def page_intro(title, intro, eyebrow="", extra="", *, masthead=False):
    label = f'<p class="kicker">{eyebrow}</p>' if eyebrow else ""
    classes = "page-intro masthead" if masthead else "page-intro"
    return f"""
    <section class="{classes}" aria-labelledby="title">
      {label}
      <h1 id="title">{title}</h1>
      <div class="intro-copy">
        <p class="intro">{intro}</p>
        {extra}
      </div>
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
        if key == "aleph" and locale == "en":
            start = "#validate-locally"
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
          <span class="product-topic">{fields["topic"]}</span>
          <h2 id="{slug}-title">{name}</h2>
          {product_plate(root, slug)}
          <p>{escape(fields["summary"])}</p>
          <div class="product-actions">
            <a class="product-source" href="{repo}" aria-label="{copy["source"]} · {name}">{copy["source"]} <span aria-hidden="true">↗</span></a>
            <a class="text-link" href="{quickstart}">{copy["start"]}</a>
          </div>
        </header>
        <div class="product-content">
          <section class="case-copy" aria-labelledby="{slug}-design">
            <h3 id="{slug}-design">{architecture["title"]}</h3>
            <p>{escape(architecture["summary"])}</p>
            <p>{escape(architecture["detail"])}</p>
            {example(key, locale)}
          </section>
          <details class="engineering">
            <summary>{copy["changes"]}</summary>
            <div class="product-update">
              {f'<h4>{copy["progress"]}</h4>' if key == 'movie' else ''}
              <p>{escape(fields["recent"])}</p>
            </div>
            <figure class="case-flow">
              <figcaption>{architecture["flow"]}</figcaption>
              <ol role="list">{stages}</ol>
            </figure>
            <dl class="product-capabilities">{capabilities}</dl>
            <p class="product-scope">{escape(fields["scope"])}</p>
            <div class="product-docs">
{design_links}
              <a class="text-link" href="{repo}/{recent}">{copy["release" if key == "movie" else "commit"]} <span aria-hidden="true">↗</span></a>
              <a class="text-link" href="{repo}/{docs}">{copy["docs"]} <span aria-hidden="true">↗</span></a>
            </div>
            <div class="repo-date">{copy["facts_label"]} · <time datetime="{REPO_FACTS_AS_OF}">{REPO_FACTS_AS_OF}</time></div>
            <dl class="repo-facts">{facts}</dl>
          </details>
        </div>
      </article>""")
    names = "".join(f'<a class="text-link" href="#{slug}">{name} <span aria-hidden="true">↓</span></a>'
                    for _, slug, name, *_ in PROJECTS)
    directions = "\n".join(
        f"      <div><h3>{title}</h3><p>{detail}</p></div>" for title, detail in copy["directions"]
    )
    return page_intro(copy["title"], copy["intro"], masthead=True) + f"""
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
    links = f'<div class="profile-links">{contact}<a class="text-link" href="{GITHUB}">{copy["github"]} <span aria-hidden="true">↗</span></a></div>'
    return page_intro(copy["title"], copy["intro"], extra=links, masthead=True) + f"""
    <img class="company-photo" src="{base}{versioned("assets/film/harbour.webp")}" width="1376" height="768" alt="" fetchpriority="high">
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
        <p>{copy["founder_intro"]}</p>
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


def render(locale, path, notes, reports):
    copy = COPY[locale]
    name = copy["nav"][path]
    section = copy[ROUTES[path]]
    description = re.sub(r"<[^>]+>", "", section["intro"])
    root = "../" * (path.count("/") + (locale == "zh")) or "./"
    here = root + ("zh/" if locale == "zh" else "")
    if path == "":
        market_notes = [note for note in notes if note["category"] != "data"]
        body = home(locale, root, here, market_notes, reports)
    elif path == "products/":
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


def structured_data(locale, path, canonical, image_url, report):
    lang = "zh-Hans" if locale == "zh" else "en"
    organization = {
        "@type": "Organization",
        "@id": f"{SITE_URL}/#organization",
        "name": "AlphaWink",
        "url": f"{SITE_URL}/",
        "logo": f"{SITE_URL}/{versioned(LOGO)}",
        "email": CONTACT,
        "description": re.sub(r"<[^>]+>", "", COPY["en"]["alpha"]["intro"]),
        "address": {"@type": "PostalAddress", **ADDRESS},
        "sameAs": ["https://github.com/AlephTX"],
        "founder": {"@type": "Person", "name": "Neo", "url": f"{SITE_URL}/about/", "sameAs": [GITHUB]},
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
    if path == "about/":
        graph.append({
            "@type": "AboutPage",
            "url": canonical,
            "name": COPY[locale]["about"]["title"],
            "inLanguage": lang,
            "mainEntity": {"@id": organization["@id"]},
            "about": organization["founder"],
            "isPartOf": {"@id": f"{SITE_URL}/#website"},
        })
    if not path:
        film = COPY[locale]["alpha"]["film"]
        graph.append({
            "@type": "VideoObject",
            "name": film["name"],
            "description": film["description"],
            "thumbnailUrl": f"{SITE_URL}/{versioned(FILM_POSTER)}",
            "contentUrl": f"{SITE_URL}/{versioned('assets/film/alphawink-en.mp4')}",
            "uploadDate": "2026-12-16",
            "duration": "PT30S",
            "inLanguage": "en",
            "publisher": {"@id": f"{SITE_URL}/#organization"},
        })
    if report:
        fields = report[locale]
        graph.append({
            "@type": "Article",
            "url": canonical,
            "headline": fields["title"],
            "description": fields["summary"],
            "articleSection": fields["topic"],
            "inLanguage": lang,
            "image": image_url,
            "datePublished": report["date"],
            "dateModified": report.get("updated", report["date"]),
            "publisher": {"@id": organization["@id"]},
            "isPartOf": {"@id": f"{SITE_URL}/#website"},
        })
    if path == "products/":
        for key, slug, name, repo, *_ in PROJECTS:
            graph.append({
                "@type": "SoftwareApplication",
                "name": name,
                "url": f"{canonical}#{slug}",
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


def write_page(locale, path, name, description, body, *, redirect=None, title=None,
               indexed=True, not_found=False, report=None):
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
    nav_links = "\n".join(
        f'        <a href="{here}{route_path}"{current.get(route_path, "")}>{copy["nav"][route_path]}</a>'
        for route_path in NAV_ROUTES
    )
    footer = copy["footer"]
    legal_links = "\n".join(
        f'        <a href="{here}{page}/"{current.get(page + "/", "")}>{copy["legal"][page][0]}</a>'
        for page in LEGAL_ROUTES
    )
    profiles = " · ".join(
        f'<a href="{url}">{label} <span aria-hidden="true">↗</span></a>' for label, url in FOOTER_PROFILES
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
    image = report_cover(report) if report else versioned(f"assets/share-{locale}.png")
    image_url = f"{SITE_URL}/{image}"
    image_alt = name if report else copy["alpha"]["title_tag"]
    width, height = (880, 580) if report else (1200, 630)
    robots = "" if indexed else '\n  <meta name="robots" content="noindex, follow">'
    social = f"""
  <meta property="og:type" content="{"article" if report else "website"}">
  <meta property="og:site_name" content="AlphaWink">
  <meta property="og:title" content="{escape(page_title, quote=True)}">
  <meta property="og:description" content="{meta_description}">
  <meta property="og:url" content="{canonical}">
  <meta property="og:image" content="{image_url}">
  <meta property="og:image:alt" content="{escape(image_alt, quote=True)}">
  <meta property="og:image:width" content="{width}">
  <meta property="og:image:height" content="{height}">
  <meta property="og:locale" content="{og_locale}">
  <meta property="og:locale:alternate" content="{"en_US" if locale == "zh" else "zh_CN"}">
  <meta name="twitter:card" content="summary_large_image">
  <script type="application/ld+json">{structured_data(locale, path, canonical, image_url, report)}</script>""" if indexed else ""
    html = f"""<!-- Copyright 2025 vimday; SPDX-License-Identifier: Apache-2.0 -->
<!doctype html>
<html lang="{lang}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="{meta_description}">
  <meta name="theme-color" content="#f9f8f4">{robots}
  <title>{escape(page_title)}</title>
  <link rel="icon" href="{root}{versioned("favicon.ico")}" sizes="16x16 32x32 48x48" type="image/x-icon">
  <link rel="icon" href="{root}{versioned("favicon-32x32.png")}" sizes="32x32" type="image/png">
  <link rel="icon" href="{root}{versioned("favicon-96x96.png")}" sizes="96x96" type="image/png">
  <link rel="icon" href="{root}{versioned("favicon.svg")}" sizes="any" type="image/svg+xml">
  <link rel="apple-touch-icon" href="{root}{versioned(LOGO)}" sizes="180x180">
  <link rel="preload" href="{root}assets/fonts/instrument-sans.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="preload" href="{root}assets/fonts/baskervville.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="stylesheet" href="{root}{versioned("assets/site.css")}">
{head_links}{redirect_head}{social}
</head>
<body id="top">
  <a class="skip" href="#main">{copy["skip"]}</a>
  <header class="site-header">
    <div class="bar wrap">
      <a class="brand" href="{here}" aria-label="AlphaWink · {copy["nav"][""]}"{current.get("", "")}>
        {WORDMARK}
      </a>
      <button class="menu-toggle" type="button" aria-controls="navigation" aria-label="{copy["menu"]}" aria-expanded="false" hidden>
        <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" aria-hidden="true">
          <path d="M2 8h20M2 16h20"/><path d="M4 4l16 16M4 20 20 4"/>
        </svg>
      </button>
      <nav id="navigation" aria-label="{copy["nav_label"]}">
{nav_links}
        <a class="contact" href="mailto:{CONTACT}">{copy["alpha"]["contact"]} <span aria-hidden="true">↗</span></a>
      </nav>
    </div>
  </header>
  <main class="wrap" id="main" tabindex="-1">{body}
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
        <a class="language" href="{other}" lang="{other_lang}" hreflang="{other_lang}">{icon("globe", 17)} {other_label}</a>
      </nav>
    </div>
  </footer>
  <script src="{root}{versioned("assets/brand.js")}" defer></script>
</body>
</html>
"""
    html = re.sub(r" +$", "", html, flags=re.MULTILINE)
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
        f'<a class="text-link" href="/products/">{copy["products"]} <span aria-hidden="true">→</span></a></p>'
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
    (ROOT / "assets" / "wink.svg").write_text(engraving(), encoding="utf-8")
    notes = read_notes()
    reports = read_reports()
    market_notes = [note for note in notes if note["category"] != "data"]
    for locale in COPY:
        for path in ROUTES:
            render(locale, path, notes, reports)
        redirect_engineering_page(locale)
        write_legal_pages(locale)
        archive = COPY[locale]["research"]
        write_page(locale, "research/", archive["archive"], archive["archive_intro"], research_archive(reports, market_notes, locale))
        for report in reports:
            fields = report[locale]
            write_page(locale, report_path(report), fields["title"], fields["summary"],
                       report_body(report, locale), report=report)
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
