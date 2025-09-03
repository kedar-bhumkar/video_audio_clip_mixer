# Video Muxer 🎬

A powerful Python tool for combining multiple video clips with audio, featuring intelligent progress tracking, flexible folder handling, and comprehensive command-line interface.

## ✨ Features

- **🎞️ Video Combination**: Automatically combines multiple video files with proper scaling and aspect ratio handling
- **🎵 Audio Integration**: Adds audio tracks with smart looping when video is longer than audio
- **📁 Smart Folder Handling**: 
  - Default folder (`media/video`): Moves original files to backup
  - Custom folders: Preserves original files in their location
- **🎲 Random Selection**: Randomly selects audio files and generates unique output filenames
- **📊 Progress Tracking**: Real-time progress bars, time estimation, and file statistics
- **⚡ Command Line Interface**: Full CLI support with comprehensive options
- **🔄 Flexible Workflow**: Supports various input/output configurations

## 🚀 Quick Start

### Prerequisites

- Python 3.6+
- FFmpeg installed and available in PATH

### Installation

1. Clone or download the repository
2. Ensure FFmpeg is installed:
   ```bash
   # Windows (using chocolatey)
   choco install ffmpeg
   
   # macOS (using homebrew)
   brew install ffmpeg
   
   # Ubuntu/Debian
   sudo apt update && sudo apt install ffmpeg
   ```

### Basic Usage

```bash
# Simple usage - random audio selection
python app.py

# Use specific audio file
python app.py -a media/music/song.mp3

# Use custom video folder (no backup)
python app.py -f /path/to/videos -a beta.mp3

# Custom output folder
python app.py --output-folder my_videos -a song.mp3
```

## 📋 Command Line Options

| Option | Description | Default |
|--------|-------------|---------|
| `-f, --folder` | Video folder path | `media/video` |
| `-a, --audio` | Audio file (filename or full path) | Random selection |
| `-o, --output` | Output filename | Auto-generated |
| `--output-folder` | Output folder for final video | `output` |
| `--music-folder` | Music folder for random selection | `media/music` |
| `--no-audio` | Process without adding audio | False |
| `--no-backup` | Skip moving original files to backup | False |

## 📁 Folder Structure

```
project/
├── app.py                 # Main application
├── media/
│   ├── video/            # Default video input folder
│   │   ├── clip1.mp4
│   │   ├── clip2.mp4
│   │   └── backup/       # Created automatically
│   └── music/            # Default audio folder
│       ├── song1.mp3
│       └── song2.mp3
├── output/               # Final videos (created automatically)
└── README.md
```

## 🎯 Usage Examples

### Basic Examples

```bash
# Random audio, default settings
python app.py

# Specific audio file
python app.py -a media/music/song.mp3

# Just filename (assumes it's in music folder)
python app.py -a beta.mp3

# Custom output filename
python app.py -o my_final_video.mp4 -a song.mp3
```

### Advanced Examples

```bash
# Custom video folder (videos stay in original location)
python app.py -f /path/to/videos -a song.mp3

# Custom output folder
python app.py --output-folder final_videos -a beta.mp3

# Process without audio
python app.py --no-audio

# Skip backup even with default folder
python app.py --no-backup -a song.mp3

# Full custom setup
python app.py -f /videos -a /music/song.mp3 -o custom.mp4 --output-folder results
```

## 🔄 Workflow Behavior

### Default Folder (`media/video`)
1. Processes videos from `media/video/`
2. Moves original files to `media/video/backup/`
3. Saves final video to `output/`

### Custom Folder
1. Processes videos from specified folder
2. **Preserves** original files in their location
3. Saves final video to `output/`

## 📊 Progress Tracking

The tool provides comprehensive progress tracking:

- **Overall Progress**: Step-by-step progress with visual bars
- **Time Tracking**: Real-time processing time and estimates
- **File Statistics**: Files processed, remaining, completion percentage
- **Status Updates**: Clear messages about current operations

Example output:
```
🎬 Video Muxer - Starting Processing
==================================================
📁 Using default video folder: media/video
💾 Backup: Original files will be moved to backup folder
📝 Generated output filename: song_20241221_143052_7834.mp4
📹 Found 6 video files to process
🔍 Analyzing video resolutions...
Analyzing |████████████████████████████████████████████████| 100.0% Complete
🎯 Target resolution: 1920x1080
⏱️  Estimated processing time: 12.0s (rough estimate)
...
🎉 PROCESSING COMPLETE!
==================================================
⏱️  Total processing time: 3m 2.7s
📁 Final output: song_20241221_143052_7834.mp4
📂 Output location: output/song_20241221_143052_7834.mp4
📊 Files processed: 6 videos
🎵 Audio: Added successfully
💾 Backup: Original files moved to backup folder
📁 Output: Final video moved to output folder
==================================================
```

## 🎵 Audio Features

- **Smart Duration Handling**: 
  - If video > audio: Loops audio from the beginning
  - If audio > video: Uses audio segment from the beginning
- **Random Selection**: Automatically picks random audio files
- **Multiple Formats**: Supports MP3, WAV, AAC, M4A
- **Filename Integration**: Uses audio filename as output prefix

## 🛠️ Technical Details

- **Video Processing**: Uses FFmpeg with libx264 codec
- **Audio Processing**: AAC encoding with 192k bitrate
- **Scaling**: Automatic scaling to maximum resolution with aspect ratio preservation
- **Error Handling**: Comprehensive error handling with graceful fallbacks

## 📝 Help

Get detailed help with:
```bash
python app.py --help
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📄 License

This project is open source and available under the MIT License.

## 🐛 Troubleshooting

### Common Issues

1. **FFmpeg not found**: Ensure FFmpeg is installed and in your PATH
2. **No videos found**: Check that video files are in the correct folder
3. **Audio not found**: Verify audio files exist in the music folder
4. **Permission errors**: Ensure write permissions for output and backup folders

### Getting Help

If you encounter issues:
1. Check the error messages in the console output
2. Verify all file paths are correct
3. Ensure FFmpeg is properly installed
4. Check file permissions

---

**Happy Video Processing! 🎬✨**
