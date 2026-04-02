import os
from fastapi import FastAPI, File, UploadFile
from openai import OpenAI

app = FastAPI()

# ✅ 環境変数からAPIキー読む（これ必須）
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

@app.post("/upload")
async def upload(file: UploadFile = File(...)):
    # 音声読み込み
    audio_bytes = await file.read()

    # 一時ファイルとして保存
    temp_path = "temp.webm"
    with open(temp_path, "wb") as f:
        f.write(audio_bytes)

    # ✅ ファイルはwithで開け（基本中の基本）
    with open(temp_path, "rb") as audio_file:
        transcription = client.audio.transcriptions.create(
            model="gpt-4o-mini-transcribe",
            file=audio_file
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
