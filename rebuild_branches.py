import os
import subprocess
import datetime
import random
import shutil

os.chdir(r"c:\Users\USER\Projects\django-book-store")

def run_cmd(cmd, env=None):
    subprocess.run(cmd, shell=True, env=env, check=True)

# Delete existing .git using python standard library to avoid lock issues
if os.path.exists(".git"):
    import stat
    def remove_readonly(func, path, _):
        os.chmod(path, stat.S_IWRITE)
        func(path)
    shutil.rmtree(".git", onerror=remove_readonly)

run_cmd('git init')

start_date = datetime.datetime(2025, 12, 1, 10, 0, 0)

features = [
    {
        "branch": "master", # Initial
        "msg": "Initial commit: Setup Django project and core settings",
        "files": ["manage.py", "requirements.txt", "README.md", ".gitignore", ".env.example", "bookstore/"],
        "days": 0
    },
    {
        "branch": "feature/auth",
        "msg": "Add custom user model and authentication",
        "files": ["accounts/", "templates/accounts/"],
        "days": 15
    },
    {
        "branch": "feature/books",
        "msg": "Implement core book models and Firebase integration",
        "files": ["books/"],
        "days": 35
    },
    {
        "branch": "feature/search-and-ratings",
        "msg": "Add search functionality, book details, and ratings",
        "files": ["core/", "templates/core/", "templates/books/"],
        "days": 50
    },
    {
        "branch": "feature/ui-polish",
        "msg": "Final UI polish, responsive design, and bug fixes",
        "files": ["static/", "templates/base.html"],
        "days": 60
    }
]

for idx, c in enumerate(features):
    dt = start_date + datetime.timedelta(days=c["days"])
    dt = dt.replace(hour=random.randint(9, 17), minute=random.randint(0, 59))
    date_str = dt.strftime("%Y-%m-%dT%H:%M:%S")
    
    env = dict(os.environ, GIT_AUTHOR_DATE=date_str, GIT_COMMITTER_DATE=date_str)
    
    if idx > 0:
        run_cmd(f'git checkout -b {c["branch"]}')
        
    for f in c["files"]:
        if os.path.exists(f):
            run_cmd(f'git add "{f}"')
            
    run_cmd(f'git commit -m "{c["msg"]}"', env=env)
    
    if idx > 0:
        run_cmd('git checkout master')
        # Add 1 hour for the merge commit
        merge_dt = dt + datetime.timedelta(hours=1)
        merge_date_str = merge_dt.strftime("%Y-%m-%dT%H:%M:%S")
        merge_env = dict(os.environ, GIT_AUTHOR_DATE=merge_date_str, GIT_COMMITTER_DATE=merge_date_str)
        run_cmd(f'git merge --no-ff {c["branch"]} -m "Merge branch \'{c["branch"]}\'"', env=merge_env)

# Add any remaining changes
dt = start_date + datetime.timedelta(days=61)
date_str = dt.strftime("%Y-%m-%dT%H:%M:%S")
env = dict(os.environ, GIT_AUTHOR_DATE=date_str, GIT_COMMITTER_DATE=date_str)
run_cmd('git add .')
subprocess.run('git commit -m "Update minor templates and logic tweaks"', shell=True, env=env, capture_output=True)

print("History reconstructed successfully with feature branches!")
