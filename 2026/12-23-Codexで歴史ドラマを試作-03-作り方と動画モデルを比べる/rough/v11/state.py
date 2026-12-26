from pathlib import Path
root=Path(__file__).resolve().parent
def ready(i):
 return (root/f'{i}.mp4').is_file() and all((root/f'{i}{side}.mp4').is_file() for side in 'LR')
complete=all(ready(i) for i in range(270,275))
