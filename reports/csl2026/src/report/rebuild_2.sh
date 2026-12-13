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
EOF
echo ALLDONE
