Objetivo
======
Este README explica como alterar a versão do Python do projeto para Python 3.12 no Windows e configurar um ambiente virtual com todas as dependências.

Motivação
------
Seu ambiente atual parece usar Python 3.14 (erro de pyarrow indicou cpython-314) — muitos pacotes nativos (como pyarrow) fornecem wheels para versões estáveis como 3.8/3.9/3.10/3.11/3.12. Recomendo usar Python 3.12 para compatibilidade e evitar compilação local.

Passos recomendados (rápido)
------
1. Instale Python 3.12 (veja opções abaixo).
2. Abra PowerShell no diretório do projeto.
3. Execute o script de setup: .\setup_env.ps1
4. Ative o ambiente (se necessário): .\.venv\Scripts\Activate.ps1
5. Rode o app: streamlit run app_streamlit.py

Instalar Python 3.12 no Windows
------
Opção A (GUI):
- Baixe o instalador em: https://www.python.org/downloads/release/python-3120/
- Execute o instalador e marque "Add Python 3.12 to PATH" antes de prosseguir.

Opção B (winget, se disponível):
Abra PowerShell (Admin recomendado) e rode:

```powershell
winget install --id Python.Python.3.12 -e --source winget
```

Verificar a instalação
------
No novo PowerShell, execute:

```powershell
py -3.12 --version
# ou
python --version
```

Criar ambiente e instalar dependências (automático)
------
Após instalar Python 3.12, no diretório do projeto execute:

```powershell
# cria venv com Python 3.12
py -3.12 -m venv .venv
# ativa (PowerShell)
.\.venv\Scripts\Activate.ps1
# instala dependências
python -m pip install --upgrade pip setuptools wheel
python -m pip install -r requirements.txt
```

Script automático
------
Há um script `setup_env.ps1` incluído no projeto que tenta automatizar os passos acima. Use-o assim:

```powershell
# Abra PowerShell no diretório do projeto
./setup_env.ps1
```

Se houver bloqueio de execução de scripts, rode como administrador:

```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

Fallback: usar conda
------
Se preferir evitar instalação de ferramentas, instale Miniconda e crie um ambiente com conda-forge:

```powershell
conda create -n churn_app python=3.12 -y
conda activate churn_app
conda install -c conda-forge pyarrow streamlit duckdb pandas scikit-learn seaborn matplotlib -y
```

Ajuda
------
Se quiser, eu posso: 
- Gerar um script PowerShell mais interativo que detecta versões e orienta a instalação do Python.
- Ajudar a interpretar erros caso algum comando falhe — cole a saída do terminal e eu analiso.

Escolha: quer que eu gere um script interativo para instalar Python 3.10 automaticamente (usa winget) ou prefere seguir os passos manuais? 
