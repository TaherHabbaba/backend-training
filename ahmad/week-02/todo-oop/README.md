# Todo CLI

## Requirements
- Git
- Python 3.9 or newer
- Windows PowerShell

## Setup from scratch
```powershell
git clone https://github.com/TaherHabbaba/backend-training.git
cd backend-training
git switch ahmad/week-02-packaging
cd ahmad/week-02/todo-oop
py -m venv .venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
pip install -e .
```

## Usage
```powershell
todo add "Buy milk" --priority high --due 2027-01-15
todo list
todo done 1
todo edit 1 --title "Buy bread"
todo delete 1
```
`python -m todo list` works too.

Tasks are saved in `.todo_tasks.json` in your home folder.

## Development tools
```powershell
pip install -r requirements-dev.txt
```
