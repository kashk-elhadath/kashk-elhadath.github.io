// service worker — كشك الحدث
const CACHE = 'kashk-20270102-110';
const PRECACHE = ["/", "/latest.html", "/offline.html", "/assets/style.css", "/assets/img/icon-192.png", "/assets/img/icon-512.png", "/assets/img/card-1200x630.png", "/site.webmanifest", "/news/مهرجان-الإسكندرية-السينمائي-يهدي-دورته-الـ42-لمحمد-منير-ويحتفي-بمئوية.html", "/assets/img/news/cinema.jpg", "/news/مصر-ترسل-3-ملايين-جرعة-لقاح-إلى-أوغندا-لمجابهة-الحمى-القلاعية.html", "/assets/img/news/vaccines.jpg", "/news/مقتل-سعيد-جليلي-كبير-المفاوضين-النوويين-الإيرانيين-السابق-مع-زوجته.html", "/assets/img/news/tehran.jpg", "/news/انفجار-نار-احتفالية-في-بلدة-مونتاتير-شمال-باريس-عشرات-المصابين-بينهم.html", "/assets/img/news/fireworks.jpg", "/news/السعودية-تدعو-لإنهاء-التصعيد-بين-أمريكا-وإيران-وترمب-تحت-ضغط.html", "/assets/img/news/riyadh.jpg", "/news/السعودية-تعلن-اعتراض-وتدمير-5-صواريخ-بالستية-إيرانية-باتجاه-الخرج.html", "/assets/img/news/riyadh.jpg", "/news/الكويت-الدفاعات-الجوية-تتصدى-لهجمات-صاروخية-معادية-إثر-العدوان.html", "/assets/img/news/kuwait.jpg", "/news/لأول-مرة-أمريكا-تقصف-قاعدة-للحرس-الثوري-بـ-أم-القنابل.html", "/assets/img/news/c130.jpg", "/news/هجمات-على-4-مواقع-للحشد-الشعبي-في-العراق-بينها-مقر-الأركان-في-بغداد.html", "/assets/img/news/baghdad.jpg", "/news/الفيحاء-السعودي-يغري-بن-شرقي-بـ2-8-مليون-دولار-والأهلي-يستعد-للتجديد.html", "/assets/img/news/bencharki.jpg", "/news/الإمارات-الدفاعات-الجوية-رصدت-تهديد-ا-على-الدولة-وطالبت-الجمهور.html", "/assets/img/news/abu-dhabi.jpg", "/news/أكسيوس-إسرائيل-حاولت-اغتيال-المرشد-الإيراني-مجتبى-خامنئي-في-مشهد.html", "/assets/img/news/mashhad.jpg", "/news/ضربات-أمريكية-إسرائيلية-واسعة-على-إيران-وطهران-ترد-بموجات-صاروخية-على.html", "/assets/img/news/f35.jpg", "/news/أبانوب-عادل-من-مطبخ-البيت-إلى-شاشات-التلفزيون-حكاية-أصغر-شيف-في-مصر.html", "/assets/img/news/abanoub-adel.jpg", "/news/انفجار-شاحنة-في-حي-إيست-فيليج-بنيويورك-8-مصابين-والشرطة-ترج-ح-أنه-عرضي.html", "/assets/img/alam.svg"];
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
