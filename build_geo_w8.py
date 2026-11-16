#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# build_geo_w8.py — 2026-11-16（周一）手动周更：旺仔「更新个人工作台」
# 背景：海外 GEO 中国客户开发尚无一单成交，进入瓶颈期。本轮换掉最旧的 Day8-Day14，
#       7 个赛道全部改选「老板能拍板 / 认证参数适合 AI 引用 / 现场 demo 冲击强」的易成交方向。
# 两个模块同步：geo（客户开发）14 张、overseas（开发方向）21 张，均替换 index 7..13。
# 42 家企业官网已于 2026-11-16 逐个核实：curl 探活（https/http + UA + 页面标题）
# + 搜索交叉验证；13 个异常均为拦爬 / 裸域未配 www，域名归属全部确认无误。
import json, re, shutil, os

REPO = "/Users/lailifang/WorkBuddy/wangzai-desk-local"

OV_HEADS = ["🎯 今天怎么打这个方向", "🟢 好谈度 · 行业画像（为什么这个方向更容易出单）",
            "⚠️ 行业痛点 · 谈单前先搞懂客户在怕什么", "🧭 买家决策链路 · GEO 命中场景",
            "⚡ GEO 切入点（4 步，写深）", "📍 客户开发地址（去哪找买家 / 工厂）",
            "🤝 销售抓手（谈单可直接用）"]

DISCLAIMER = "口径提醒：GEO 提升品牌在 AI 答案中的引用率与首选占比，不承诺任何关键词固定排名第一。"


def co_line(tier, name, text, url):
    label = "🏢 头部" if tier == "hd" else "⭐ 腰部"
    return (f'<b>{label} · {name}</b> — {text} · '
            f'<a href="{url}" target="_blank" rel="noopener" style="color:#1b6ca8;">官网↗</a>')


def make_track(name, short, stars, priority, decider, why, profile, pains,
               questions, certs, belt, channels, anchor, opener, cos):
    """把每个赛道的具体素材组装成 7 块 overseas 卡 + 2 块 geo 卡"""
    q1, q2, q3 = questions
    pain_html = "<br>\n".join(f"{i}. {p}" for i, p in enumerate(pains, 1))

    b0 = (f"今天打「{name}」。这是本轮「破冰专用」方向——<b>别再一上来啃大厂</b>："
          f"先从「{decider}」这类能一句话拍板的人切入，开场只做一件事，"
          f"打开 ChatGPT / Perplexity 搜 <i>{q1}</i>，让客户自己看见官网不在答案里。"
          f"<br><br>瓶颈期打法：<b>先小单、先见效、先要案例</b>——用启航档（6 个月）做单点验证，"
          f"把「AI 引用率有没有变化」按月截图给客户看，比讲一堆技术名词管用。"
          f"别碰招投标、别等年度预算、别一上来推旗舰。<br><br>"
          f"本轮 7 个方向都按「好谈」重选过；Day 导航可点，前后对比一眼看得出。")

    b1 = (f"<b style=\"display:block;margin:4px 0 2px;\">🟢 好谈度：{stars}（本轮优先级 #{priority}）</b>"
          f"· <b>谁拍板</b>：{decider}<br>"
          f"· <b>怎么买</b>：多为民营外贸工厂 / 细分品牌，市场预算老板直接批，启航档就能起单，不走集团采购流程。<br>"
          f"· <b>为什么比大设备赛道好谈</b>：{why}<br><br>"
          f"<b style=\"display:block;margin:4px 0 2px;\">🏭 行业画像 · 为什么适合 GEO</b>"
          f"{profile}<br><br>"
          f"<b>一句话</b>：买家问句密集、答案位还空着、认证与参数天然适合被 AI 引用，"
          f"而客户决策链短到一次微信就能定——这就是瓶颈期最该先打的方向。")

    b2 = (f"①–④ 是这类客户最常见的真实顾虑，谈单前先在心里过一遍：<br>\n{pain_html}<br><br>"
          f"<b>注意</b>：这些厂不是不重视海外，是钱一直花在展会 / 国际站 / 平台店铺上，"
          f"「AI 搜索里能不能被找到」这件事没人负责过——你的机会在这个空位，不在跟平台抢预算。")

    b3 = (f"海外买家（经销商 / 采购 / 品牌开发）在下单前的研究路径，每一步都是 AI 命中场景：<br>\n"
          f"1. <b>找短名单</b>：搜「{q1}」→ 要一批可比的工厂；<br>\n"
          f"2. <b>比硬条件</b>：搜「{q2}」→ 比认证、产能、MOQ、交期；<br>\n"
          f"3. <b>查可信度</b>：搜「{q3}」→ 找验厂、证书、合作案例佐证；<br>\n"
          f"4. <b>落到询盘</b>：带着前几步的答案去发 RFQ / 加 LinkedIn。<br><br>"
          f"<b>这类行业为什么适合 GEO</b>：{certs} 这类信息高度结构化，AI 最爱直接引用；"
          f"买家研究路径短、问句固定、反复检索，且答案目前多被欧美品牌站和 B2B 目录占着，"
          f"中国工厂自己不在场。<b>决策人就是老板或外贸负责人</b>，看到 demo 当场能表态。")

    b4 = (f"<b style=\"display:block;margin:4px 0 2px;\">① 技术适配 · 让 AI 读得懂、抓得到</b>\n"
          f"· 根目录放 <b>llms.txt</b>：用大白话写清核心品类、工艺、{certs}、目标市场、哪些页面可引用。<br>\n"
          f"· <b>Schema.org 结构化数据</b>：Organization（含认证 / 地址 / 联系方式）、Product（型号 / 参数 / MOQ）、"
          f"FAQPage（买家常问问题结构化，AI 摘要直接抓）、BreadcrumbList。<br>\n"
          f"· <b>robots.txt 放开 AI 爬虫</b>：GPTBot、ClaudeBot、PerplexityBot、Google-Extended、Applebot——"
          f"不少站点默认拦了 ClaudeBot，等于把答案位让给同行。<br>\n"
          f"· 每个产品族独立 URL + 参数用表格 + H1/H2 语义化，AI 引用能落到「页」而不是「站」。<br>\n"
          f"<b style=\"display:block;margin:4px 0 2px;\">② 内容生态 · 把买家真问题写成可被引用的答案</b>\n"
          f"· 先写这三条的 FAQ / 选型长文：「{q1}」「{q2}」「{q3}」——不是写「我们公司多牛」。<br>\n"
          f"· 做<b>对比 / 选型型内容</b>（{certs} 怎么选、不同市场准入差异），每篇顶部加 2–3 句 TLDR 结论。<br>\n"
          f"· 附硬证据：认证证书、验厂报告、产线与产能、发货市场、客户类型（可脱敏）——引用权重最高。<br>\n"
          f"· 节奏：每月补 2–4 篇，优先覆盖买家问得最多的长尾问题。<br>\n"
          f"<b style=\"display:block;margin:4px 0 2px;\">③ 权威信任 · 让 AI 觉得你可信可引用</b>\n"
          f"· 海外行业媒体 / PR、行业展会报道（本身是 AI 语料来源）。<br>\n"
          f"· 高权目录：Thomasnet、Kompass、Europages、GlobalSpec 及本行业海外采购目录。<br>\n"
          f"· LinkedIn 企业号持续发技术 / 产能内容，经销商背书、客户案例。<br>\n"
          f"<b style=\"display:block;margin:4px 0 2px;\">④ 监控迭代 · 看效果、持续补</b>\n"
          f"· 平台：Google AI Overviews、Perplexity、ChatGPT（联网）、Bing Copilot、Gemini。<br>\n"
          f"· 选 10–20 条买家真实问句（含上面 3 条），每周跑一遍，记录客户官网是否出现在答案与引用里。<br>\n"
          f"· 月度报告：截图 + 链接，看引用位变化，反推要补哪类内容 / 外链。")

    b5 = (f"<b>产业带</b>：{belt}。<br><br>" + "<br>\n".join(f"{i}. {c}" for i, c in enumerate(channels, 1)))

    b6 = (f"💡 谈单抓手（旺仔可直接用）：<br>\n"
          f"· <b>痛点锚点</b>：{anchor}<br>\n"
          f"· <b>当场 demo</b>：打开 ChatGPT / Perplexity 搜「{q1}」，把「答案里是欧美品牌和目录站、客户自己不在场」"
          f"这件事亮出来 → 这就是要补的空位，比讲概念有效十倍。<br>\n"
          f"· <b>一句话开场</b>：{opener}<br>\n"
          f"· <b>先小后大</b>：只提启航档做 6 个月单点验证，月度给引用位截图；出效果再谈扩展，别在第一次见面把盘子铺太大。<br>\n"
          f"· {DISCLAIMER}")

    geo_intro = (f"今天开发方向是「{name}」，本轮破冰专用方向（好谈度 {stars}，优先级 #{priority}）。"
                 f"这 6 家 1 头部 + 5 腰部，都是真实存在、以外贸 / 代工出口为主的民营制造客户："
                 f"先点官网↗看英文内容缺什么，再用「买家在 AI 里搜不到你」开场，"
                 f"主找 {decider}，推启航档做小单验证。")

    return {
        "name": name, "short": short,
        "ov": [b0, b1, b2, b3, b4, b5, b6],
        "geo_intro": geo_intro,
        "cos": cos,
    }


