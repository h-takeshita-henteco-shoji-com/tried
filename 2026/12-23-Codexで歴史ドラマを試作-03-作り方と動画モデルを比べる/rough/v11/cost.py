import os,csv
from pathlib import Path
root=Path(os.environ['F'])
total=0
with open('cost.csv','w',encoding='utf-8-sig') as f:
 w=csv.writer(f);w.writerow(['場面','映像の秒数','口合わせの課金秒数','映像の費用（ドル）','口合わせの費用（ドル）','合計（円換算）'])
 for i,label in [(274,'おきぬのためらい'),(270,'高利と清吉'),(271,'姉妹の会話'),(272,'商人二人'),(273,'値段の相談')]:
  video=float((root/f'{i}.units').read_text());lip=sum(float((root/f'sync11{i}{side}.units').read_text()) for side in "LR" if (root/f"sync11{i}{side}.units").exists())
  cost=video*.05+lip*8;total+=cost
  w.writerow([label,video/2,round(lip*60),round(video*.05,3),round(lip*8,3),round(cost*150)])
print('USD',round(total,3),'JPY',round(total*150))
