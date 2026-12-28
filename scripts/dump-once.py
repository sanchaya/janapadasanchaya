import subprocess, sys
sys.exit(subprocess.call([sys.executable, '-I', 'scripts/import-wikisource.py', 'data-sources/archive-candidates.csv', 'data-sources/songs']))