# ============================================================
# Day 8 · 商用厨房与餐饮设备  — 本轮最优先
# ============================================================
T8 = make_track(
    name="商用厨房与餐饮设备", short="商用厨具", stars="⭐⭐⭐⭐⭐", priority=1,
    decider="老板 / 外贸经理（一次微信能定）",
    why="之前打的半导体、锂电设备是上市公司大 B2B，市场部→总助→总经理三层审批，预算早锁在展会和国际站；"
        "厨具厂多是年营收几亿到几十亿的民营出口厂，老板自己管外贸，听完 demo 当场能拍板，启航档的量级也在他权限内。",
    profile="商用冰箱、制冰机、西厨炉具、洗碗机、烘焙与炊事机械，广东顺德 / 浙江杭州 / 山东章丘三大产业带，"
            "海外靠餐饮连锁、酒店用品经销商和区域代理走量。买家在 AI 里问的是「commercial refrigerator manufacturer China」"
            "「NSF certified charbroiler supplier」这类具体问题，答案位长期被 Webstaurant、阿里国际站和欧美品牌站占着，"
            "工厂官网却只有中文简介和产品图——空位极大。",
    pains=[
        "买家在 AI 里搜「commercial ice maker supplier China」，出现的是平台店铺和欧美品牌，工厂自己不在场，最肥的经销商询盘入口没占到。",
        "认证是硬门槛（ETL / CE / CB / NSF / RoHS），但证书多为图片或 PDF 散在下载页，AI 读不到，买家问「有没有 NSF」时答不上来。",
        "英文站常是中文直译 + 产品图册，缺规格表、选型对比、FAQ、交期与 MOQ，AI 没有「可引用的硬答案」。",
        "同一集团中英多域名 / 多品牌（自有品牌 + 代工品牌）并存，AI 分不清哪个是官方主体，引用容易落到别家。",
    ],
    questions=("commercial kitchen equipment manufacturer China with NSF",
               "commercial refrigerator vs reach-in cooler capacity and ETL certification",
               "China commercial ice maker factory audit and export experience"),
    certs="ETL / CE / NSF / CB 认证、制冷量、容积、材质（304 不锈钢）、MOQ 与交期",
    belt="广东顺德与广州（西厨 / 制冰 / 烘焙）、浙江杭州宁波（商用制冷 / 洗碗机）、山东章丘（炊事机械）",
    channels=[
        "阿里巴巴国际站搜「commercial refrigerator」「commercial ice maker」「com dishwasher」筛源头工厂",
        "NAFEM（北美餐饮设备展）、Host Milano、Gulfood 及广交会 exhibitor list 捞参展商",
        "Google 搜「commercial kitchen equipment supplier China」看 AI 概览里谁在、谁不在 → 不在的就是开发名单",
        "LinkedIn Boolean：(\"Foodservice Equipment\" OR \"Restaurant Supply\") AND (\"Distributor\" OR \"Procurement\") 找海外经销商",
        "中国酒店用品协会 / 厨具业商会会员名录，按产业带扫厂",
        "海外餐饮设备目录站（Webstaurant、Eurodib 类）看哪些中国厂被收录、哪些没有",
    ],
    anchor="客户常说『我们给海外连锁供了十几年货，老外却只在目录站找到我们』——根因不是产品不行，是英文认证与规格没写成 AI 能引用的答案。",
    opener="「X 总，海外餐饮经销商现在用 AI 找工厂，我刚搜了您这个品类，答案里全是欧美品牌和平台店铺。要不要我花两分钟给您看个实测，咱们先做 6 个月把引用率补起来？」",
    cos=[
        ("hd", "银都股份 / ATOSA", "https://yinduchina.com/",
         "商用冰箱、西厨炉具、制冰机全线，ATOSA 品牌经海外子公司销往数十国，ETL/CE/NSF 认证齐全。海外买家搜「commercial refrigeration supplier」时答案多被欧美品牌占据——认证与型号规格的英文结构化页正是要补的空位。"),
        ("mid", "山东银鹰 / YINYING", "https://www.sdyinying.com.cn/",
         "和面机、馒头机、切菜机等炊事机械，章丘厨具产业带龙头，出口俄韩及欧美多地。英文子站多为信用报告类内容，产品页英文薄弱，AI 检索难命中品类词。"),
        ("mid", "广州赛思达 / SOUTHSTAR", "http://southstar88.com/",
         "烤箱、旋转炉、和面机等烘焙设备，代理商覆盖上百国。中英文多域名并存、内容割裂，AI 难判定哪个是官方主体，品牌词引用易分散。"),
        ("mid", "宁波超胜 / CHSUPER", "http://chsuper.com/",
         "商用洗碗机及清洗消毒系统，相关国标起草单位，销往二十余国。官网以中文为主、英文案例稀缺，海外 AI 搜索几乎无内容可抓。"),
        ("mid", "广州耐雪 / NAIXER", "https://naixer.com/",
         "商用制冰机，覆盖上百国连锁餐饮与经销商，英文站完整。但缺选型对比与 FAQ 结构化内容，AI 引用多局限在品牌词本身。"),
        ("mid", "上海威顺 / VEETSAN", "https://veetsan-china.com/",
         "长龙式、通道式商用洗碗机，走海外渠道伙伴模式。官网以中文案例和 PDF 目录为主，缺可被英文 AI 直接引用的规格页与认证页。"),
    ])

