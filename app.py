import os
import yt_dlp
from flask import Flask, request, jsonify, send_from_directory

app = Flask(__name__, static_url_path='', static_folder='.')
DOWNLOAD_FOLDER = 'downloads'

# Ensure the downloads directory exists
if not os.path.exists(DOWNLOAD_FOLDER):
    os.makedirs(DOWNLOAD_FOLDER)

@app.route('/')
def index():
    return app.send_static_file('index.html')

@app.route('/download', methods=['POST'])
def download_video():
    data = request.json
    url = data.get('url')

    if not url:
        return jsonify({"error": "មិនបានផ្តល់ URL ទេ"}), 400

    try:
        # Define download options for yt-dlp
        ydl_opts = {
            'outtmpl': os.path.join(DOWNLOAD_FOLDER, '%(title)s.%(ext)s'),
            'format': 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best',
            'merge_output_format': 'mp4',
            'postprocessors': [{
                'key': 'FFmpegVideoConvertor',
                'preferedformat': 'mp4',
            }],
        }
        
        # Get video info to determine the filename
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info_dict = ydl.extract_info(url, download=False)
            video_title = info_dict.get('title', 'video')
            filename = ydl.prepare_filename(info_dict)

        # Download the video
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])

        # Provide a link to the downloaded file
        download_link = f'/downloads/{os.path.basename(filename)}'
        return jsonify({
            "message": "ទាញយកបានជោគជ័យ! សូមចុចប៊ូតុងដើម្បីត្រឡប់ទៅទំព័រដើមវិញ។",
            "download_link": download_link
        })

    except yt_dlp.utils.DownloadError as e:
        return jsonify({"error": f"បរាជ័យក្នុងការទាញយកវីដេអូ: {str(e)}"}), 500
    except Exception as e:
        return jsonify({"error": f"មានកំហុស: {str(e)}"}), 500

@app.route('/downloads/<path:filename>')
def serve_download(filename):
    return send_from_directory(DOWNLOAD_FOLDER, filename, as_attachment=True)

if __name__ == '__main__':
    app.run(debug=True)