import asyncio, edge_tts, json, subprocess, sys
V="ar-SA-HamedNeural"
S=[
"الأمطارُ تتزامنُ مع بدايةِ الاختباراتِ النهائية، يومَ الأحد.",
"المركزُ الوطنيُّ للأرصاد يتوقّعُ أمطارًا رعدية، من متوسطةٍ إلى غزيرة، من السبتِ إلى الاثنين.",
"على أجزاءٍ من مكةَ المكرمة والمدينةِ المنورة، والقصيمِ وحائل، والرياضِ والشرقية.",
"ويوافقُ ذلك أولَ أيامِ الاختبارات، في مكةَ والمدينة وجدةَ والطائف.",
"فهل يتمُّ تعليقُ الدراسة؟ حتى الآن، لم يُعلَنْ قرارٌ في هذه المدن.",
"والمتوقَّعُ أحدُ أمرين: الأول، أن تستمرَّ الاختباراتُ حضوريًّا في موعدها. والثاني، أن يصدرَ قرارٌ بالتعليق.",
"وهنا يُتيحُ دليلُ الاختبارات لمديرِ التعليم، تحديدَ وقتٍ مناسبٍ لها، أو تأجيلَها إلى موعدِ الاختبارِ البديل.",
"فلا تعتمدْ على الرسائلِ المتداولة، وانتظرْ إعلانَ إدارةِ التعليم.",
"فماذا تتوقّعُ في مدينتك؟ تعليقٌ أم حضور؟ اكتبْ لنا رأيَك في التعليقات.",
]
async def one(i,t):
    c=edge_tts.Communicate(t,V,rate="+6%",boundary="WordBoundary",proxy=__import__("os").environ.get("HTTPS_PROXY"))
    w=[]
    with open(f"audio/s{i}.mp3","wb") as f:
        async for ch in c.stream():
            if ch["type"]=="audio": f.write(ch["data"])
            elif ch["type"]=="WordBoundary": w.append([round(ch["offset"]/1e7,3),ch["text"]])
    d=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f"audio/s{i}.mp3"]))
    return {"dur":d,"words":w}
async def main():
    r=[await one(i,t) for i,t in enumerate(S)]
    json.dump(r,open("tts.json","w"),ensure_ascii=False,indent=0)
    for x in r: print(round(x["dur"],2), " ".join(f"{a}:{b}" for a,b in x["words"]))
asyncio.run(main())