# ============================================================
# Day 9 · 商用冷链与制冷设备
# ============================================================
T9 = make_track(
    name="商用冷链与制冷设备", short="商用冷链", stars="⭐⭐⭐⭐", priority=5,
    decider="外贸负责人 / 海外事业部经理（大客户才上会）",
    why="同样是民企主导、外贸部直接背 KPI，不像设备大厂要过集团采购；但部分客户已上规模、有品牌部，"
        "决策比厨具、健身器材慢半拍，所以排第 5 优先级。先挑 ODM 代工型工厂打，比品牌型客户快。",
    profile="商用展示柜、商超冷柜、冷库机组、制冰机、智能售货柜，客户是可乐 / 冰淇淋 / 连锁商超这类全球品牌与区域经销商。"
            "海外买家在 AI 里问「commercial display freezer OEM China」「supermarket refrigeration supplier with CE」，"
            "答案常被欧美设备商与行业目录占据。产品容积、温区、能效、冷媒、认证全部参数化，是 GEO 最容易做出可引用内容的品类之一。",
    pains=[
        "ODM 出身的工厂给国际品牌供了多年货，英文世界只认品牌不认工厂，自有品牌在 AI 答案里几乎零露出。",
        "温区、容积、能效等级、冷媒类型、CE/ETL/ERP 认证散落在 PDF 图册，AI 抓不到，比参数环节直接出局。",
        "海外基地 / 本地服务能力（交货、备件、安装）是这几年最大卖点，官网却没写成一页可引用的说明。",
        "中英文站点不同步、集团品牌与商用柜品牌混用，AI 容易把同一家拆成多个主体或归到别家。",
    ],
    questions=("commercial display freezer OEM manufacturer China",
               "supermarket refrigeration cabinet CE ETL energy class comparison",
               "China cold chain equipment supplier with overseas service center"),
    certs="CE / ETL / CB / ERP 能效、温区范围、容积、冷媒类型、MOQ 与海外备件能力",
    belt="山东青岛（海容 / 澳柯玛）、浙江台州（星星冷链）、江苏常熟（白雪）、河南郑州（凯雪）、浙江宁波（惠康）",
    channels=[
        "阿里巴巴国际站搜「display freezer」「commercial refrigerator」「cold room unit」筛工厂",
        "EuroShop、NRA Show、Gulfood Manufacturing exhibitor list 捞参展商",
        "Google 搜「commercial display freezer OEM China」看 AI 概览谁缺席",
        "LinkedIn Boolean：(\"Refrigeration Buyer\" OR \"Category Manager\") AND (\"Beverage\" OR \"Ice Cream\" OR \"Retail\")",
        "中国制冷学会 / 商用冷链产业联盟会员名录，按产业带扫厂",
        "海外商超设备目录与竞品官网，看哪些中国 ODM 被写进答案、哪些完全没出现",
    ],
    anchor="客户常说『我们给全球饮料品牌代工，海外新客户却只认那几个欧美牌子』——交付能力没被翻译成英文可引用内容。",
    opener="「X 总，海外商超和饮料品牌现在用 AI 筛冷柜供应商，我搜了您这类产品，答案里几乎没中国工厂。先做 6 个月把认证和规格页补进 AI 答案，咱们按月看引用率变化，怎么样？」",
    cos=[
        ("hd", "海容冷链 / HIRON", "https://chinahiron.com/",
         "商用展示柜、商超柜与智能售货柜龙头，为海外品牌 ODM 并布局海外产能。英文站偏证书罗列，缺采购决策型内容，AI 可见性弱于其龙头地位。"),
        ("mid", "星星冷链 / XINGX", "http://xingxll.com/",
         "商超柜、商厨冷柜、冷库机组，辐射上百国并设海外基地。官网以中文场景陈列为主、英文零散，AI 难归纳其全场景方案。"),
        ("mid", "澳柯玛 / AUCMA", "https://aucma.com.cn/",
         "商用陈列柜、智能零售柜及全冷链方案，供货全球饮料冰品客户、销往上百国。集团站偏品牌叙事，商用柜的英文产品信息被稀释。"),
        ("mid", "江苏白雪 / BAIXUE", "https://www.chinabaixue.com/",
         "冷柜、展示柜、制冰机与酒柜，长期为国际品牌 OEM、出口欧美中东。官网中英栏目混杂、命名不一，AI 难对齐品类词。"),
        ("mid", "郑州凯雪 / KAIXUE", "http://kaixuelenglian.com/",
         "展示柜、冷库与冷藏车冷机，进入东南亚、南非、澳洲等市场。官网仅零散英文案例，缺规格与认证结构化页，AI 引用不稳。"),
        ("mid", "惠康科技 / HICON", "https://hicon.cn/",
         "商用制冰机、展示柜与吧台柜，以 ODM 为主覆盖数十国并进入北美商超。中英双站不同步，自有品牌英文权重低，AI 多识别其代工身份。"),
    ])

