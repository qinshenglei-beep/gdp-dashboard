#!/bin/bash
# Re-render PDF + editable PPTX for all 16 team reports (+ Liaoning Korean), validate, report page counts.
cd "$(dirname "$0")"
V=/root/.claude/skills/synced/85171d9c-ac1e-48f9-a726-20bdf1f007cb_40fe2086-2656-4ab4-916b-00b789a71140/pptx/scripts/office/validate.py
mkdir -p ../allshots
one() { # dir html pdf pptx title font
  HTML=$1/$2 timeout 280 node render_kw.js "$PWD/$1/$3" "Most-used XI|最常用首发|Game state and|比分状态与" "../allshots/$1_${2%%.html}_" 2>&1 | tail -1
  node make_pptx_edit.js $1/$2 "$1/$4" "$5" "$6" > /dev/null 2>&1
  zip -dq "$1/$4" '*/' 2>/dev/null
  echo "$1/$4: $(python3 $V "$1/$4" 2>&1 | tail -1) | pdf pages $(pdfinfo "$1/$3" | grep Pages | awk '{print $2}')"
}
while IFS='|' read t en enname zhname; do
  zpdf=$(cd $t && ls *_中文版.pdf); zppt=$(cd $t && ls *_中文版.pptx)
  zt=$(unzip -p "$t/$zppt" docProps/core.xml | grep -o '<dc:title>[^<]*' | cut -c11-)
  et=$(unzip -p "$t/${en}_Season_Report_2026.pptx" docProps/core.xml | grep -o '<dc:title>[^<]*' | cut -c11-)
  one $t report_en.html "${en}_Season_Report_2026.pdf" "${en}_Season_Report_2026.pptx" "$et" "Arial"
  one $t report_zh.html "$zpdf" "$zppt" "$zt" "Microsoft YaHei"
done <<'EOF'
cq|Chongqing_Tongliang_Long
sdt|Shandong_Taishan
zhe|Zhejiang
tjt|Tianjin_Jinmen_Tiger
yun|Yunnan_Yukun
por|Shanghai_Port
she|Shanghai_Shenhua
gua|Beijing_Guoan
cdr|Chengdu_Rongcheng
dal|Dalian_Yingbo
hen|Henan
qwc|Qingdao_West_Coast
qdh|Qingdao_Hainiu
wh|Wuhan_Three_Towns
lia|Liaoning_Tieren
sz|Shenzhen_Peng_City
EOF
one lia report_ko.html "랴오닝_톄런_2026_시즌_리포트_한국어.pdf" "랴오닝_톄런_2026_시즌_리포트_한국어.pptx" "랴오닝 톄런 2026 시즌 리포트" "Malgun Gothic"
echo ALLDONE
