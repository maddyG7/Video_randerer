# Words That Work - video renderer

Renders a clean 13.5-second vertical (1080x1920) Say This / Not That video, built with Python (Pillow) and FFmpeg.
No watermarks, no paid tools. Runs for free on GitHub Actions (public repository).

## Files
- `render_video.py` - the renderer (reads NOT_THAT, SAY_THIS, TIP from environment variables)
- `assets/logo.png` - your page logo shown in the header
- `fonts/` - Poppins font files (SIL Open Font License)
- `.github/workflows/render-video.yml` - the GitHub job that renders a video and publishes it as a release file

## One-time setup
1. Create a new **public** repository on GitHub (for example `wtw-video-renderer`) and upload all of these files, keeping the folder structure.
2. Open the **Actions** tab and enable workflows if asked.
3. Click **Render video -> Run workflow**, fill in the four boxes, and run it. After about a minute, open **Releases** to find `video.mp4`.
4. (Optional) Add a repository secret named `N8N_WEBHOOK_URL` if you want GitHub to tell n8n when a video is ready.

## Calling it from n8n
HTTP Request node, method POST:
`https://api.github.com/repos/YOUR_USERNAME/YOUR_REPO/actions/workflows/render-video.yml/dispatches`

Headers: `Authorization: Bearer YOUR_TOKEN`, `Accept: application/vnd.github+json`, `X-GitHub-Api-Version: 2022-11-28`

Body (JSON): `{"ref":"main","inputs":{"video_id":"5","not_that":"...","say_this":"...","tip":"..."}}`

Create YOUR_TOKEN as a fine-grained personal access token limited to this one repository, with the **Actions: Read and write** permission. Store it only as an n8n credential.

The finished video appears at:
`https://github.com/YOUR_USERNAME/YOUR_REPO/releases/download/video-5/video.mp4`

## Test on your own computer
`pip install pillow` and have FFmpeg installed, then run `python render_video.py`. The video is saved in `out/video.mp4`.