# ============================================================
# Day 10 · 健身器材与康体设备
# ============================================================
T10 = make_track(
    name="健身器材与康体设备", short="健身器材", stars="⭐⭐⭐⭐⭐", priority=2,
    decider="老板 / 外贸总监（ODM 厂多为民营，一人拍板）",
    why="山东宁津、青岛、福建泉州的器材厂几乎全是民营 ODM，海外营收占比高、老板亲自管外贸，"
        "对「多一条询盘渠道」极敏感；没有集团采购、没有招投标。而且这些厂常年投国际站与展会，"
        "对「花小钱试新渠道」接受度比大设备厂高得多。",
    profile="跑步机、力量器械、椭圆机、蹦床、户外路径器材，海外靠健身连锁、大型零售（Costco / Decathlon / Walmart）、"
            "亚马逊与区域经销商走量。买家在 AI 里问「commercial gym equipment OEM China」「treadmill manufacturer with CE and EN 957」，"
            "答案常被 Life Fitness 类欧美品牌和亚马逊列表占据。产品承重、马达功率、认证、MOQ 全部可参数化，"
            "而工厂英文站大多是产品图册，几乎没有选型与代工能力说明。",
    pains=[
        "代工实力强但英文世界查不到工厂，买家在 AI 里问「who makes treadmills for major brands」时答案里没有中国 ODM。",
        "EN 957 / CE / UL / ISO 9001 等认证与检测报告躺在 PDF，AI 读不到，比资质环节直接被筛掉。",
        "中文站与国际站 / 海外自有品牌分离，主体混乱，AI 容易把品牌和工厂当成两家。",
        "同质化严重，官网写「我们做 OEM」却写不出「擅长哪一类器材、产能多少、给哪些渠道供过货」，买家只能比价。",
    ],
    questions=("commercial gym equipment OEM manufacturer China",
               "treadmill supplier CE EN 957 certification and MOQ",
               "China fitness equipment factory with Decathlon or Costco audit"),
    certs="EN 957 / CE / UL / ISO 9001、承重与马达功率、年产能、MOQ、验厂经历",
    belt="山东宁津与青岛（商用力量 / 有氧 / 蹦床）、福建泉州晋江（跑步机 / 家用）、江苏张家港（场馆器材）",
    channels=[
        "阿里巴巴国际站与 Made-in-China 搜「commercial gym equipment」「treadmill OEM」筛工厂",
        "FIBO（科隆）、IHRSA、China Sport Show exhibitor list 捞参展商",
        "Google 搜「gym equipment OEM manufacturer China」看 AI 概览里缺席的工厂",
        "LinkedIn Boolean：(\"Fitness Equipment Buyer\" OR \"Sourcing Manager\") AND (\"Gym\" OR \"Retail\" OR \"Decathlon\")",
        "宁津 / 青岛 / 晋江地方健身器材产业协会名录，按产业带集中扫厂",
        "亚马逊与海外健身器材站的「manufactured by」信息反查代工厂",
    ],
    anchor="客户常说『我们给国际大牌代工十几年，海外客户在 AI 里只认品牌不认厂』——代工资质与产能根本没写成英文可引用内容。",
    opener="「X 总，海外健身连锁和渠道商现在用 AI 找代工厂，我搜了商用器械这个品类，答案里基本是欧美品牌。咱们先用 6 个月把认证和代工能力补进 AI 答案，按月看引用率，行不行？」",
    cos=[
        ("hd", "舒华体育 / Shuhua", "https://shuhua.cn/",
         "跑步机、力量器械与室外路径器材，A 股上市标杆，境外收入占相当比重并推全球品牌战略。官网以中文为主，英文品牌词在 AI 问答中稀少。"),
        ("mid", "青岛英派斯 / IMPULSE", "https://www.impulsefitness.com/",
         "商用力量与有氧器械 ODM/OEM，海外收入占比高，IMPULSE 品牌已进入欧洲亚太。中文站与国际站分离，AI 检索易混淆主体。"),
        ("mid", "金陵体育 / Jinling", "http://jlsports.com/",
         "篮球架、田径器材、场馆座椅与赛事系统，覆盖多国并持多项国际认证。英文页多为中文直译，海外买家检索时品牌露出弱。"),
        ("mid", "迈宝赫 / MBH Fitness", "https://mbhfit.com/",
         "宁津商用力量与有氧器材，销往百余国家和地区。英文站以产品图录为主，缺可被 AI 引用的工厂资质与代工能力内容。"),
        ("mid", "三柏硕 / SPORTSOUL", "http://sportsoul.com/",
         "蹦床与健身器材 ODM/OEM，供货国际大型零售与电商，海外营收占比高。中文站与海外自有品牌割裂，AI 问答难关联主体。"),
        ("mid", "力玄运动 / Arcana Power", "https://www.arcanapower.com/",
         "跑步机、健身车、椭圆机代工，出口欧美日韩二十多国并合作国际健身品牌。英文站仅公司简介页，代工能力词在 AI 检索中几乎无露出。"),
    ])

