"""Local-only neural voice sessions. Original role performances from factory preset voices."""
import os
from phrases import *
os.environ['HF_HUB_OFFLINE']='1'
os.environ['HF_HUB_DISABLE_TELEMETRY']='1'
os.environ['TRANSFORMERS_OFFLINE']='1'
os.environ['HF_HOME']=str(WORK/'hf')
import argparse,time,math,sys
import numpy as np,soundfile as sf
import mlx.core as mx
from mlx_audio.tts.utils import load_model
from measure import stats
from opencc import OpenCC
CS=OpenCC('t2s')

PM='用自然的臺灣國語說話。青春可愛的年輕女孩子，音色清亮甜美，聲音位置偏高，帶著微笑，像在和身旁的好朋友聊天。語調活潑俏皮，咬字清楚，說話速度適中。'
DEV='年輕男生，用臺灣國語和身旁的好朋友自然地聊天。聲音中低、清爽、有好奇心，咬字清楚，語速適中。'
NOTES={
 '01':'有點困惑，先看看空位，再回頭問對方，尾音輕輕上揚。',
 '02':'很開心，第一句輕快俏皮地上揚。「你看」語速稍微慢一些，再興奮地分享發現。',
 '03':'笑著提醒朋友，句尾輕輕揚起。',
 '04':'帶點無奈地笑一下，先輕快地回應，再說出令人困擾的結果。',
 '05':'笑著數兩件事，輕輕強調我和你，兩半句相互呼應。',
 '06':'開朗、流暢地補充說明，節奏稍微快一點。',
 '07':'很自然地追問，疑惑中帶著好奇。',
 '08':'回想過去，後半帶點淘氣地反問，句尾輕揚。',
 '09':'說得輕巧流暢，強調有人在排隊和有人在等的對比。',
 '10':'開心地分享靈機一動的妙點子，結尾輕快有彈性。',
 '11':'帶點興奮地介紹新做法，強調兩種、兩路。',
 '12':'不確定，試探地詢問，重音放在全都。',
 '13':'輕柔地拜託一件事，強調哪一項。',
 '14':'輕鬆地笑著解釋，尾音自然收住。',
 '15':'有點調皮地試探，最後三個字是模仿別人詢問的語氣。',
 '16':'耐心解釋，語速稍慢，讓對方有時間理解。重音放在每問一次。',
 '17':'帶著笑意，輕快俏皮地鼓勵對方，拉長尾音。',
 '18':'親切地鼓勵，像朋友之間貼心的叮嚀。',
 '19':'開心地分享成果，後面一句提起音調，俏皮地提醒。',
 '20':'有點捨不得，開頭停頓一下，最後像在開玩笑。',
 '21':'小小的歡呼，開心地笑著回應，句尾帶著俏皮的笑意。'}
