# كشك الحدث — Kashk El Hadath

موقع أخبار عربي (RTL، موبايل أولاً) على GitHub Pages: **https://kashk-elhadath.github.io/**

كل الصفحات HTML ثابتة (المحتوى موجود في الصفحة نفسها، مش بيتحمّل بجافاسكريبت)، عشان محركات البحث تقراه.

## إزاي بيشتغل

```
شيت جوجل (لوحة النشر)
      │  Apps Script web app بيرجّع JSON
      ▼
_tools/gen.py  ──►  صفحات HTML + sitemap.xml + robots.txt
      │  git commit + push
      ▼
GitHub Pages  ──►  https://kashk-elhadath.github.io/
```

## النشر (أمر واحد)

```bash
git clone git@github.com:kashk-elhadath/kashk-elhadath.github.io.git /tmp/kh
bash /tmp/kh/_tools/publish.sh
```

السكريبت بيعمل نسخة جديدة من الريبو في `/tmp/kashk-work`، يسحب الأخبار من الشيت، يبني الموقع، ويعمل commit وpush. بياخد حوالي دقيقة، وGitHub Pages بيحدّث نفسه في دقيقة كمان.

اختياري: `bash _tools/publish.sh --local` بيبني من `_tools/posts.sample.json` بدل الشيت (للتجربة بدون نت أو بدون صلاحية على الشيت).

## المصادر اللي محتاجها أي وكيل جديد

| الحاجة | القيمة |
|---|---|
| الريبو | `git@github.com:kashk-elhadath/kashk-elhadath.github.io.git` (عام: https://github.com/kashk-elhadath/kashk-elhadath.github.io) |
| حساب GitHub | `kashk-elhadath` — متعمل بحساب جوجل بتاع سعد (الدخول بـ Continue with Google، مفيش باسورد) |
| مفتاح النشر (SSH) | `/workspace/.ssh/kashk_github` (المفتاح العام مضاف على حساب GitHub). لو الملف مش موجود، لازم مفتاح جديد يضاف من إعدادات GitHub |
| شيت المحتوى | `1-xvMq_SbgssUKf5wfQK3xQGKuxkv0HxRoLkWTkc9KzE` — https://docs.google.com/spreadsheets/d/1-xvMq_SbgssUKf5wfQK3xQGKuxkv0HxRoLkWTkc9KzE/edit |
| التاب | `الأخبار` (ولو مش موجود، السكريبت بياخد أول تاب) |
| واجهة JSON | https://script.google.com/macros/s/AKfycbzDrf9wMDYPW11ugeCJ3FyQJrMbx150ICl6wmBQWT-FI9SjbMu7Ehw2wdVDGmteGDo/exec?page=json |
| مشروع Apps Script | https://script.google.com/home/projects/1fvdcBoVvA1vHfP7IoS_CyhEEL3JepSb3FQ-DQ3F66knZSmxhdN2idPRS/edit |
| Search Console | خاصية URL prefix على `https://kashk-elhadath.github.io/` — متحققة على حساب سعد، والـ sitemap مرفوع |

## أعمدة الشيت (بالترتيب)

| # | العمود | ملاحظات |
|---|---|---|
| 1 | العنوان | نص عادي، هو اللي بيتحول للينك |
| 2 | القسم | مصر / العالم / رياضة / فن / اقتصاد / منوعات (أي قسم جديد بيظهر لوحده) |
| 3 | الصورة | لينك صورة كامل (https). سيبها فاضية لو مش متاحة |
| 4 | النص | فقرات مفصولة بسطر جديد |
| 5 | المصدر | اسم المصدر أو لينكه. لو فيه كلمة «تجريبي» الخبر بياخد noindex ومش بيدخل الـ sitemap |
| 6 | التاريخ | تاريخ (أو سيبها فاضية) |
| 7 | حالة | `منشور` ينشر، `مسودة` يخفي، فاضي = منشور |

## قواعد المحتوى

- الأخبار الحقيقية بس: مصادر حقيقية، مكتوبة بكلامنا، مفيش تأليف ومفيش نقل حرفي. المصدر مذكور دايمًا.
- الصور: حرة الاستخدام (Wikimedia/Unsplash/Pexels) أو صورة من تصميمنا في `_tools/img/`. ممنوع نسخ صور من مواقع الأخبار.
- كل صفحة فيها: title + description + canonical + Open Graph + JSON-LD (NewsArticle بـ author/publisher «المدون سعد اسامه»).

## الملفات

- `_tools/gen.py` — المولّد (بيقرأ JSON من Apps Script ويكتب الموقع)
- `_tools/publish.sh` — النشر (clone → build → push)
- `_tools/style.css` — ستايل الموقع
- `_tools/img/*.svg` — صور الأقسام
- `_tools/posts.sample.json` — عينة بيانات للبناء المحلي

## الاسم

اسم الموقع في `_tools/gen.py` جاي من واجهة JSON (`site` و`siteEn`) اللي مصدرها `CONFIG` في Apps Script — يعني تغيير الاسم من مكان واحد: `CONFIG.SITE_NAME` و`CONFIG.SITE_NAME_EN`.
