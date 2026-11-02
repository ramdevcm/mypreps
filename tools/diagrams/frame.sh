#!/bin/bash
# usage: frame.sh <svg> <seconds> <out.png>
CH="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
H=$(mktemp -t fr).html
{ echo '<html><body style="margin:0">'; cat "$1"; echo "<script>const s=document.querySelector('svg');s.pauseAnimations();s.setCurrentTime($2);</script></body></html>"; } > "$H"
"$CH" --headless=new --disable-gpu --hide-scrollbars --force-device-scale-factor=1 --window-size=${W:-1000},${H:-560} --screenshot="$3" "file://$H" >/dev/null 2>&1