def session(model,row,label,take,voice,style,seed,temp,replace=False):
    key=row['id']
    base=WORK/'readings'/label
    base.mkdir(exist_ok=True,parents=True)
    path=base/f'{key}.wav'
    if path.exists() and not replace:return
    text=row['text'].replace('「','').replace('」','')
    prompt=PM if row['role']=='PM' else DEV
    if style in (0,2,3):prompt+=NOTES[key]
    if style==1:
        if row['role']=='PM':prompt='用台灣腔，青春可愛的甜美女聲，音調偏高，笑著跟朋友說話，節奏自然又俏皮。'
        else: prompt='使用台灣口音，年輕男性略低的嗓音，很自然地跟身邊的人聊天。'
    if style==2:text=CS.convert(text)
    if style==3:
        text=CS.convert(text)
        prompt='明亮甜美的少女，用轻柔活泼的台湾腔，带着微笑说话。'+CS.convert(NOTES[key]) if row['role']=='PM' else CS.convert(prompt)
    instr=CS.convert(prompt)
    if style==4:instr=prompt
    if style==5:
        text=CS.convert(text)
        instr='自然甜美活潑的台灣女聲，像動畫女主角。笑著輕聲說，語速適中。' if row['role']=='PM' else '清晰自然的男聲，平靜地說話，語調略帶好奇。'
    if style==6:
        text=CS.convert(text)
        instr=None
    if style==7:
        text=CS.convert(text)
        instr='说标准的台湾普通话。清澈甜美的年轻女声，像在跟朋友聊天，笑着轻声说。请放慢一些，咬字清楚。' if row['role']=='PM' else '自然的年轻男性，声音温柔，低沉清脆，像在和朋友聊天，咬字清楚，语速适中。'
    if style in (5,6,7):
        text=text.replace('实机还没测喔！','实机，还没测喔！').replace('交卷啦！','交卷啦，').replace('模型都可能得再读一遍前面的对话。','模型都可能，得再读一遍前面的对话。')
    if style in (8,9,10):
        text=CS.convert(text)
        if row['role']=='PM':
            instr='甜美清脆的年轻女孩声，用轻柔自然的台湾腔，带着一点笑意，轻快俏皮，亲切自然地和朋友聊天。发音清晰，语速稍慢。'
            if style==9:instr='用可爱的台湾女生声音，活泼清甜的口吻和朋友对话，笑着说，咬字清楚。'
            if style==10:instr='活泼可爱的女生，带着微笑，用温柔清亮的台湾腔自然地说话，慢一点。'
            if key=='17':instr='带着轻轻的笑意，轻松地慢慢说一句。'
            if key=='21':instr='台湾女生，温柔甜美地笑着回答，开心，略带俏皮，声音柔和，字句清楚。'
        else:
            instr='用青年男生的声音，语气轻松自然，略带好奇的语气，像朋友在聊天。'
            if style==9:instr='年轻男声，温暖清朗，声音中低，轻松自然地询问。'
            if style==10:instr='用轻松自然的台湾国语，年轻男声，轻声说话，咬字清晰。'
        if style in (8,10):
            text=text.replace('实机还没测喔！','实机，还没测喔。').replace('明天……','明天，')
            text=text.replace('试过啦。','试过啦，').replace('只问一句好了吗？','只问一句，好了吗？')
        if key=='02' and style==9: text=text.replace('交卷啦！','交卷啦～')
        if key=='19' and style==9: text=text.replace('实机还没测喔！','实机还没测喔。')
    if style in (11,12,13):
        text=CS.convert(text)
        if row['role']=='PM':
            instr='甜美清新的年轻女性，台湾口音，温柔愉快地和好朋友聊天，自然清晰，语速偏慢。'
            if key=='02':instr+='轻轻拉长“啦”的音，笑着说“你看”。'
            if key=='14':instr+='说话慢一些，重音放在“细节”、“需要”。'
            if key=='21':instr+='先用小小的回应声，再笑着把话轻轻说完。'
        else:
            instr='说普通话，年轻男生，中低音，轻松自然地讲话，温和中带一点好奇，语速适中。'
        if style==12:
            text=text.replace('交卷啦！','交卷啦。').replace('试过啦。','试过啦！').replace('只问一句好了吗？','只问一句，好了吗？').replace('明天……','明天，')
            instr='年轻女声，笑意甜甜的台湾口音，轻柔清澈娓娓道来，发音清晰。' if row['role']=='PM' else '青年男声，声音清晰，略带轻松笑意，自然的聊天语气。'
        if style==13:
            instr='温柔地放慢语速，用台湾女生的活泼语调说话，清亮甜美，吐字清楚。' if row['role']=='PM' else '语气平静、温暖清晰的男声和朋友聊天，发音清楚。'
            text=text.replace('只问一句好了吗？','只问一句，好了吗？')
    mx.random.seed(seed)
    start=time.time()
    pieces=list(model.generate(text=text,voice=voice,instruct=instr,temperature=temp,lang_code='chinese',max_tokens=math.ceil(12.5*(row['end']-row['start']+2.0)),top_p=.96,top_k=42,repetition_penalty=1.05))
    y=np.concatenate([np.asarray(z.audio,dtype='float32').ravel() for z in pieces])
    sr=pieces[0].sample_rate
    if not np.isfinite(y).all() or np.max(abs(y))<1.e-4: raise ValueError(key)
    sf.write(path,y,sr,subtype='FLOAT')
    perf=dict(id=key,role=row['role'],reading=label,take=take,preset=voice,text=text,instruct=instr,
              seed=seed,temperature=temp,sample_rate=sr,duration=round(len(y)/sr,3),f0=stats(y,sr),
              elapsed=round(time.time()-start,2))
    path.with_suffix('.json').write_text(json.dumps(perf,ensure_ascii=False,indent=2)+'\n')
    print(label, key, voice,perf['duration'],perf['f0'],perf['elapsed'],flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--only',nargs='+')
    p.add_argument('--label',default='A')
    p.add_argument('--pm',default='vivian')
    p.add_argument('--dev',default='ryan')
    p.add_argument('--style',type=int,default=0)
    p.add_argument('--seed',type=int,default=1453)
    p.add_argument('--temp',type=float,default=.71)
    p.add_argument('--replace',action='store_true')
    p.add_argument('--compare',action='store_true')
    p.add_argument('--round3',action='store_true')
    p.add_argument('--round4',action='store_true')
    p.add_argument('--round5',action='store_true')
    args=p.parse_args()
    model=load_model(WORK/'model')
    print('Speakers',model.get_supported_speakers(),flush=True)
    for row in ROWS:
        key=row['id']
        if args.only and key not in args.only: continue
        if args.compare:
            if key not in ['01','02','03','09','10','12','17','19','20','21']: continue
            options=[('A','vivian','ryan',0,1453,.71),('B','serena','aiden',0,1453,.71)]
        elif args.round3:
            options=[('F','serena','ryan',5,9127,.64),('G','serena','aiden',6,3251,.65),('H','serena','uncle_fu',7,8345,.65)]
        elif args.round4:
            options=[('J','serena','ryan',8,5791,.635),('K','serena','ryan',9,12394,.695),('L','serena','ryan',10,4792,.69)]
        elif args.round5:
            options=[('M','serena','ryan',11,15498,.70),('N','serena','ryan',12,7517,.61),('P','serena','ryan',13,2543,.67)]
        else:options=[(args.label,args.pm,args.dev,args.style,args.seed,args.temp)]
        for label,female,male,style,seed,temp in options:
            session(model,row,label,style,female if row['role']=='PM' else male,style,seed+int(key),temp,args.replace)
