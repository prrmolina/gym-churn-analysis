# PowerShell script to create a Python 3.12 venv and install requirements
# Usage: Open PowerShell (as normal user) and run: .\setup_env.ps1

function Try-Run {
    param($cmd)
    try {
        & $cmd
        return $true
    } catch {
        return $false
    }
}

Write-Host "== Configurando ambiente virtual para o projeto (Python 3.12) =="

# Try using the Python launcher to create a venv with Python 3.10
$created = $false
Write-Host "Tentando criar venv com 'py -3.12'..."
if (Try-Run { py -3.12 -m venv .venv }) { $created = $true }

if (-not $created) {
    Write-Host "Fallback: tentando 'python -m venv .venv' (certifique-se de que o 'python' é 3.12)..."
        if (Try-Run { python -m venv .venv }) { $created = $true } else { Write-Error "Falha ao criar venv. Instale Python 3.12 e tente novamente."; exit 1 }
}

Write-Host "Ambiente virtual criado em .venv"

# Activate venv in PowerShell
Write-Host "Ativando venv..."
$activate = "./.venv/Scripts/Activate.ps1"
if (Test-Path $activate) {
    Write-Host "Executando: $activate"
    # Bypass execution policy for this session if necessary
    try {
        & $activate
    } catch {
        Write-Warning "Não foi possível executar script de ativação (ExecutionPolicy). Você pode ativar manualmente com: .\\.venv\\Scripts\\Activate.ps1"
    }
} else {
    Write-Error "Arquivo de ativação não encontrado. Verifique se a criação do venv foi bem-sucedida."; exit 1
}

Write-Host "Atualizando pip, setuptools e wheel..."
python -m pip install --upgrade pip setuptools wheel

Write-Host "Instalando dependências do requirements.txt (pode demorar)..."
python -m pip install --upgrade pip
python -m pip install --upgrade -r requirements.txt

Write-Host "== Ambiente pronto. Para ativar manualmente (PowerShell): .\\.venv\\Scripts\\Activate.ps1" 
Write-Host "Para executar o app Streamlit: streamlit run app_streamlit.py"
