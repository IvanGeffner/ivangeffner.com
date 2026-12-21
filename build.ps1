# Rebuilds everything generated from cv/own-bib.bib:
#   1. the publication list in index.html (needs Python 3, standard library only)
#   2. the CV, copied to assets/CV.pdf (needs LaTeX with latexmk and biber, e.g. MiKTeX)
# Use -SkipCV on a machine without LaTeX.
param([switch]$SkipCV)
$ErrorActionPreference = "Stop"

python "$PSScriptRoot\build_pubs.py"
if ($LASTEXITCODE -ne 0) { throw "build_pubs.py reported problems (see WARNING lines above)" }

if ($SkipCV) { Write-Host "Skipped CV build"; return }
Push-Location "$PSScriptRoot\cv"
try {
    latexmk -pdf -interaction=nonstopmode -outdir=build cv-llt.tex
    if ($LASTEXITCODE -ne 0) { throw "LaTeX build failed; see cv\build\cv-llt.log" }
    Copy-Item build\cv-llt.pdf ..\assets\CV.pdf -Force
    Write-Host "Updated assets\CV.pdf"
} finally {
    Pop-Location
}
