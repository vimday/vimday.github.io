"""Public fixtures behind the three product demonstrations.

Values are published snapshots, not live estimates. Each example links to
the corresponding revision, so its results stay reproducible as main moves.
"""

from html import escape

ALEPH_FIXTURE = "https://github.com/AlephTX/aleph-tx/blob/6bc73f6a8cc4edad71227bcb3ae49361642a8f5f/scripts/test_pair_basis_replay.py#L180-L202"
OASIS_REPORT = (
    "https://github.com/vimday/oasis-agent/blob/6fea107794f2f2d978c9e569cb705f4e87031a34/docs/verification/"
    "RUST_SUB2MS_GATE1_PASS_AND_PROTOFEE_BACKTEST_20261226.md"
)
STORYBOARD = "https://github.com/vimday/alpha-movie/blob/32f2abdf222afcccf0bcd036f1f90ee4c5b23c26/examples/elevator/storyboard.json"

# Shot duration in frames, asset identifier, and the two descriptions.
SHOTS = (
    (48, "A", "The elevator stops at 17. The floor number is added in the edit.",
     "电梯停在 17 楼。用第一条素材的前两秒，在后期合成楼层数字。"),
    (48, "B", "The doors open. A courier extends a parcel into an empty hallway.",
     "电梯门打开，快递员把纸箱递向空无一人的走廊。"),
    (48, "B", "The courier pulls the parcel back. The same performance continues across the cut.",
     "快递员收回箱子。动作延续上一镜，两镜共用同一条表演素材。"),
    (72, "C", "A voice comes over the intercom. The courier squeezes a corner of the box. Record the voice separately.",
     "对讲机里传来声音。快递员捏皱了箱角，画外音单独录制。"),
    (48, "A", "Back to the floor indicator. Use the last two seconds of the first take.",
     "镜头切回楼层显示窗。复用第一条素材的后两秒。"),
    (24, None, "Cut to black. A delivery chime sounds from inside the box.",
     "画面切黑一秒。箱子里响起签收提示音，黑场在本地完成。"),
)


def queue(zh):
    for label, wait, note in (
        ("可见队列" if zh else "Visible queue", 3675,
         "模拟挂单排在同价位的可见订单之后。这是组合 A 的累计等待时间。" if zh else
         "Portfolio A joins behind visible orders at the same price. The bar shows its total wait."),
        ("队首" if zh else "First in line", 925,
         "假设前方没有排队量。行情和退出规则不变，组合 A 的累计等待时间缩短。" if zh else
         "Assume no orders ahead. With the same market data and exit rule, portfolio A spends less time waiting."),
    ):
        yield label, f"{wait:,} ms", note, wait / 4000


def fees(zh):
    for label, count, note in (
        ("路由方案" if zh else "Route choice", 659,
         "计入 Uniswap v4 协议费后，这些模拟赎回的路由方案发生变化。" if zh else
         "Including the Uniswap v4 protocol fee changed the route for these simulated redemptions."),
        ("成本估算" if zh else "Cost estimate", 1579,
         "忽略协议费会低估这些交易的执行成本。" if zh else
         "Omitting the fee understated the estimated execution cost of these trades."),
    ):
        yield label, f"{count:,} / 1,581", note, count / 1581


def timeline(zh):
    frame = 0
    for index, (duration, take, english, chinese) in enumerate(SHOTS, 1):
        start = frame // 24
        frame += duration
        label = ("素材 " if zh else "Take ") + take if take else ("黑场" if zh else "Black")
        yield f"S{index:02}", f"00:{start:02} – 00:{frame // 24:02}  ·  {label}", chinese if zh else english, None


def example(key, locale):
    zh = locale == "zh"
    choices, legend, source, link = {
        "aleph": (queue, "合成行情  /  挂单等待时间  ·  0–4 秒" if zh else "Synthetic replay  /  Wait time  ·  0–4 s",
                  ALEPH_FIXTURE, "查看测试用例" if zh else "See test case"),
        "oasis": (fees, "固定快照  /  受影响的赎回" if zh else "Fixed snapshot  /  Redemptions affected",
                  OASIS_REPORT, "查看实验记录" if zh else "Read experiment"),
        "movie": (timeline, "分镜时间轴  /  24 帧每秒" if zh else "Storyboard  /  24 fps",
                  STORYBOARD, "查看原始分镜" if zh else "Open storyboard"),
    }[key]
    panels = []
    for i, (label, value, description, ratio) in enumerate(choices(zh)):
        option = f"{key}-example-{i}"
        bar = "" if ratio is None else (
            f'<div class="measure" aria-hidden="true"><span style="width:{ratio:.3%}"></span></div>'
        )
        panels.append(f"""
            <input class="choice" type="radio" id="{option}" name="{key}-example"
                   aria-describedby="{option}-reading"{" checked" if i == 0 else ""}>
            <label for="{option}">{escape(label)}</label>
            <div class="reading" id="{option}-reading">
              <strong>{escape(value)}</strong>{bar}
              <p>{escape(description)}</p>
            </div>""")
    return f"""
        <fieldset class="example">
          <legend>{legend}</legend>
          <div class="example-options">{"".join(panels)}
          </div>
          <a class="text-link" href="{source}">{link} <span aria-hidden="true">↗</span></a>
        </fieldset>"""
