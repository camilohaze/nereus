import os, re, pathlib

ROOT = pathlib.Path(__file__).resolve().parents[2]
readme = ROOT / "README.md"
txt = readme.read_text(encoding="utf-8") if readme.exists() else "# Nereus\n\n"

repo = os.environ.get("GITHUB_REPOSITORY", "OWNER/REPO")
codecov_active = os.environ.get("CODECOV_ACTIVE", "").lower() in ("1","true","yes")
sonar_active   = os.environ.get("SONAR_ACTIVE", "").lower() in ("1","true","yes")
sonar_proj = os.environ.get("SONAR_PROJECT_KEY", "")
sonar_org  = os.environ.get("SONAR_ORG", "")

ci_badge = f'<a href="https://github.com/{repo}/actions/workflows/ci.yml"><img alt="CI" src="https://github.com/{repo}/actions/workflows/ci.yml/badge.svg" /></a>'
badges = [ci_badge]

if codecov_active:
    badges.append(f'<a href="https://codecov.io/gh/{repo}"><img alt="Codecov" src="https://codecov.io/gh/{repo}/graph/badge.svg" /></a>')
if sonar_active and sonar_proj:
    badges.append(f'<a href="https://sonarcloud.io/summary/new_code?id={sonar_proj}"><img alt="Sonar Quality Gate" src="https://sonarcloud.io/api/project_badges/measure?project={sonar_proj}&metric=alert_status" /></a>')
    badges.append(f'<a href="https://sonarcloud.io/summary/new_code?id={sonar_proj}"><img alt="Sonar Coverage" src="https://sonarcloud.io/api/project_badges/measure?project={sonar_proj}&metric=coverage" /></a>')

block = '<p align="left">' + "\\n  " + "\\n  ".join(badges) + "\\n</p>\\n"
txt = txt.replace("OWNER/REPO", repo)

start = "<!-- BADGES_BEGIN -->"
end   = "<!-- BADGES_END -->"
if start in txt and end in txt:
    txt = re.sub(r"<!-- BADGES_BEGIN -->.*?<!-- BADGES_END -->", start + "\\n" + block + end, txt, flags=re.S)
else:
    txt = start + "\\n" + block + end + "\\n\\n" + txt

readme.write_text(txt, encoding="utf-8")
print("Badges updated for", repo, "| Codecov:", codecov_active, "| Sonar:", sonar_active)
