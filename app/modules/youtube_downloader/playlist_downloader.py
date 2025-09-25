import os
import yt_dlp


def download_playlist_as_mp3(playlist_url: str):
    """
    Downloads a YouTube playlist (or single video) as 320 kbps MP3s,
    creating a subfolder named after the playlist or video.

    Args:
        playlist_url: The URL of the YouTube playlist to download.
    """
    # Define the path to the 'music' folder on the Desktop
    DESKTOP_PATH = os.path.expanduser("~/Desktop")
    MUSIC_FOLDER = os.path.join(DESKTOP_PATH, "Music")

    # Ensure the music directory exists
    os.makedirs(MUSIC_FOLDER, exist_ok=True)

    # Use %(playlist_title)s for playlist name, fallback to video title if single video
    outtmpl = os.path.join(
        MUSIC_FOLDER,
        "%(playlist_title|title)s",  # folder = playlist title (or video title)
        "%(title)s.%(ext)s",  # file   = video title
    )

    print(f"[+] Download directory: {MUSIC_FOLDER}")

    # Configure yt-dlp options
    ydl_opts = {
        "format": "bestaudio/best",  # Download the best audio-only format
        "outtmpl": outtmpl,
        "postprocessors": [
            {
                "key": "FFmpegExtractAudio",
                "preferredcodec": "mp3",
                "preferredquality": "320",
            }
        ],
        "ignoreerrors": True,  # Continue downloading the rest of the playlist if a video fails
        "quiet": False,
        "progress": True,
        "keepvideo": False,  # Delete the original downloaded file (e.g., .webm)
        "verbose": False,
    }

    print(f"[+] Starting download for playlist: {playlist_url}")

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:  # type: ignore
            ydl.download([playlist_url])
        print("\n[+] Playlist download complete!")
    except Exception as e:
        print(f"\n[-] An error occurred: {e}")


if __name__ == "__main__":
    # --- USAGE EXAMPLE ---
    # Replace this with the URL of the playlist you want to download
    # target_playlist = "https://www.youtube.com/watch?v=vNBbQV_rCzQ&list=PLQeroY7XkiFFWqBC2tmAx8H5PP0xiAOXh&index=1&ab_channel=TheRealGMusicTV"

    target_playlist = input(
        "Please paste the url of the Track/Playlist you wish to download: "
    )

    download_playlist_as_mp3(target_playlist)