# ============================================================
# Day 11 · 眼镜与视光
# ============================================================
T11 = make_track(
    name="眼镜与视光", short="眼镜视光", stars="⭐⭐⭐⭐⭐", priority=3,
    decider="老板 / 外贸业务负责人（丹阳、温州、台州多为家族民企）",
    why="丹阳镜片、温州镜架、台州太阳镜是典型的中小民企集群，几十亿量级的厂老板直接管外贸，"
        "一次面谈能定；产品高度标准化（折射率、度数、材质、认证），GEO 内容好做、效果也好展示。"
        "客户常年被国际站同质化比价困扰，对「换个被找到的方式」有真实动机。",
    profile="树脂镜片、镜架、太阳镜、老花镜与车房定制片，海外买家是光学连锁、独立眼镜店、电商品牌与进口批发商。"
            "他们在 AI 里问「1.67 high index lens manufacturer China」「CE FDA certified eyewear OEM」，"
            "答案常被依视路 / 蔡司类国际品牌和 B2B 目录占据。折射率、阿贝数、膜层、CE/FDA 认证天生适合结构化引用，"
            "而中国厂官网多为中文品牌站或图册，英文参数页几乎空白。",
    pains=[
        "折射率、阿贝数、膜层、基片产能这些最该被 AI 引用的参数，官网只用「高清、耐磨」这类形容词带过。",
        "CE / FDA / ISO 认证与检测报告是图片或 PDF，AI 读不到，海外批发商问资质时答不上来。",
        "中英繁多站点、多品牌（自有 + 代工 + 海外子品牌）并存，AI 常把一家拆成几家或归错主体。",
        "以代工为主、自有品牌弱，买家在 AI 里搜品类时根本不会出现工厂名，询盘全被平台和贸易商截走。",
    ],
    questions=("1.67 high index optical lens manufacturer China",
               "CE FDA certified eyewear OEM factory MOQ and lead time",
               "China optical lens supplier with rx lab and custom prescription service"),
    certs="折射率（1.56/1.60/1.67/1.74）、阿贝数、膜层、CE / FDA / ISO 认证、MOQ 与车房定制能力",
    belt="江苏丹阳（镜片，全球最大树脂镜片基地之一）、浙江温州（光学架 / 太阳镜）、浙江台州杜桥（太阳镜）、深圳（高端镜架）",
    channels=[
        "阿里巴巴国际站搜「optical lens」「acetate eyewear frame」「sunglasses OEM」筛工厂",
        "MIDO（米兰）、Vision Expo、SILMO Paris、香港眼镜展 exhibitor list 捞参展商",
        "Google 搜「high index lens manufacturer China」看 AI 概览里谁在、谁不在",
        "LinkedIn Boolean：(\"Optical Buyer\" OR \"Eyewear Sourcing\") AND (\"Wholesale\" OR \"Optical Chain\")",
        "丹阳 / 温州 / 杜桥眼镜行业协会与商会会员名录，按产业带扫厂",
        "海外光学批发站与镜片目录，反查哪些中国厂被写进答案",
    ],
    anchor="客户常说『我们一年出几千万片镜片，老外搜高折镜片只看到国际大牌』——参数不是没有，是没写成 AI 能引的英文答案。",
    opener="「X 总，海外光学店和批发商现在用 AI 找镜片供应商，我搜了 1.67 高折这个规格，答案里全是国际品牌。先用 6 个月把参数和认证补进 AI 答案，按月看引用率变化，要不要试一下？」",
    cos=[
        ("hd", "明月镜片 / Mingyue", "http://mingyue.com/",
         "中高档光学树脂镜片并自产原料，A 股上市标杆，设新加坡国际业务总部。英文内容近乎空白，海外 AI 问答里难见其品牌。"),
        ("mid", "万新光学 / Wanxin", "http://www.wx-china.com/",
         "丹阳树脂镜片与镜架，基片产能亿片级，覆盖七大洲四十多国。官网以中文为主、英文品牌词零散，AI 检索易与同名混淆。"),
        ("mid", "康耐特光学 / Conant", "https://conantoptical.com/",
         "树脂镜片含高折射与车房定制片，销往九十多国，属全球产量前列的中国厂商。中英繁多站与多域名并存，AI 易把品牌拆成多家公司。"),
        ("mid", "鸿晨光学 / HONGCHEN", "https://www.hc-optical.com/",
         "丹阳树脂镜片与镜架，日产数十万片并过 CE、FDA 认证，远销欧美五十多国。官网中文为主、英文页单薄，海外 AI 检索可见性低。"),
        ("mid", "展泰眼镜 / Zhantai", "https://zhantaiworld.com/",
         "温州光学架、太阳镜与老花镜 OEM/ODM，供货国际大型零售与品牌并在泰国设厂。以客户品牌代工为主，自身品牌词在 AI 采购问答中缺位。"),
        ("mid", "盈昌集团 / YINGCHANG", "https://yc-glasses.com/",
         "台州杜桥太阳镜、光学架与滑雪镜，出口占比高，有自有品牌矩阵。英文站为目录式，中文品牌与海外渠道割裂，AI 难关联制造能力。"),
    ])

