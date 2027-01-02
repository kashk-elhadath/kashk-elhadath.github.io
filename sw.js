// service worker — كشك الحدث
const CACHE = 'kashk-20270102-149';
const PRECACHE = ["/", "/latest.html", "/offline.html", "/assets/style.css", "/assets/img/icon-192.png", "/assets/img/icon-512.png", "/assets/img/card-1200x630.png", "/site.webmanifest", "/news/نيويورك-انفجار-شاحنة-في-إيست-فيليج-يسفر-عن-8-إصابات-وتهمة-تعريض-للخطر.html", "/assets/img/news/nyc-explosion.jpg", "/news/بريطانيا-تحظر-مدى-الحياة-بيع-التبغ-لمن-و-لد-في-2009-أو-بعده-أول-دولة.html", "/assets/img/news/tobacco.jpg", "/news/مصر-تسند-4-قطاعات-جديدة-للتنقيب-عن-الذهب-لشركة-سيبا-باستثمارات-كندية.html", "/assets/img/news/gold.jpg", "/news/إسرائيل-تؤجل-مباريات-الدوري-الممتاز-والوطني-على-خلفية-التصعيد-مع-إيران.html", "/assets/img/news/football.jpg", "/news/عون-يحذر-من-توريط-لبنان-في-تداعيات-المواجهة-بين-أمريكا-وإسرائيل-وإيران.html", "/assets/img/news/beirut.jpg", "/news/سنتكوم-تنشر-صور-ا-لانطلاق-مقاتلات-من-حاملة-طائرات-ضمن-عملية-الغضب.html", "/assets/img/news/f35.jpg", "/news/الطيران-المدني-الإماراتي-يفع-ل-خطط-الاستجابة-للمستجدات-التشغيلية.html", "/assets/img/news/airport.jpg", "/news/وثائق-استخباراتية-ينشرها-البيت-الأبيض-سيناريوهات-افتراضية-لهجمات.html", "/assets/img/news/telaviv.jpg", "/news/البيت-الأبيض-استخباراتنا-ترصد-تصاعد-ا-في-مخططات-الحرس-الثوري-لاغتيال.html", "/assets/img/news/trump.jpg", "/news/ترامب-إيران-تسعى-لتحويل-الفنتانيل-إلى-سلاح-كيميائي.html", "/assets/img/news/tehran.jpg", "/news/ترامب-يحث-الكونغرس-والعالم-على-الاطلاع-على-معلومات-استخبارية-رفعت.html", "/assets/img/news/trump.jpg", "/news/الوكالة-الذرية-تطلب-من-إيران-توضيحات-بشأن-السلامة-النووية-بعد-قصف.html", "/assets/img/news/fordow.jpg", "/news/أبوظبي-إصابة-شخص-من-الجنسية-النيبالية-وأضرار-مادية-بسقوط-شظايا-على.html", "/assets/img/news/abu-dhabi.jpg", "/news/الحرس-الثوري-الإيراني-يحظر-رسو-ناقلات-النفط-في-موانئ-الخليج-وبحر-عمان.html", "/assets/img/news/oil.jpg", "/news/السعودية-اعتراض-وتدمير-صاروخين-باليستيين-أ-طلقا-من-إيران-باتجاه-الخرج.html", "/assets/img/news/riyadh.jpg"];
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
