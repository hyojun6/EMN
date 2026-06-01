import edge_tts

communicate = edge_tts.Communicate("안녕하세요", "ko-KR-SunHiNeural")
for chunk in communicate.stream():
    if chunk["type"] == "audio":
        print("audio chunk received", len(chunk["data"]))