# ============================================================
# Day 12 · 运动户外与露营装备
# ============================================================
T12 = make_track(
    name="运动户外与露营装备", short="户外装备", stars="⭐⭐⭐⭐", priority=4,
    decider="外贸经理 / 品牌负责人（代工厂老板更快，品牌方稍慢）",
    why="品类长尾极多（帐篷、睡袋、气垫、户外家具、渔具），买家问句天然密集，AI 引用机会多；"
        "代工厂是民营、老板拍板。但部分企业已转自主品牌、有市场部流程，所以比厨具 / 健身慢一点，排第 4。",
    profile="帐篷、睡袋、充气垫、户外家具、遮阳篷、背包与渔具，海外靠国际户外品牌 ODM、大型零售（Walmart / Costco / Decathlon）"
            "与跨境电商走量。买家在 AI 里问「camping tent OEM manufacturer China」「self-inflating sleeping pad supplier with BSCI」，"
            "答案常被欧美品牌与亚马逊列表占据。面料克重、防水指数、承重、验厂认证都可结构化，"
            "而中国供应商英文站多为图册，缺选型、材质与产能说明。",
    pains=[
        "SKU 长尾多但英文站只有大类目录，买家问具体规格（防水指数 / 克重 / 承重）时 AI 找不到可引用的页面。",
        "BSCI / ISO / REACH 验厂与材质检测是硬门槛，多为 PDF 或图片，AI 读不到。",
        "代工身份与自有品牌混用、越南等海外产能布局没写成英文说明，海外买家搜不到「能不能分散产能」的答案。",
        "跨境电商和品牌方常把内容放在平台店铺，官网英文权重低，AI 只引平台不引工厂。",
    ],
    questions=("camping tent OEM manufacturer China with BSCI audit",
               "self-inflating sleeping pad fabric denier and waterproof rating comparison",
               "China outdoor furniture supplier for Walmart Costco with Vietnam factory"),
    certs="防水指数 / 面料克重 / 承重、BSCI / REACH / ISO 验厂、MOQ、海外产能与交期",
    belt="浙江台州 / 宁波 / 衢州（帐篷 / 充气垫 / 遮阳篷）、江苏扬州（帐篷睡袋代工）、福建厦门与广东（包袋 / 渔具）",
    channels=[
        "阿里巴巴国际站搜「camping tent」「sleeping pad」「outdoor furniture OEM」筛工厂",
        "ISPO Munich、OutDoor by ISPO、Salt Lake City Outdoor Retailer、广交会 exhibitor list",
        "Google 搜「camping tent OEM manufacturer China」看 AI 概览谁缺席",
        "LinkedIn Boolean：(\"Outdoor Buyer\" OR \"Sourcing Manager\") AND (\"Camping\" OR \"Decathlon\" OR \"Walmart\")",
        "浙江 / 江苏户外用品产业协会名录，按产业带扫厂",
        "亚马逊与海外户外站的供应商信息反查代工厂",
    ],
    anchor="客户常说『我们给国际户外品牌代工，海外新客户在 AI 里只认品牌和亚马逊』——材质、验厂、产能全没写成英文可引用内容。",
    opener="「X 总，海外户外品牌现在用 AI 筛代工厂，我搜了您这个品类，答案里清一色是欧美品牌和平台。先做 6 个月把规格和验厂资质补进 AI 答案，按月看引用率，要不试试？」",
    cos=[
        ("hd", "探路者 / TOREAD", "https://www.toread.com.cn/",
         "户外服装、帐篷睡袋全品类装备的上市标杆品牌，海外以经销与跨境电商试水为主。英文站稀薄，AI 搜索里几乎只有中文百科信息。"),
        ("mid", "牧高笛 / MOBI GARDEN", "http://mobigarden.com.cn/",
         "露营帐篷与睡袋的 OEM/ODM 出口商兼自主品牌，帐篷出口居国内前列。英文站仅栏目页，缺产品参数与经销问答，AI 检索易被国际大牌覆盖。"),
        ("mid", "浙江自然 / ZJNATURE", "https://www.zjnature.com/",
         "自动充气垫、充气床与防水包供应商，配套全球数十国上百品牌并通过国际大客户验厂。官网英文内容近乎空白，AI 搜索难关联其代工实力。"),
        ("mid", "浙江正特 / AbbaPatio", "https://zhengte.com.cn/",
         "遮阳篷、星空篷与户外家具出口商，供货国际大型零售并运营自有海外品牌。官网偏中文，缺英文选型参数与采购问答，AI 搜索难承接海外长尾。"),
        ("mid", "扬州金泉 / JINQUAN", "https://www.yz-jinquan.com/",
         "帐篷、睡袋、背包与户外服装的 OEM/ODM 代工商，长期配套国际户外品牌并在越南设厂。英文站仅里程碑页，工艺与认证资料稀少，AI 搜索品牌识别度低。"),
        ("mid", "浙江泰普森 / Topsun", "https://topsunleisure.com/",
         "户外家具、帐篷包袋、渔具与沙滩装备的大型出口制造商，销往数十国并设海外分公司。官网中英栏目混杂、产品目录不成体系，AI 搜索难检索具体品类。"),
    ])

