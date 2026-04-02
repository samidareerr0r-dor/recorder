from fastapi import FastAPI, File, UploadFile
from openai import OpenAI

app = FastAPI()
client = OpenAI()

@app.post("/upload")
async def upload(file: UploadFile = File(...)):
    # 音声読み込み
    audio_bytes = await file.read()

    # 一時ファイルとして保存
    with open("temp.webm", "wb") as f:
        f.write(audio_bytes)

    # 文字起こし
    transcription = client.audio.transcriptions.create(
        model="gpt-4o-mini-transcribe",
        file=open("temp.webm", "rb")
    )

    # 要約
    summary = client.chat.completions.create(
        model="gpt-4.1-mini",
        messages=[
            {"role": "system", "content": "授業内容を3行で要約して"},
            {"role": "user", "content": transcription.text}
        ]
    )

    return {"summary": summary.choices[0].message.content}
