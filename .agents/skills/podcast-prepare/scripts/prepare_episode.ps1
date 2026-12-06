param(
    [string]$Date = (Get-Date -Format "yyyy-MM-dd")
)

$ErrorActionPreference = "Stop"

$branchName = $Date.Replace("-", "")

Write-Host "[1/3] Updating master branch..."
git checkout master
git pull origin master

Write-Host "[2/3] Switching to episode branch '$branchName'..."
$existing = git branch --list $branchName
if ($existing) {
    git checkout $branchName
} else {
    git checkout -b $branchName
}

$topicYamlPath = "src/topic.yaml"
if (Test-Path $topicYamlPath) {
    Write-Host "[3/3] Setting date to $Date in $topicYamlPath..."
    $content = Get-Content $topicYamlPath -Raw -Encoding UTF8
    $newContent = [regex]::Replace($content, "(?m)^date:\s*.*$", "date: $Date")
    [System.IO.File]::WriteAllText((Resolve-Path $topicYamlPath).Path, $newContent, [System.Text.UTF8Encoding]::new($false))
    Write-Host "Ready! Episode branch '$branchName' created and $topicYamlPath set to $Date."
} else {
    Write-Warning "$topicYamlPath not found."
}
