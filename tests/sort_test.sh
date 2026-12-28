#!/bin/bash
# sort_test.sh ORIGINAL: the installer and the menu's own code must sort every zip in ORIGINAL/roms the same way. Only reads ORIGINAL.
set -e; H=$(cd "$(dirname "$0")/.." && pwd); S=/opt/pandorydx/ports/es/build/es-tate/es-app/src/FileData.cpp; T=$(mktemp -d /opt/pandorydx/ports/cfw/build/sort.XXXX); trap 'rm -rf $T' EXIT
{ cat <<'C'
#include <cstdio>
#include <cstring>
#include <string>
#include <vector>
#include <iostream>
#include <algorithm>
namespace Utils { namespace String { static std::string toLower(std::string s) { for(char& c : s) if(c >= 'A' && c <= 'Z') c += 32; return s; } }
namespace FileSystem { static std::string getStem(const std::string& p) { std::string n = p.substr(p.find_last_of('/') + 1); size_t d = n.find_last_of('.'); return d == std::string::npos ? n : n.substr(0, d); } } }
static std::string zipGameEntry(const std::string& path);
C
sed -n '/^static std::string classifyZip/,/^}/p; /^static std::string zipGameEntry(const std::string& path)$/,/^}/p' $S
echo 'int main() { std::string l; while(std::getline(std::cin, l)) printf("%s\t%s\n", l.substr(l.find_last_of(47) + 1).c_str(), classifyZip(l).c_str()); }'; } > $T/m.cpp
g++ -O1 -o $T/m $T/m.cpp; find "$1/roms" -maxdepth 1 -iname '*.zip' -printf '%i %p\n' | sort -n | cut -d' ' -f2- > $T/l
$T/m < $T/l > $T/menu; python3 -B - "$H" $T/l > $T/mine <<'P'
import sys, concurrent.futures as c; sys.path.insert(0, sys.argv[1]); import games
n = {'snes': 'sfc', 'megadrive': 'md', 'consoles': 'console'}; l = open(sys.argv[2]).read().splitlines()
with c.ThreadPoolExecutor(4) as t:
    for p, k in zip(l, t.map(games.kind, l)): print(p.rsplit('/', 1)[1] + '\t' + n.get(k, k))
P
wc -l < $T/menu; cut -f2 $T/menu | sort | uniq -c; [ -s $T/menu ] && diff $T/menu $T/mine && echo "SAME: ALL OK"