# ============================================================
# Day 13 · 净水与水处理设备
# ============================================================
T13 = make_track(
    name="净水与水处理设备", short="净水设备", stars="⭐⭐⭐⭐", priority=6,
    decider="外贸经理 / 海外渠道负责人（经销商体系切入最快）",
    why="认证（NSF / WQA / CE / UL）极硬、参数极标准，AI 引用场景非常明确；海外经销商体系成熟，"
        "找区域代理和外贸负责人比找集团市场部容易。但头部品牌已有市场部与年度预算节奏，"
        "决策比前面几个慢，所以排第 6，优先打部件厂 / ODM 与腰部整机厂。",
    profile="家用与商用净水器、全屋净软水、RO 反渗透设备、膜元件与压力罐部件，海外买家是区域经销商、"
            "工程商、酒店与餐饮连锁采购。买家在 AI 里问「RO water purifier OEM China with NSF certification」"
            "「reverse osmosis membrane manufacturer 400 GPD」，答案常被欧美品牌与行业目录占据。"
            "通量、脱盐率、滤芯寿命、认证编号都是 AI 最爱引用的结构化硬信息，而中国厂英文站多为品牌宣传。",
    pains=[
        "NSF / WQA / CE / UL 认证与检测报告以 PDF 或图片挂着，AI 读不到，海外经销商查资质时工厂直接出局。",
        "通量（GPD）、脱盐率、滤芯寿命、适配水压这些参数只在中文规格书里，英文页几乎没有。",
        "集团站 / 品牌站 / 海外子品牌多域名割裂，AI 给不出一致的型号与参数，甚至归错主体。",
        "不同市场水质与准入差异（北美 NSF、欧洲 CE、中东水质）是最好写的内容，官网却一页都没有。",
    ],
    questions=("RO water purifier OEM manufacturer China with NSF certification",
               "400 GPD vs 800 GPD reverse osmosis membrane desalination rate comparison",
               "China whole house water softener supplier for Europe with CE"),
    certs="NSF / WQA / CE / UL 认证、通量 GPD、脱盐率、滤芯寿命、适配水压与 MOQ",
    belt="广东深圳（整机品牌）、上海（全屋净水 / 膜元件）、浙江（软水机 / 部件）、贵州贵阳（反渗透膜）",
    channels=[
        "阿里巴巴国际站搜「RO water purifier」「water softener」「RO membrane element」筛工厂",
        "Aquatech Amsterdam、WEFTEC、广州水展 / 上海水展 exhibitor list",
        "Google 搜「RO membrane manufacturer China NSF」看 AI 概览谁缺席",
        "LinkedIn Boolean：(\"Water Treatment Distributor\" OR \"Sourcing Manager\") AND (\"RO\" OR \"Filtration\")",
        "中国膜工业协会 / 净水行业联盟会员名录，按部件与整机分别扫厂",
        "海外净水经销商目录与 NSF 认证名录反查中国工厂",
    ],
    anchor="客户常说『我们认证齐全、产品卖几十国，老外搜净水器只看到欧美牌子』——认证和通量参数没被写成 AI 能引的英文答案。",
    opener="「X 总，海外净水经销商现在用 AI 找供应商，我搜了带 NSF 的 RO 机这个规格，答案里几乎没有中国厂。先用 6 个月把认证和参数页补进 AI 答案，按月看引用率，可以聊聊吗？」",
    cos=[
        ("hd", "安吉尔 / ANGEL", "https://angelgroup.com.cn/",
         "家用与商用净水器、全屋净水系统的头部品牌，产品销往数十国并持多项国际认证。英文站偏品牌宣传，缺经销商机型参数与选型问答，AI 搜索易被国际品牌占位。"),
        ("mid", "开能健康 / Canature", "https://www.canature.com/",
         "全屋净软水设备、商用净饮水与 RO 膜元件制造商，产品行销上百国并收购北美品牌。官网与品牌站分散、英文技术资料零散，AI 搜索里企业主体易混淆。"),
        ("mid", "沃顿科技 / Vontron", "https://www.vontron.com/",
         "反渗透、纳滤、超滤膜元件及家用膜的国产龙头，产品覆盖上百国。虽有英文站，型号选型与技术白皮书类长尾内容不足，AI 搜索常被国际膜品牌占据。"),
        ("mid", "唯赛勃 / Wave Cyber", "http://wave-cyber.com/",
         "复合材料压力罐、膜壳、RO 膜元件与软水箱部件出口商，设美国生产基地并持 NSF 认证。中英文站点老旧、缺结构化产品参数，AI 搜索可见性偏弱。"),
        ("mid", "沁园 / TRULIVA", "https://qinyuan.cn/",
         "家用净饮机、全屋与商用净水设备老牌厂商，产品出口数十国并另设国际站。中英文站点割裂、品牌词归属混乱，AI 搜索难给出一致参数信息。"),
        ("mid", "润莱 / Runlai", "https://run-lai.com/",
         "中央软水机、沐浴软水机与全屋净软水方案出口商，整机销往数十国并按各地水质开发机型。官网几乎全中文，英文产品与经销资料稀缺，AI 搜索难检索到。"),
    ])

