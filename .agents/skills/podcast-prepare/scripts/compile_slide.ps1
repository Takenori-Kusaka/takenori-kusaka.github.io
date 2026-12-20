param(
    [string]$Date = (Get-Date -Format "yyyy-MM-dd")
)

$ErrorActionPreference = "Stop"

$slideMd = "doc/${Date}-topic.md"
$themeCss = "thema/myformat.css"

if (-not (Test-Path $slideMd)) {
    Write-Error "Slide file not found: $slideMd. Please run 'python src/run.py' first."
    exit 1
}

Write-Host "Compiling Marp slide to PDF: $slideMd using $themeCss..."
npx --yes @marp-team/marp-cli --theme-set $themeCss --pdf $slideMd --allow-local-files

if ($LASTEXITCODE -eq 0) {
    Write-Host "Successfully generated ${slideMd -replace '\.md$', '.pdf'}"
}
