import certifi; certifi.where=lambda:'/root/.ccr/ca-bundle.crt'
import asyncio,edge_tts
S,A,M,N='hi-IN-SwaraNeural','mr-IN-AarohiNeural','mr-IN-ManoharNeural','hi-IN-MadhurNeural'
L=[('v01',S,'एक सेकंड आजी… टॉर्च गिर गई।','-4%','+6Hz'),('v02',S,'अंदर गई थी… बाहर कैसे आई?','-12%','+6Hz'),('v03',A,'अनु? चुप क्यों हो गई?','-12%','-22Hz'),
('v05',A,'कोई है, तो बस इतना बोल… तुलसी को पानी दे दिया।','-14%','-22Hz'),('v06',S,'हाँ आजी… तुलसी को पानी दे दिया।','-14%','+6Hz'),('v07',A,'पुलिस को बुला रही हूँ। विनायक काका को भी।','-4%','-22Hz'),
('v08',S,'पाँच… छह… सात…','-18%','+4Hz'),('v10',M,'डर मत बेटी। मैं आ गया।','-16%','-8Hz'),('v12',N,'बाहर तूफ़ान था। काका… बिल्कुल सूखे थे।','-14%','-10Hz'),
('v13',S,'आजी… तुलसी को पानी दे दिया।','-20%','+4Hz'),('v14',M,'इतनी बारिश में… तुलसी को पानी?','-20%','-12Hz')]
async def m():
    await asyncio.gather(*[edge_tts.Communicate(t,v,rate=r,pitch=p).save(f'vo/{n}.mp3') for n,v,t,r,p in L])
asyncio.run(m())
