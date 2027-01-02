// service worker — كشك الحدث
const CACHE = 'kashk-20270102-159';
const PRECACHE = ["/", "/latest.html", "/offline.html", "/assets/style.css", "/assets/img/icon-192.png", "/assets/img/icon-512.png", "/assets/img/card-1200x630.png", "/site.webmanifest", "/news/التلفزيون-الإيراني-مقتل-وزير-العلوم-الأسبق-كامران-دانشجو-في-الضربات.html", "/assets/img/news/daneshjou.jpg", "/news/ميناء-صحار-الع-ماني-يطلب-من-السفن-المغادرة-فور-ا-وواشنطن-توقف-تأمين.html", "/assets/img/news/hormuz.jpg", "/news/هبة-مجدي-تنشر-لأول-مرة-صور-ا-من-رحلة-علاجها-من-السرطان-في-وداع-2026.html", "/assets/img/news/heba.jpg", "/news/أبوظبي-إصابة-شخص-من-الجنسية-الهندية-إثر-اعتراض-مسي-رة-وسقوط-شظايا-في.html", "/assets/img/news/abu-dhabi.jpg", "/news/منحة-العمالة-غير-المنتظمة-2027-1500-جنيه-عن-كل-مناسبة-وإجمالي-يصل-إلى.html", "/assets/img/news/labor.jpg", "/news/الإمارات-تدين-العدوان-الإيراني-وتقول-إنه-أسفر-عن-مقتل-شخص-وإصابة-13.html", "/assets/img/news/abu-dhabi.jpg", "/news/مصر-للطيران-تعل-ق-رحلاتها-إلى-6-وجهات-والاضطرابات-تعم-مطارات-المنطقة.html", "/assets/img/news/flights.jpg", "/news/قطر-للطاقة-تعل-ق-جميع-العمليات-في-موانئ-راس-لفان-ومسيعيد-وتطلب-من.html", "/assets/img/news/qatarenergy.jpg", "/news/إعلام-قبرصي-رصد-3-صواريخ-إيرانية-أ-طلقت-باتجاه-البلاد-وإنذار-مبكر-في.html", "/assets/img/news/cyprus.jpg", "/news/تعز-القوات-الحكومية-تعلن-إحباط-هجوم-حوثي-شرق-المدينة-وغارات-جوية.html", "/assets/img/news/taiz.jpg", "/news/نيويورك-انفجار-شاحنة-في-إيست-فيليج-يسفر-عن-8-إصابات-وتهمة-تعريض-للخطر.html", "/assets/img/news/nyc-explosion.jpg", "/news/بريطانيا-تحظر-مدى-الحياة-بيع-التبغ-لمن-و-لد-في-2009-أو-بعده-أول-دولة.html", "/assets/img/news/tobacco.jpg", "/news/مصر-تسند-4-قطاعات-جديدة-للتنقيب-عن-الذهب-لشركة-سيبا-باستثمارات-كندية.html", "/assets/img/news/gold.jpg", "/news/إسرائيل-تؤجل-مباريات-الدوري-الممتاز-والوطني-على-خلفية-التصعيد-مع-إيران.html", "/assets/img/news/football.jpg", "/news/عون-يحذر-من-توريط-لبنان-في-تداعيات-المواجهة-بين-أمريكا-وإسرائيل-وإيران.html", "/assets/img/news/beirut.jpg"];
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
