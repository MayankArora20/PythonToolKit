from pathlib import Path
from urllib.parse import parse_qs, urlparse
import yt_dlp

#if value is empty, it starts from starting.
PLAYLISTS = {
    "https://youtube.com/playlist?list=PL31dtKZQUrKUX9ARCRBjofnw5ix1pITED&si=a55ZDazrlH9oHHnU": "https://youtu.be/5daM3DIAQkk?si=__lSJVMb6FWWMYyJ"
    
}
MAX_HEIGHT = 480
DOWNLOAD_DIR = Path(__file__).resolve().parent


def extract_video_id(url: str) -> str | None:
    if not url:
        return None

    parsed = urlparse(url.strip())
    host = parsed.netloc.lower()

    if "youtu.be" in host:
        video_id = parsed.path.strip("/").split("/")[0]
        return video_id or None

    if "youtube.com" in host:
        if parsed.path == "/watch":
            ids = parse_qs(parsed.query).get("v")
            return ids[0] if ids else None
        for prefix in ("/shorts/", "/embed/", "/live/"):
            if parsed.path.startswith(prefix):
                video_id = parsed.path[len(prefix) :].split("/")[0]
                return video_id or None

    return None


def find_playlist_start(playlist_url: str, start_video_url: str, base_opts: dict) -> int:
    target_id = extract_video_id(start_video_url)
    if not target_id:
        return 1

    inspect_opts = {
        **base_opts,
        "extract_flat": "in_playlist",
        "quiet": True,
        "no_warnings": True,
    }

    with yt_dlp.YoutubeDL(inspect_opts) as ydl:
        info = ydl.extract_info(playlist_url, download=False)

    entries = (info or {}).get("entries") or []
    for idx, entry in enumerate(entries, start=1):
        if not entry:
            continue
        entry_id = entry.get("id") or extract_video_id(entry.get("url") or "")
        if entry_id == target_id:
            return idx

    print(
        f"Warning: Video '{start_video_url}' not found in playlist. Starting from video 1."
    )
    return 1


def main():
    base_opts = {
        "format": (
            f"bestvideo[height<={MAX_HEIGHT}][ext=mp4]+bestaudio[ext=m4a]/"
            f"best[height<={MAX_HEIGHT}][ext=mp4]"
        ),
        "merge_output_format": "mp4",
        "outtmpl": str(
            DOWNLOAD_DIR / "%(playlist_title)s" / "%(title)s [%(id)s].%(ext)s"
        ),
        "windowsfilenames": True,
        "ignoreerrors": True,
        "noplaylist": False,
    }

    for playlist_url, start_video_url in PLAYLISTS.items():
        start_index = find_playlist_start(playlist_url, start_video_url, base_opts)
        print(f"\nDownloading playlist: {playlist_url} (starting at #{start_index})")

        ydl_opts = {
            **base_opts,
            "playliststart": start_index,
        }
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([playlist_url])


if __name__ == "__main__":
    main()