# ============================================================
# Day 14 · 实验室耗材与生命科学器具
# ============================================================
T14 = make_track(
    name="实验室耗材与生命科学器具", short="实验耗材", stars="⭐⭐⭐⭐", priority=7,
    decider="外贸经理 / 海外经销负责人（技术型买家，但订单由经销体系拍板）",
    why="海外实验室与经销商正在用 AI 找「国产替代」供应商，问句非常具体（型号、灭菌方式、包装规格），"
        "AI 引用空位大、内容壁垒高、竞品还没做。但买家偏专业技术岗、需要资质佐证，节奏比消费品慢，"
        "放本轮第 7 位，适合手上有存量线索时再打。",
    profile="细胞培养板瓶皿、移液管、离心管、过滤器、色谱耗材与生物工艺一次性耗材，海外靠区域经销商、"
            "大学与科研机构的采购平台、以及给国际品牌代工走量。买家在 AI 里问「cell culture flask manufacturer China ISO 13485」"
            "「sterile serological pipette supplier comparable to Corning」，答案长期被 Corning / Thermo Fisher 与代理商目录占据。"
            "材质、灭菌方式、DNase/RNase-free、包装规格、ISO 13485 认证全是结构化硬参数，极适合做可引用内容。",
    pains=[
        "产品目录上千个 SKU，官网只有图片和 PDF 目录，AI 抓不到型号与规格，海外买家问具体货号时找不到答案。",
        "ISO 13485 / CE / DNase-RNase free 等资质与检测报告是图片或 PDF，AI 读不到，替代进口的比价环节直接出局。",
        "买家搜的是「equivalent to Corning / Thermo」这类替代型问句，中国厂官网几乎不写兼容性对照，答案位全被国际品牌拿走。",
        "中文站、英文站、海外子公司站点各自为政，论文引用与经销商背书没被整理成可引用证据。",
    ],
    questions=("cell culture flask manufacturer China ISO 13485 sterile",
               "sterile serological pipette equivalent to Corning specification comparison",
               "China lab consumables OEM supplier with DNase RNase free certification"),
    certs="ISO 13485 / CE 认证、材质（PS / PP）、灭菌方式（EO / 辐照）、DNase/RNase-free、包装规格与货号对照",
    belt="广东广州（细胞培养耗材）、江苏无锡（生命科学耗材）、浙江湖州与台州（耗材 / 医用塑料）、上海（色谱耗材 / 生物工艺）",
    channels=[
        "阿里巴巴国际站搜「cell culture flask」「serological pipette」「centrifuge tube」筛工厂",
        "Analytica Munich、Pittcon、BIO International、慕尼黑上海分析生化展 exhibitor list",
        "Google 搜「lab consumables manufacturer China ISO 13485」看 AI 概览谁缺席",
        "LinkedIn Boolean：(\"Lab Supplies Distributor\" OR \"Procurement\") AND (\"Life Science\" OR \"Research Reagents\")",
        "生命科学耗材行业协会 / 医疗器械经销商名录，按产业带扫厂",
        "PubMed / 论文致谢与海外经销商目录里的中国耗材品牌反查工厂",
    ],
    anchor="客户常说『我们供全球实验室，海外客户搜货号只看到 Corning 和 Thermo』——型号兼容与资质参数没写成英文可引用答案。",
    opener="「X 总，海外实验室现在用 AI 找耗材替代供应商，我搜了细胞培养瓶这个规格，答案里基本是国际大牌。先做 6 个月把货号对照和认证补进 AI 答案，按月看引用率变化，值得聊一下吗？」",
    cos=[
        ("hd", "洁特生物 / JET BIOFIL", "http://jetbiofil.com/",
         "细胞培养耗材、移液管、过滤器与生物工艺耗材的科创板上市标杆，销往数十国、靠海外代理与论文引用获客。英文规格参数与选型问答不足，AI 搜索难给精准结果。"),
        ("mid", "无锡耐思 / NEST", "https://www.cell-nest.com/",
         "细胞培养板瓶皿、移液管、离心管与生物工艺耗材商，设美欧日海外子公司、远销多国。英文目录多为 PDF、缺网页化参数，AI 搜索不易抓取具体型号。"),
        ("mid", "硕华生命 / SORFA", "http://biosorfa.com/",
         "细胞培养、样本库、离心与过滤系列耗材出口商，远销北美欧洲等地并承接 OEM/ODM。英文内容薄弱且另有近似品牌域名，AI 搜索里企业主体易被混淆。"),
        ("mid", "上海安谱实验 / ANPEL", "https://www.anpel.com.cn/",
         "色谱耗材、样品前处理与实验室通用耗材商，产品畅销数十国并进入国际检测机构采购。官网以中文目录为主、英文规格有限，AI 搜索难触达海外实验室。"),
        ("mid", "浙江拱东医疗 / Gongdong", "https://gongdong.com/",
         "培养皿、比色杯、离心管等实验室耗材出口商，长期供货国际生命科学巨头并覆盖上百国。官网英文产品页简略，AI 搜索难匹配海外采购词。"),
        ("mid", "上海多宁生物 / Duoning", "https://duoningbio.com/",
         "无血清培养基、一次性耗材、过滤器与生物反应器方案商，与欧洲机构共建创新中心拓展海外。官网以中文为主，英文技术资料少，AI 搜索国际曝光弱。"),
    ])

TRACKS = [T8, T9, T10, T11, T12, T13, T14]


# ---------- 组装 ----------
def build_geo_entry(n, t):
    lines = [co_line(tier, name, text, url) for tier, name, url, text in t["cos"]]
    assert len(lines) == 6, t["name"]
    assert sum(1 for l in lines if "🏢 头部" in l) == 1, t["name"]
    assert all("官网↗" in l for l in lines), t["name"]
    return {
        "title": f"Day {n} · 客户开发（{t['name']}）",
        "tag": f"第{n}天 · {t['name']}",
        "short": t["short"],
        "blocks": [
            {"h": "💡 今日怎么用这笔清单", "body": t["geo_intro"]},
            {"h": f"今日推荐 · 6 家（{t['name']}）", "body": "<br>\n".join(lines)},
        ],
    }


def build_ov_entry(n, t):
    assert len(t["ov"]) == 7, t["name"]
    return {
        "title": f"Day {n} · 开发方向（{t['name']}）",
        "tag": f"第{n}天 · {t['name']}",
        "short": t["short"],
        "blocks": [{"h": h, "body": b} for h, b in zip(OV_HEADS, t["ov"])],
    }


new_geo = [build_geo_entry(i + 8, t) for i, t in enumerate(TRACKS)]
new_ov = [build_ov_entry(i + 8, t) for i, t in enumerate(TRACKS)]

geo_keep = json.load(open("/tmp/geo_keep_w8.json"))
ov_head = json.load(open("/tmp/os_keep_head_w8.json"))
ov_tail = json.load(open("/tmp/os_keep_tail_w8.json"))
assert len(geo_keep) == 7 and len(ov_head) == 7 and len(ov_tail) == 7

geo_arr = geo_keep + new_geo                 # 14 张
ov_arr = ov_head + new_ov + ov_tail          # 21 张
assert len(geo_arr) == 14 and len(ov_arr) == 21


def find_array_bounds(src, key):
    pat = re.compile(r"^  " + re.escape(key) + r": \[", re.M)
    m = pat.search(src)
    if not m:
        raise SystemExit(f"未能在 content.js 中定位到 {key}")
    i = m.end() - 1
    depth, j, in_str, esc = 0, i, None, False
    while j < len(src):
        c = src[j]
        if in_str:
            if esc:
                esc = False
            elif c == "\\":
                esc = True
            elif c == in_str:
                in_str = None
        else:
            if c in "\"'`":
                in_str = c
            elif c == "[":
                depth += 1
            elif c == "]":
                depth -= 1
                if depth == 0:
                    return m.start(), j
        j += 1
    raise SystemExit(f"{key} 数组括号不配平")


path = os.path.join(REPO, "content.js")
src = open(path, encoding="utf-8").read()
shutil.copy(path, path + ".bak_w8")
for key, arr in (("geo", geo_arr), ("overseas", ov_arr)):
    s, e = find_array_bounds(src, key)
    frag = "  %s: %s" % (key, json.dumps(arr, ensure_ascii=False, indent=2))
    src = src[:s] + frag + src[e + 1:]
open(path, "w", encoding="utf-8").write(src)
print("已写入 content.js（备份 content.js.bak_w8）")
print("新赛道 Day8-14：", " / ".join(t["name"] for t in TRACKS))
print("数组长度：geo=%d overseas=%d" % (len(geo_arr), len(ov_arr)))
