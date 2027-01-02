// service worker — كشك الحدث
const CACHE = 'kashk-20270102-129';
const PRECACHE = ["/", "/latest.html", "/offline.html", "/assets/style.css", "/assets/img/icon-192.png", "/assets/img/icon-512.png", "/assets/img/card-1200x630.png", "/site.webmanifest", "/news/سوهاج-ضبط-شخصين-بعد-التعدي-بالضرب-على-قائد-توك-توك-لخلاف-على-أولوية.html", "/assets/img/news/traffic.jpg", "/news/انقطاع-شبه-تام-للإنترنت-في-إيران-مع-استمرار-الضربات-الأمريكية.html", "/assets/img/news/tehran.jpg", "/news/طقس-السبت-2-يناير-معتدل-نهار-ا-وشديد-البرودة-ليل-ا-شبورة-كثيفة-وأمطار.html", "/assets/img/news/fog.jpg", "/news/التجمع-الخامس-تلفيات-بسياج-مول-تجاري-وضبط-4-أشخاص-حاولوا-إدخال-غير.html", "/assets/img/news/mall.jpg", "/news/الداخلية-تكشف-ملابسات-سقوط-شاب-في-ترعة-بالشرقية-وضبط-شخص-أعطاه-سيجارة.html", "/assets/img/news/zagazig.jpg", "/news/الداخلية-مشاجرة-بين-فتيات-داخل-مترو-الأنفاق-بسبب-التزاحم-وضبط-طرفي.html", "/assets/img/news/metro.jpg", "/news/الداخلية-ضبط-شخصين-بسوهاج-بتهمة-الترويج-لبيع-طائرات-درون-عبر-صفحة-على.html", "/assets/img/news/drone.jpg", "/news/الداخلية-تكشف-ملابسات-مقطع-مضايقة-فتاة-في-مصر-الجديدة-ليلة-رأس-السنة.html", "/assets/img/news/cairo-street.jpg", "/news/البحرين-تعلن-التصدي-لاعتداءات-جوية-إيرانية-وتؤكد-رفع-جاهزية-قواتها.html", "/assets/img/news/bahrain.jpg", "/news/كولومبيا-مقتل-29-عنصر-ا-من-جماعة-مسلحة-في-قصف-بإقليم-لا-واخيرا.html", "/assets/img/news/bogota.jpg", "/news/من-يناير-الحد-الأدنى-لأجور-القطاع-الخاص-8500-جنيه-وعلاوة-لا-تقل-عن.html", "/assets/img/news/egp.jpg", "/news/إيران-تعلن-تعرض-منشأة-فوردو-النووية-لهجوم-أمريكي-إسرائيلي.html", "/assets/img/news/fordow.jpg", "/news/وزير-النقل-يشرح-أسباب-تكرار-حوادث-القطارات-في-العياط-ويعلن-خطة-لتنظيم.html", "/assets/img/news/ramses.jpg", "/news/قطر-تعلن-التصدي-لهجمات-جوية-معادية-وتطالب-بالالتزام-بتعليمات-السلامة.html", "/assets/img/news/doha.jpg", "/news/السيطرة-على-حريق-داخل-ملاه-في-الزاوية-الحمراء-دون-إصابات.html", "/assets/img/news/fire.jpg"];
self.addEventListener('install', function(e){
  e.waitUntil(caches.open(CACHE).then(function(c){
    return Promise.all(PRECACHE.map(function(u){
      return c.add(new Request(u, {cache:'reload'})).catch(function(){});
    }));
  }).then(function(){ return self.skipWaiting(); }));
});
self.addEventListener('activate', function(e){
  e.waitUntil(caches.keys().then(function(ks){
    return Promise.all(ks.filter(function(k){ return k!==CACHE; }).map(function(k){ return caches.delete(k); }));
  }).then(function(){ return self.clients.claim(); }));
});
self.addEventListener('fetch', function(e){
  var req = e.request;
  if (req.method !== 'GET') return;
  var url = new URL(req.url);
  if (url.origin !== location.origin) return;
  if (req.mode === 'navigate') {
    e.respondWith(fetch(req).then(function(r){
      var cp = r.clone();
      caches.open(CACHE).then(function(c){ c.put(req, cp); });
      return r;
    }).catch(function(){
      return caches.match(req).then(function(m){ return m || caches.match('/offline.html'); });
    }));
    return;
  }
  e.respondWith(caches.match(req).then(function(m){
    if (m) return m;
    return fetch(req).then(function(r){
      var cp = r.clone();
      caches.open(CACHE).then(function(c){ c.put(req, cp); });
      return r;
    });
  }));
});
