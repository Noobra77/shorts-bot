import base64, hashlib, json, os, sys
import requests

API = "https://backend.composio.dev/api/v3.1"
KEY = os.environ["COMPOSIO_API_KEY"]
ACCOUNT = os.environ.get("YOUTUBE_ACCOUNT_ID", "youtube_scant-warmth")
HDR = {"x-api-key": KEY, "Content-Type": "application/json"}

def md5_of(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

def stage(path):
    # step 1: presigned URL from Composio
    r = requests.post(f"{API}/files/upload/request", headers=HDR, json={
        "toolkit_slug": "youtube", "tool_slug": "YOUTUBE_MULTIPART_UPLOAD_VIDEO",
        "filename": os.path.basename(path), "mimetype": "video/mp4", "md5": md5_of(path)}, timeout=60)
    r.raise_for_status()
    meta = r.json()
    # step 2: PUT the bytes to the presigned URL (no API key on this request)
    with open(path, "rb") as f:
        put = requests.put(meta["new_presigned_url"], data=f, headers={"Content-Type": "video/mp4"}, timeout=900)
    put.raise_for_status()
    return meta["key"]

def publish(s3key, name, title, description):
    body = {
        "connected_account_id": ACCOUNT,
        "arguments": {
            "title": title[:100], "description": description, "tags": ["shorts", "science"],
            "categoryId": "28", "privacyStatus": "public",
            "videoFile": {"name": name, "mimetype": "video/mp4", "s3key": s3key},
        },
    }
    r = requests.post(f"{API}/tools/execute/YOUTUBE_MULTIPART_UPLOAD_VIDEO", headers=HDR, json=body, timeout=900)
    r.raise_for_status()
    return r.json()

if __name__ == "__main__":
    mp4, title, description = sys.argv[1], sys.argv[2], sys.argv[3]
    key = stage(mp4)
    res = publish(key, os.path.basename(mp4), title, description)
    print(json.dumps(res)[:800])
    os.makedirs("out", exist_ok=True)
    open("out/upload_result.json", "w").write(json.dumps(res))
