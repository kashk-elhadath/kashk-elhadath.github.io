// service worker — كشك الحدث
const CACHE = 'kashk-20270102-176';
const PRECACHE = ["/", "/latest.html", "/offline.html", "/assets/style.css", "/assets/img/icon-192.png", "/assets/img/icon-512.png", "/assets/img/card-1200x630.png", "/site.webmanifest", "/news/الدفاع-المدني-السعودي-12-وفاة-و13-إصابة-بسقوط-شظايا-صاروخين-إيرانيين.html", "/assets/img/news/riyadh.jpg", "/news/كثافة-غير-معتادة-للطائرات-فوق-مصر-والسعودية-الممر-البديل-لرحلات-أوروبا.html", "/assets/img/news/airspace.jpg", "/news/لوفتهانزا-والخطوط-الفرنسية-توقفان-رحلاتهما-إلى-تل-أبيب-وبيروت-ودبي.html", "/assets/img/news/lufthansa.jpg", "/news/السعودية-تدين-الاعتداءات-الإيرانية-السافرة-على-الإمارات-والبحرين-وقطر.html", "/assets/img/news/saudi-condemn.jpg", "/news/مواجهات-غوبالغانج-مقتل-6-وإصابة-12-بين-أنصار-الشيخة-حسينة-وقوات-الأمن.html", "/assets/img/news/bangladesh.jpg", "/news/العراق-الإعلام-الأمني-يعلن-ارتفاع-ضحايا-الاعتداءات-إلى-42-شهيد-ا-و165.html", "/assets/img/news/iraq-toll.jpg", "/news/الأمم-المتحدة-تحذر-دارفور-تواجه-كارثة-غذائية-والنزوح-يتصاعد-في-النيل.html", "/assets/img/news/darfur.png", "/news/إيركايرو-تعديلات-على-رحلات-8-وجهات-منها-دمشق-وعم-ان-والكويت-وتشغيل.html", "/assets/img/news/aircairo.jpg", "/news/السوبر-المصري-في-قطر-مهدد-بالإلغاء-واتحاد-الكرة-ينتظر-رد-الاتحاد.html", "/assets/img/news/super-cup.webp", "/news/مصر-تحذر-من-انزلاق-المنطقة-إلى-مزيد-من-عدم-الاستقرار-وتدعو-إلى-وقف.html", "/assets/img/news/mfa-statement.jpg", "/news/الأردن-يعلن-إسقاط-7-صواريخ-إيرانية-ومسؤول-عسكري-440-استهداف-ا-منذ.html", "/assets/img/news/jordan-missiles.jpg", "/news/النفط-يقفز-في-التداولات-المشفرة-خام-غرب-تكساس-88-27-دولار-ا-وبرنت-97.html", "/assets/img/news/oil-crypto.jpg", "/news/القدس-إصابة-فلسطينيين-بشظايا-صاروخية-وإغلاق-المسجد-الأقصى-وإخلاء.html", "/assets/img/news/quds-aqsa.jpg", "/news/السفارتان-الأميركيتان-في-الرياض-وبغداد-تتعرضان-لهجمات-صواريخ-ومسي-رات.html", "/assets/img/news/riyadh.jpg", "/news/إيران-نحو-100-قتيل-و389-مصاب-ا-في-ضربات-السبت-وإسرائيل-تعلن-استهداف.html", "/assets/img/news/fordow.jpg"];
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
