# Rebuilds the CV from cv/ and copies it to assets/CV.pdf (the file the website links to).
# Needs a LaTeX distribution with latexmk and biber (e.g. MiKTeX).
$ErrorActionPreference = "Stop"
Push-Location "$PSScriptRoot\cv"
try {
    latexmk -pdf -interaction=nonstopmode -outdir=build cv-llt.tex
    if ($LASTEXITCODE -ne 0) { throw "LaTeX build failed; see cv\build\cv-llt.log" }
    Copy-Item build\cv-llt.pdf ..\assets\CV.pdf -Force
    Write-Host "Updated assets\CV.pdf"
} finally {
    Pop-Location
}
