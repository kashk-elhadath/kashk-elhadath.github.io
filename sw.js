// service worker — كشك الحدث
const CACHE = 'kashk-20270102-168';
const PRECACHE = ["/", "/latest.html", "/offline.html", "/assets/style.css", "/assets/img/icon-192.png", "/assets/img/icon-512.png", "/assets/img/card-1200x630.png", "/site.webmanifest", "/news/السوبر-المصري-في-قطر-مهدد-بالإلغاء-واتحاد-الكرة-ينتظر-رد-الاتحاد.html", "/assets/img/news/super-cup.webp", "/news/مصر-تحذر-من-انزلاق-المنطقة-إلى-مزيد-من-عدم-الاستقرار-وتدعو-إلى-وقف.html", "/assets/img/news/mfa-statement.jpg", "/news/الأردن-يعلن-إسقاط-7-صواريخ-إيرانية-ومسؤول-عسكري-440-استهداف-ا-منذ.html", "/assets/img/news/jordan-missiles.jpg", "/news/النفط-يقفز-في-التداولات-المشفرة-خام-غرب-تكساس-88-27-دولار-ا-وبرنت-97.html", "/assets/img/news/oil-crypto.jpg", "/news/القدس-إصابة-فلسطينيين-بشظايا-صاروخية-وإغلاق-المسجد-الأقصى-وإخلاء.html", "/assets/img/news/quds-aqsa.jpg", "/news/السفارتان-الأميركيتان-في-الرياض-وبغداد-تتعرضان-لهجمات-صواريخ-ومسي-رات.html", "/assets/img/news/riyadh.jpg", "/news/إيران-نحو-100-قتيل-و389-مصاب-ا-في-ضربات-السبت-وإسرائيل-تعلن-استهداف.html", "/assets/img/news/fordow.jpg", "/news/الداخلية-القطرية-هجوم-مسي-رة-على-مبنى-السفارة-الأميركية-في-الدوحة-دون.html", "/assets/img/news/doha.jpg", "/news/الجيش-الكويتي-مقتل-3-مصريين-وإصابة-3-آخرين-جراء-هجمات-إيرانية-على.html", "/assets/img/news/kuwait.jpg", "/news/التلفزيون-الإيراني-مقتل-وزير-العلوم-الأسبق-كامران-دانشجو-في-الضربات.html", "/assets/img/news/daneshjou.jpg", "/news/ميناء-صحار-الع-ماني-يطلب-من-السفن-المغادرة-فور-ا-وواشنطن-توقف-تأمين.html", "/assets/img/news/hormuz.jpg", "/news/هبة-مجدي-تنشر-لأول-مرة-صور-ا-من-رحلة-علاجها-من-السرطان-في-وداع-2026.html", "/assets/img/news/heba.jpg", "/news/أبوظبي-إصابة-شخص-من-الجنسية-الهندية-إثر-اعتراض-مسي-رة-وسقوط-شظايا-في.html", "/assets/img/news/abu-dhabi.jpg", "/news/منحة-العمالة-غير-المنتظمة-2027-1500-جنيه-عن-كل-مناسبة-وإجمالي-يصل-إلى.html", "/assets/img/news/labor.jpg", "/news/الإمارات-تدين-العدوان-الإيراني-وتقول-إنه-أسفر-عن-مقتل-شخص-وإصابة-13.html", "/assets/img/news/abu-dhabi.jpg"];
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
