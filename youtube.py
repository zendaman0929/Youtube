import urllib.request
import xml.etree.ElementTree as ET
import json
import os

# 通知したいチャンネル（がんさん）
CHANNELS = {
    "がんさん": "UC6z6qwz1Mq3E5h35gj7cKjw",
}

# YouTube用のntfyトピック名
NTFY_TOPIC = "Zendaman0929_yt"

# 前回送った動画IDを覚えておくファイル
STATE_FILE = "last_videos.json"

def load_state():
    if os.path.exists(STATE_FILE):
        with open(STATE_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}

def save_state(state):
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False, indent=2)

def send_ntfy(title, message):
    payload = {
        "topic": NTFY_TOPIC,
        "title": title,
        "message": message,
    }
    req = urllib.request.Request(
        "https://ntfy.sh/",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST"
    )
    with urllib.request.urlopen(req, timeout=15) as res:
        print(f"送信完了: {title}", flush=True)

def check_youtube():
    state = load_state()
    ns = {
        "atom": "http://www.w3.org/2005/Atom",
        "yt": "http://www.youtube.com/xml/schemas/2015",
    }
    updated = False

    for name, channel_id in CHANNELS.items():
        rss_url = f"https://www.youtube.com/feeds/videos.xml?channel_id={channel_id}"
        try:
            with urllib.request.urlopen(rss_url, timeout=15) as res:
                xml_data = res.read()
        except Exception as e:
            print(f"{name} の取得に失敗しました: {e}", flush=True)
            continue

        root = ET.fromstring(xml_data)
        entry = root.find("atom:entry", ns)
        if entry is None:
            continue

        video_id = entry.find("yt:videoId", ns).text
        video_title = entry.find("atom:title", ns).text
        video_link = entry.find("atom:link", ns).attrib["href"]

        if state.get(name) != video_id:
            # 初回実行時は履歴だけ保存（大量通知・過去動画の誤送信防止）
            if name in state:
                send_ntfy(
                    f"新着動画：{name}",
                    f"{video_title}\n{video_link}"
                )
            else:
                print(f"{name} の最新動画を初期登録しました: {video_title}", flush=True)
            state[name] = video_id
            updated = True
        else:
            print(f"{name} は新着なし", flush=True)

    if updated:
        save_state(state)

if __name__ == "__main__":
    check_youtube()