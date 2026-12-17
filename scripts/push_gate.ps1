# PUSH GATE - o UNICO caminho de push (o dono roda, depois do RESULTADO do roteiro de UI).
# Ordem: arvore sem mudancas rastreadas -> varredura -> acervo -> catraca -> suite COMPLETA pelo vigia -> push.
# Qualquer passo vermelho RECUSA o push. Ensaio sem pushar: $env:PUSH_GATE_DRY = "1"
# Uso (PowerShell, na raiz do repositorio):  & .\scripts\push_gate.ps1      ou      & .\scripts\push_gate.ps1 -Serial
# (arquivo so com ASCII de proposito: o Windows PowerShell 5.1 le .ps1 sem BOM como ANSI)
param([switch]$Serial)
$ErrorActionPreference = 'Stop'
Set-Location (Split-Path -Parent $PSScriptRoot)
# o python do venv: .venv\Scripts\python.exe no Windows, .venv/bin/python nos outros sistemas (pwsh)
$candidatos = @((Join-Path (Get-Location) '.venv\Scripts\python.exe'), (Join-Path (Get-Location) '.venv/bin/python'))
$py = $candidatos | Where-Object { Test-Path -LiteralPath $_ -PathType Leaf } | Select-Object -First 1
if (-not $py) { Write-Host "PUSH_GATE: RECUSADO - venv nao encontrado (procurei $($candidatos -join ' e '))"; exit 1 }

$sujos = git --no-pager status --porcelain --untracked-files=no
if ($sujos) {
    Write-Host 'PUSH_GATE: RECUSADO - ha mudancas rastreadas sem commit:'
    $sujos | ForEach-Object { Write-Host "  $_" }
    exit 1
}
$soltos = git --no-pager status --porcelain --untracked-files=normal | Where-Object { $_ -like '??*' }
if ($soltos) { Write-Host 'PUSH_GATE: aviso - arquivos nao rastreados (nao entram no push):'; $soltos | ForEach-Object { Write-Host "  $_" } }

& $py scripts/varredura.py --repositorio
if ($LASTEXITCODE -ne 0) { Write-Host 'PUSH_GATE: RECUSADO - a varredura de integridade achou defeito (acima)'; exit 1 }

& $py scripts/check_fixture_archive.py
if ($LASTEXITCODE -ne 0) { Write-Host 'PUSH_GATE: RECUSADO - acervo divergente'; exit 1 }

& $py scripts/catraca.py verificar
if ($LASTEXITCODE -ne 0) { Write-Host 'PUSH_GATE: RECUSADO - catraca incoerente'; exit 1 }

$saida = 'arquivos/vigia/push_' + (Get-Date -Format 'yyyyMMdd_HHmmss')
$argumentos = @('scripts/roda_suite.py', 'completo', '--saida', $saida)
if ($Serial) { $argumentos += '--serial' }
& $py @argumentos
if ($LASTEXITCODE -ne 0) { Write-Host 'PUSH_GATE: RECUSADO - a suite nao passou (a linha SUITE acima)'; exit 1 }

if ($env:PUSH_GATE_DRY -eq '1') { Write-Host 'PUSH_GATE: ENSAIO - tudo verde, push NAO executado'; exit 0 }
git --no-pager push -u origin HEAD
if ($LASTEXITCODE -ne 0) { Write-Host 'PUSH_GATE: o git push falhou'; exit 1 }
Write-Host 'PUSH_GATE: PUSH FEITO'
exit 0
