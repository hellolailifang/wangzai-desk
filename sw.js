// 离线缓存策略
// v119（2026-09-28）：客户开发（geo）滚动换血 —— Day3 换「宠物用品出海」、
//   Day4 换「医疗器械与健康设备」，共 12 家中国企业（各 1 家头部 + 5 家腰部），同步 dist 部署；
// v115（2026-09-21）：客户开发（geo）滚动换血 —— Day1 换「两轮车与电动出行」、
//   Day2 换「机器人与智能装备」，共 12 家中国企业（各 1 家头部 + 5 家腰部），同步 dist 部署；
// v114（2026-09-21）：社媒模块新增抖音周更第 11 周推荐，同步 dist 部署；
// v93（2026-09-04）：HTML / JS（含 content.js）改为「网络优先」，手机端打开即见最新内容；
//   图片等静态资源仍走 stale-while-revalidate（省流量、秒开）。
//   旧版全部走 stale-while-revalidate，导致手机端每次打开先看旧缓存，内容"永远慢一天"。
// v143（2026-12-03）：心理学（overseas）7 课全面重写为考试标准深度版——每课含概念定义/经典实验(作者年份样本数据)/理论框架/销售与人际应用/易错辨析/自测题，通勤 10–30 分钟
// v142（2026-12-02）：运动装备墙照片格按 3:4 竖图适配（aspect-ratio 3/4），一行 5 个、小屏 4 个，竖图完整不裁切；配套缩小＋按钮与删除按钮
// v141（2026-12-02）：「社媒内容」→「个人标签」（朋友圈立人设，5 周 × 3 条方向，非工作相关）；运动装备墙上下排列、每组上限 50 张、只显示已传照片 + ＋按钮
// v140（2026-11-30）：三个模块替换 —— 客户开发→游泳技巧（周二/四/六/日训练，图解+视频关键词）、全球新闻热点→运动装备（服装/配件双组照片墙，本地上传）、开发方向→心理学入门（7 课 + 迈尔斯《社会心理学》）；同步删除实时新闻抓取逻辑
// v139（2026-11-30）：「旺仔的饮食」新增第四类「高钾食物」——吃咸了排身体蓄水；列香蕉/橙子/土豆/菠菜/豆类/椰子水清单 + 钠钾平衡原理 + 肾功能/降压药安全边界；tag 改三大类→四大类
const CACHE = 'wz-desk-v143';  // v143 · 2026-12-03 心理学7课考试标准深度版；v142 · 装备墙3:4竖图/一行5个

// 需要「网络优先」的关键文件：内容/逻辑变了必须立刻生效
const NETWORK_FIRST_RE = /(\/$|\/(index\.html|content\.js|en_practice\.js|manifest\.webmanifest)$)/;

const FILES = ['./', './index.html', './icon.png', './manifest.webmanifest', './content.js', './en_practice.js',
  './assets/home-bg.webp', './assets/home-avatar.webp', './assets/quick-icon.webp', './assets/luffy.webp', './assets/robin.png', './assets/zoro.webp', './assets/sabo.webp', './assets/garp.webp',
  './assets/ace.webp', './assets/sanji.webp', './assets/nami.png', './assets/chopper.webp', './assets/usopp.webp',
  './assets/face-fallback.svg', './assets/social_av.svg',
  './assets/route_0.svg', './assets/route_1.svg', './assets/route_2.svg', './assets/route_3.svg',
  './assets/route_4.svg', './assets/route_5.svg', './assets/route_6.svg', './assets/route_7.svg',
  './assets/route_8.svg', './assets/route_9.svg', './assets/route_10.svg', './assets/route_11.svg',
  './assets/route_12.svg', './assets/route_13.svg', './assets/route_ph.svg'
];

self.addEventListener('install', e => {
  e.waitUntil(caches.open(CACHE).then(c => c.addAll(FILES)).then(() => self.skipWaiting()));
});
self.addEventListener('activate', e => {
  e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim()));
});

// 网络优先：给网络 TIMEOUT 毫秒的机会，超时或失败才回退缓存（离线可用）
// 若超时后网络又回来了，且内容与缓存不同 → 通知页面显示"有新内容，点此刷新"
function networkFirst(req, cache, timeout){
  return new Promise(resolve => {
    let settled = false;
    const finish = (res) => { if(settled) return; settled = true; clearTimeout(timer); resolve(res); };
    const timer = setTimeout(() => {
      if(settled) return;
      settled = true;                       // 先让用户看到缓存内容，保证秒开
      cache.match(req).then(c => resolve(c || fetch(req)));
    }, timeout);

    fetch(req).then(res => {
      if(!res || res.status !== 200){ finish(res); return; }
      // 与缓存比对：内容有变则提示页面刷新
      cache.match(req).then(cached => {
        if(cached){
          Promise.all([cached.clone().text(), res.clone().text()]).then(([a, b]) => {
            if(a !== b) notifyUpdate();
          }).catch(()=>{});
        }
        cache.put(req, res.clone());
        finish(res);
      });
    }).catch(() => {
      cache.match(req).then(c => finish(c || Response.error()));
    });
  });
}
function notifyUpdate(){
  self.clients.matchAll({includeUncontrolled:true}).forEach(c => c.postMessage({type:'WZ_CONTENT_UPDATED'}));
}

// stale-while-revalidate：静态资源（图片等）
function staleWhileRevalidate(req, cache){
  const networkFetch = fetch(req).then(res => {
    if(res && res.status === 200) cache.put(req, res.clone());
    return res;
  }).catch(() => null);
  return cache.match(req).then(cached => {
    if(cached){ networkFetch.catch(()=>{}); return cached; }
    return networkFetch.then(res => res || Response.error());
  });
}

self.addEventListener('fetch', e => {
  if (e.request.method !== 'GET') return;
  const url = new URL(e.request.url);

  // 外部 API（如天气、RSS）：不缓存，离线时直接失败，让页面走降级 UI
  if (url.origin !== self.location.origin) {
    e.respondWith(fetch(e.request).catch(() => new Response('', {status: 503, statusText: 'offline'})));
    return;
  }

  e.respondWith(
    caches.open(CACHE).then(cache => {
      // 导航请求（打开页面）与内容/逻辑文件：网络优先，超时 3000ms 回退缓存
      if (e.request.mode === 'navigate' || NETWORK_FIRST_RE.test(url.pathname)) {
        return networkFirst(e.request, cache, 3000);
      }
      return staleWhileRevalidate(e.request, cache);
    })
  );
});
