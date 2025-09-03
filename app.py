import os
import subprocess
import json
import random
import shutil
import time
import sys
import argparse
from datetime import datetime

def print_progress_bar(current, total, prefix='Progress', suffix='Complete', length=50):
    """Print a progress bar to the console."""
    percent = ("{0:.1f}").format(100 * (current / float(total)))
    filled_length = int(length * current // total)
    bar = '█' * filled_length + '-' * (length - filled_length)
    print(f'\r{prefix} |{bar}| {percent}% {suffix}', end='\r')
    if current == total:
        print()  # New line on complete

def format_time(seconds):
    """Format seconds into human readable time."""
    if seconds < 60:
        return f"{seconds:.1f}s"
    elif seconds < 3600:
        return f"{seconds//60:.0f}m {seconds%60:.1f}s"
    else:
        return f"{seconds//3600:.0f}h {(seconds%3600)//60:.0f}m {seconds%60:.1f}s"

def print_file_stats(completed, total, current_file=None):
    """Print file processing statistics."""
    if current_file:
        print(f"\n📁 Processing: {os.path.basename(current_file)}")
    print(f"📊 Files: {completed}/{total} completed ({completed/total*100:.1f}%)")
    if completed > 0 and total > completed:
        remaining = total - completed
        print(f"⏳ Remaining: {remaining} file{'s' if remaining != 1 else ''}")

def print_processing_step(step, total_steps, description):
    """Print current processing step."""
    print(f"\n🔄 Step {step}/{total_steps}: {description}")
    print_progress_bar(step-1, total_steps, prefix='Overall Progress', length=30)

def get_video_resolution(video_file):
    """Return (width, height) of a video using ffprobe."""
    cmd = [
        "ffprobe", "-v", "error",
        "-select_streams", "v:0",
        "-show_entries", "stream=width,height",
        "-of", "json",
        video_file
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    info = json.loads(result.stdout)
    stream = info["streams"][0]
    return int(stream["width"]), int(stream["height"])

def get_video_duration(video_file):
    """Get video duration in seconds using ffprobe."""
    cmd = [
        "ffprobe", "-v", "error",
        "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1",
        video_file
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    try:
        return float(result.stdout.strip())
    except ValueError:
        return 0

def get_audio_duration(audio_file):
    """Get audio duration in seconds using ffprobe."""
    cmd = [
        "ffprobe", "-v", "error",
        "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1",
        audio_file
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    try:
        return float(result.stdout.strip())
    except ValueError:
        return 0

def create_audio_loop(audio_file, target_duration, output_audio_file):
    """Create a looped audio file to match target duration."""
    audio_duration = get_audio_duration(audio_file)
    
    if audio_duration <= 0:
        print(f"Error: Could not get audio duration for {audio_file}")
        return False
    
    # Calculate how many times we need to loop
    loops_needed = int(target_duration / audio_duration) + 1
    
    # Create a temporary file with the looped audio
    temp_audio_file = output_audio_file.replace('.aac', '_temp.aac')
    
    # Use ffmpeg to create a looped audio
    cmd = [
        "ffmpeg", "-y",
        "-stream_loop", str(loops_needed),
        "-i", audio_file,
        "-t", str(target_duration),
        "-c:a", "aac",
        "-b:a", "192k",
        temp_audio_file
    ]
    
    result = subprocess.run(cmd, capture_output=True, text=True)
    
    if result.returncode == 0:
        # Rename temp file to final output
        shutil.move(temp_audio_file, output_audio_file)
        return True
    else:
        print(f"Error creating audio loop: {result.stderr}")
        if os.path.exists(temp_audio_file):
            os.remove(temp_audio_file)
        return False

def add_audio_to_video(video_file, audio_file=None, music_folder="media/music"):
    """Add audio to video, handling cases where video is longer than audio."""
    print("🎵 Starting audio processing...")
    
    if not audio_file:
        # Find audio files in music folder
        if not os.path.exists(music_folder):
            print(f"❌ Music folder not found: {music_folder}")
            return video_file
        
        audio_files = [f for f in os.listdir(music_folder) 
                      if f.lower().endswith(('.mp3', '.wav', '.aac', '.m4a'))]
        
        if not audio_files:
            print(f"❌ No audio files found in {music_folder}")
            return video_file
        
        # Randomly select an audio file
        selected_audio = random.choice(audio_files)
        audio_file = os.path.join(music_folder, selected_audio)
        print(f"🎲 Randomly selected audio file: {selected_audio}")
    else:
        print(f"🎵 Using specified audio file: {os.path.basename(audio_file)}")
    
    if not os.path.exists(audio_file):
        print(f"❌ Audio file not found: {audio_file}")
        return video_file
    
    # Get durations
    print("⏱️  Analyzing video and audio durations...")
    video_duration = get_video_duration(video_file)
    audio_duration = get_audio_duration(audio_file)
    
    if video_duration <= 0 or audio_duration <= 0:
        print("❌ Error: Could not get video or audio duration")
        return video_file
    
    print(f"📹 Video duration: {format_time(video_duration)}")
    print(f"🎵 Audio duration: {format_time(audio_duration)}")
    
    # Create output file path
    video_dir = os.path.dirname(video_file)
    video_name = os.path.basename(video_file)
    output_file = os.path.join(video_dir, f"with_audio_{video_name}")
    
    # Prepare audio file
    temp_audio_file = os.path.join(video_dir, "temp_audio.aac")
    
    try:
        if video_duration > audio_duration:
            print("🔄 Video is longer than audio. Creating looped audio...")
            if not create_audio_loop(audio_file, video_duration, temp_audio_file):
                return video_file
            print("✅ Audio loop created successfully")
        else:
            print("✂️  Audio is longer than video. Extracting audio segment...")
            # Extract audio segment from the beginning
            cmd = [
                "ffmpeg", "-y",
                "-i", audio_file,
                "-t", str(video_duration),
                "-c:a", "aac",
                "-b:a", "192k",
                temp_audio_file
            ]
            result = subprocess.run(cmd, capture_output=True, text=True)
            if result.returncode != 0:
                print(f"❌ Error extracting audio segment: {result.stderr}")
                return video_file
            print("✅ Audio segment extracted successfully")
        
        # Combine video and audio
        print("🎬 Combining video and audio...")
        cmd = [
            "ffmpeg", "-y",
            "-i", video_file,
            "-i", temp_audio_file,
            "-c:v", "copy",
            "-c:a", "aac",
            "-map", "0:v:0",
            "-map", "1:a:0",
            "-shortest",
            output_file
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode == 0:
            print(f"✅ Successfully added audio to video: {os.path.basename(output_file)}")
            return output_file
        else:
            print(f"❌ Error combining video and audio: {result.stderr}")
            return video_file
    
    finally:
        # Clean up temporary audio file
        if os.path.exists(temp_audio_file):
            os.remove(temp_audio_file)
            print("🧹 Cleaned up temporary audio file")

def move_to_backup(folder_path, processed_videos, output_file):
    """Move individual video clips to backup folder after processing."""
    backup_dir = os.path.join(folder_path, "backup")
    os.makedirs(backup_dir, exist_ok=True)
    
    print(f"💾 Creating backup in: {os.path.basename(backup_dir)}/")
    
    moved_count = 0
    total_files = len([v for v in processed_videos if v != output_file])
    
    for i, video_path in enumerate(processed_videos):
        video_name = os.path.basename(video_path)
        backup_path = os.path.join(backup_dir, video_name)
        
        # Don't move the output file
        if video_path == output_file:
            continue
            
        try:
            if os.path.exists(video_path):
                shutil.move(video_path, backup_path)
                moved_count += 1
                print_progress_bar(moved_count, total_files, prefix='Backing up', suffix='files')
        except Exception as e:
            print(f"\n❌ Error moving {video_name} to backup: {e}")
    
    print(f"\n✅ Successfully moved {moved_count}/{total_files} files to backup folder")

def move_to_output_folder(final_video_path, output_folder="output"):
    """Move the final generated video to the output folder."""
    if not os.path.exists(final_video_path):
        print(f"❌ Final video file not found: {final_video_path}")
        return None
    
    # Create output folder if it doesn't exist
    os.makedirs(output_folder, exist_ok=True)
    
    # Get the filename
    video_filename = os.path.basename(final_video_path)
    output_path = os.path.join(output_folder, video_filename)
    
    try:
        # Move the file to output folder
        shutil.move(final_video_path, output_path)
        print(f"📁 Moved final video to output folder: {output_path}")
        return output_path
    except Exception as e:
        print(f"❌ Error moving video to output folder: {e}")
        return final_video_path

def generate_random_output_filename(folder_path, audio_filename=None):
    """Generate a random output filename with timestamp using audio filename as prefix."""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    random_suffix = random.randint(1000, 9999)
    
    if audio_filename:
        # Extract filename without extension
        audio_name = os.path.splitext(os.path.basename(audio_filename))[0]
        prefix = f"{audio_name}_"
    else:
        prefix = "vdo_"
    
    filename = f"{prefix}{timestamp}_{random_suffix}.mp4"
    return os.path.join(folder_path, filename)

def combine_videos_auto(folder_path, output_file=None, add_audio=True, audio_file=None, music_folder="media/music", output_folder="output", skip_backup=False):
    start_time = time.time()
    
    # Determine if we should skip backup based on folder path
    # If folder_path is not the default "media/video", assume it's a custom location
    default_video_folder = "media/video"
    is_custom_folder = os.path.abspath(folder_path) != os.path.abspath(default_video_folder)
    
    # Skip backup if explicitly requested OR if using custom folder
    should_skip_backup = skip_backup or is_custom_folder
    
    # Calculate total steps based on options
    total_steps = 2  # Video processing + output move (base steps)
    if add_audio:
        total_steps += 1  # Audio processing
    if not should_skip_backup:
        total_steps += 1  # Backup step
    
    print("🎬 Video Muxer - Starting Processing")
    print("=" * 50)
    
    # Inform user about backup behavior
    if is_custom_folder:
        print(f"📁 Using custom video folder: {folder_path}")
        print("💾 Backup: Skipped (custom folder - videos will remain in original location)")
    elif skip_backup:
        print("💾 Backup: Skipped (--no-backup specified)")
    else:
        print(f"📁 Using default video folder: {folder_path}")
        print("💾 Backup: Original files will be moved to backup folder")
    
    # Determine audio filename early for output filename generation
    selected_audio_file = None
    if add_audio:
        if audio_file:
            selected_audio_file = audio_file
        else:
            # Find audio files in music folder for random selection
            if os.path.exists(music_folder):
                audio_files = [f for f in os.listdir(music_folder) 
                              if f.lower().endswith(('.mp3', '.wav', '.aac', '.m4a'))]
                if audio_files:
                    selected_audio = random.choice(audio_files)
                    selected_audio_file = os.path.join(music_folder, selected_audio)
    
    # Generate random output filename if not provided
    if output_file is None:
        output_file = generate_random_output_filename(folder_path, selected_audio_file)
        print(f"📝 Generated output filename: {os.path.basename(output_file)}")
    
    # Collect video files
    print_processing_step(1, total_steps, "Collecting and analyzing video files")
    videos = [os.path.join(folder_path, f) for f in os.listdir(folder_path)
              if f.lower().endswith((".mp4", ".mov", ".mkv", ".avi"))]
    videos.sort()

    if not videos:
        print("❌ No videos found in folder.")
        return

    print(f"📹 Found {len(videos)} video files to process")
    
    # Store original video paths for backup
    original_videos = videos.copy()

    # Detect maximum width and height across all clips
    print("🔍 Analyzing video resolutions...")
    max_w, max_h = 0, 0
    for i, v in enumerate(videos):
        print_progress_bar(i, len(videos), prefix='Analyzing', suffix='videos')
        w, h = get_video_resolution(v)
        max_w, max_h = max(max_w, w), max(max_h, h)

    print(f"\n🎯 Target resolution: {max_w}x{max_h}")
    print(f"⏱️  Estimated processing time: {len(videos) * 2:.1f}s (rough estimate)")

    # Build inputs and scaling filters
    print_processing_step(2, total_steps, "Building video combination filters")
    inputs = []
    streams = []
    for i, v in enumerate(videos):
        inputs += ["-i", v]
        streams.append(
            f"[{i}:v]scale=w={max_w}:h={max_h}:force_original_aspect_ratio=decrease"
            f",pad={max_w}:{max_h}:(ow-iw)/2:(oh-ih)/2:black[v{i}]"
        )

    # Build concat filter
    concat_inputs = "".join([f"[v{i}]" for i in range(len(videos))])
    filter_complex = ";".join(streams) + ";" + concat_inputs + f"concat=n={len(videos)}:v=1:a=0[outv]"

    print("🎞️  Combining videos with FFmpeg...")
    print("⏳ This may take a while depending on video size and count...")

    cmd = [
        "ffmpeg", "-y",
        *inputs,
        "-filter_complex", filter_complex,
        "-map", "[outv]",
        "-c:v", "libx264", "-crf", "18", "-preset", "fast",
        output_file
    ]

    # Run FFmpeg with progress tracking
    process_start = time.time()
    result = subprocess.run(cmd, capture_output=True, text=True)
    process_time = time.time() - process_start
    
    if result.returncode != 0:
        print(f"❌ Error combining videos: {result.stderr}")
        return
    
    print(f"✅ Successfully combined {len(videos)} videos in {format_time(process_time)}")
    print(f"📁 Output: {os.path.basename(output_file)}")
    
    # Add audio if requested
    if add_audio:
        print_processing_step(3, total_steps, "Adding audio to combined video")
        audio_start = time.time()
        final_output = add_audio_to_video(output_file, selected_audio_file, music_folder)
        audio_time = time.time() - audio_start
        
        if final_output != output_file:
            # Remove the video without audio if audio was successfully added
            try:
                os.remove(output_file)
                print(f"🗑️  Removed video without audio: {os.path.basename(output_file)}")
            except Exception as e:
                print(f"⚠️  Warning: Could not remove {output_file}: {e}")
            output_file = final_output
            print(f"🎵 Audio processing completed in {format_time(audio_time)}")
        else:
            print(f"⚠️  Audio processing skipped or failed")
    
    # Move original clips to backup (if not skipped)
    if not should_skip_backup:
        print_processing_step(total_steps - 1, total_steps, "Moving original clips to backup")
        backup_start = time.time()
        move_to_backup(folder_path, original_videos, output_file)
        backup_time = time.time() - backup_start
    else:
        if is_custom_folder:
            print("⏭️  Skipping backup step (custom folder - videos remain in original location)")
        else:
            print("⏭️  Skipping backup step (--no-backup specified)")
    
    # Move final video to output folder
    print_processing_step(total_steps, total_steps, "Moving final video to output folder")
    output_start = time.time()
    final_output_path = move_to_output_folder(output_file, output_folder)
    output_time = time.time() - output_start
    
    # Final summary
    total_time = time.time() - start_time
    print("\n" + "=" * 50)
    print("🎉 PROCESSING COMPLETE!")
    print("=" * 50)
    print(f"⏱️  Total processing time: {format_time(total_time)}")
    print(f"📁 Final output: {os.path.basename(final_output_path)}")
    print(f"📂 Output location: {final_output_path}")
    print(f"📊 Files processed: {len(original_videos)} videos")
    if add_audio:
        print(f"🎵 Audio: Added successfully")
    if should_skip_backup:
        if is_custom_folder:
            print(f"💾 Backup: Skipped (custom folder - videos remain in original location)")
        else:
            print(f"💾 Backup: Skipped (--no-backup specified)")
    else:
        print(f"💾 Backup: Original files moved to backup folder")
    print(f"📁 Output: Final video moved to {output_folder} folder")
    print("=" * 50)
    
    return final_output_path

def parse_arguments():
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        description="Video Muxer - Combine multiple video clips with audio",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python app.py                                    # Use random audio file from default folder
  python app.py -a media/music/song.mp3           # Use specific audio file
  python app.py -a beta.mp3                       # Use audio file from default music folder
  python app.py -o my_output.mp4                  # Specify output filename
  python app.py -f /path/to/videos -a song.mp3    # Use custom video folder (no backup)
  python app.py -f media/video -a song.mp3        # Use default video folder (with backup)
  python app.py --output-folder final_videos      # Use custom output folder
  python app.py --no-audio                        # Process without adding audio
  python app.py --no-backup                       # Skip backup even with default folder
        """
    )
    
    parser.add_argument(
        '-f', '--folder',
        default='media/video',
        help='Path to folder containing video files. If not default "media/video", backup is skipped and videos remain in original location (default: media/video)'
    )
    
    parser.add_argument(
        '-a', '--audio',
        help='Audio file to use (filename or full path). If not specified, randomly selects from music folder'
    )
    
    parser.add_argument(
        '-o', '--output',
        help='Output filename (default: auto-generated with audio filename prefix)'
    )
    
    parser.add_argument(
        '--output-folder',
        default='output',
        help='Output folder for final video (default: output)'
    )
    
    parser.add_argument(
        '--music-folder',
        default='media/music',
        help='Music folder for random audio selection (default: media/music)'
    )
    
    parser.add_argument(
        '--no-audio',
        action='store_true',
        help='Process videos without adding audio'
    )
    
    parser.add_argument(
        '--no-backup',
        action='store_true',
        help='Skip moving original files to backup folder'
    )
    
    return parser.parse_args()

def main():
    """Main function to handle command line arguments and run the video muxer."""
    try:
        args = parse_arguments()
        
        # Handle audio file path
        audio_file = None
        if args.audio:
            if os.path.isabs(args.audio) or os.path.exists(args.audio):
                # Full path provided
                audio_file = args.audio
            else:
                # Just filename, assume it's in the music folder
                audio_file = os.path.join(args.music_folder, args.audio)
        
        # Run the video muxer
        result = combine_videos_auto(
            folder_path=args.folder,
            output_file=args.output,
            add_audio=not args.no_audio,
            audio_file=audio_file,
            music_folder=args.music_folder,
            output_folder=args.output_folder,
            skip_backup=args.no_backup
        )
        
        if result:
            print(f"\n🎉 Success! Final video created at: {result}")
        else:
            print("\n❌ Failed to create final video.")
            sys.exit(1)
            
    except KeyboardInterrupt:
        print("\n\n⚠️  Process interrupted by user.")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ An error occurred: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()