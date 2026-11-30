#!/bin/sh
# Add the Beopjeonghak editorial brief to the two existing private reports.
set -eu
office_dir="$HOME/.agents"
site_dir="$HOME/Desktop/Project Beopjeong/Beopjeonghak-Books"
if [ ! -r "$site_dir/tools/archive-review.md" ]; then
    echo "The archive review brief could not be found in Project Beopjeong on your Desktop."
    exit 1
fi
if [ "$(grep -c '^        beopjeonghak_brief(),$' "$office_dir/office.py" || true)" = 2 ]; then
    echo "JUJI and BANGJANG already receive the archive brief."
    exit 0
fi
cd "$office_dir"
patch_file="$(mktemp -t bjh-office)"
trap 'rm -f "$patch_file"' EXIT
cat > "$patch_file" <<'BJH_PATCH'
--- a/office.py
+++ b/office.py
@@ -145,9 +145,23 @@
         return ""


+def beopjeonghak_brief():
+    site = HOME / "Desktop" / "Project Beopjeong" / "Beopjeonghak-Books"
+    brief = read(site / "tools" / "archive-review.md", 4000)
+    if not brief:
+        return ""
+    recent = sh(["git", "log", "-3", "--format=%ad %s", "--date=short"], cwd=site)
+    trials = read(site.parent / "Beopjeonghak-model-trials.md", 1800)
+    parts = [brief, "Recent local archive commits:\n" + recent]
+    if trials:
+        parts.append("Latest model trial:\n" + trials)
+    return "# Beopjeonghak archive review\n" + "\n\n".join(parts)
+
+
 def bundle_juji(chk):
     return "\n\n".join([
         f"# Today: {TODAY:%A, %B %-d, %Y}",
+        beopjeonghak_brief(),
         "# JUJI's checks (run by code just now)\n" + json.dumps(chk, indent=1, ensure_ascii=False),
         "# Commits in the last 26 hours, every repo\n" + commits_since(26),
         "# Open threads (memory)\n" + read(MEM / "open-threads.md", 8000),
@@ -161,6 +175,7 @@
 def bundle_bangjang():
     return "\n\n".join([
         f"# Week ending {TODAY:%A, %B %-d, %Y}",
+        beopjeonghak_brief(),
         "# 청규 (~/AGENTS.md), full\n" + read(HOME / "AGENTS.md"),
         "# RULES.md (each rule and its check)\n" + read(HOME / ".claude/hooks/RULES.md", 15000),
         "# Memory files changed this week (corrections and project notes)\n" + recent_files(MEM, 7, limit=2500),
BJH_PATCH
git apply --check "$patch_file"
git apply "$patch_file"
echo "Connected. The next JUJI and BANGJANG reports will receive the archive brief."
