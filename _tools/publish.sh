#!/bin/bash
# نشر موقع «كشك الحدث»: يسحب الأخبار من شيت جوجل، يبني الموقع الثابت، ويرفعه على GitHub Pages
# الاستخدام:  bash _tools/publish.sh
# (يعمل من أي مكان: بيعمل نسخة جديدة من الريبو في /tmp وينشر منها)
set -e
REMOTE="git@github.com:kashk-elhadath/kashk-elhadath.github.io.git"
WORK=/tmp/kashk-work
KEY="${KASHK_SSH_KEY:-/workspace/.ssh/kashk_github}"

mkdir -p /tmp/k
if [ ! -f /tmp/k/id ]; then
  cp "$KEY" /tmp/k/id
  chmod 600 /tmp/k/id
fi
export GIT_SSH_COMMAND="ssh -i /tmp/k/id -o StrictHostKeyChecking=accept-new -o UserKnownHostsFile=/workspace/.ssh/known_hosts"

export GSV="${GSV:-o4z6mdKVFtik9aaEzefBR7FK3e2GTYaMiPG3ChszbJg}"

rm -rf "$WORK"
git clone -q "$REMOTE" "$WORK"

python3 "$WORK/_tools/gen.py" "$@"
printf 'google-site-verification: googlec40a36c45e28915d.html' > "$WORK/googlec40a36c45e28915d.html"

cd "$WORK"
git config user.email "jjjlllhcklhfblk@gmail.com"
git config user.name "kashk-elhadath"
git add -A
if git diff --cached --quiet; then
  echo "لا يوجد تغيير — الموقع محدّث بالفعل"
else
  git commit -q -m "نشر تحديث: $(date '+%Y-%m-%d %H:%M')"
  git push origin main 2>&1 | tail -2
fi
echo "تم. الموقع: https://kashk-elhadath.github.io/ (GitHub Pages بيحدّث في ~1 دقيقة)"
