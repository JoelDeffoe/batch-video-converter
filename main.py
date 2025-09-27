import os
import subprocess
import shutil
from datetime import datetime
import json
import logging

def load_settings(settings_file):
    with open(settings_file, 'r') as file:
        config = json.load(file)
    return config

def setup_logging(log_folder):
    log_file = os.path.join(log_folder, f"conversion_log_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt")
    logging.basicConfig(
        filename=log_file,
        level=logging.INFO,
        format='%(asctime)s [%(levelname)s]: %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    return log_file

def convert_mkv_to_mp4(config, log_folder):
    # Ensure the output folders exist, create if not
    os.makedirs(config['output_folder'], exist_ok=True)
    os.makedirs(config['output_kvm_folder'], exist_ok=True)
    os.makedirs(config['error_folder'], exist_ok=True)

    setup_logging(log_folder)
    logging.info(f"Conversion started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

    start_time = datetime.now()
    print(f"Conversion started at: {start_time.strftime('%Y-%m-%d %H:%M:%S')}")

    # Loop through all MKV files in the input folder
    for file_name in os.listdir(config['input_folder']):
        if file_name.endswith('.mkv'):
            input_file = os.path.join(config['input_folder'], file_name)
            print(f"fille to woke in mkv file: {input_file}")
            output_file = os.path.join(config['output_folder'], file_name.replace('.mkv', '.mp4'))

            # FFmpeg command to convert MKV to MP4
            ffmpeg_cmd = [
                config['ffmpeg_path'],
                '-y', '-i', input_file,
                '-c:v', 'libx264',
                '-preset', 'medium',
                '-c:a', 'aac',
                '-strict', 'experimental',
                '-b:a', '192k',
                output_file
            ]

            try:
                # Run FFmpeg command without tqdm (progress bar)
                subprocess.run(ffmpeg_cmd, check=True)

                print(f"Conversion successful. Output file: {output_file}")
                logging.info(f"Conversion successful. Output file: {output_file}")

                # Move the converted file to the specified output folder
                moved_output_file = os.path.join(config['output_kvm_folder'], file_name)
                shutil.move(input_file, moved_output_file)
                print(f"Moved: {moved_output_file}")
                logging.info(f"Moved: {moved_output_file}")
            except subprocess.CalledProcessError as e:
                logging.error(f"Error during conversion of '{input_file}': {e}",exc_info=True)
            except Exception as e:
                logging.error(f"Unhandled error during conversion of '{input_file}': {e}",exc_info=True)
            
    logging.info(f"Conversion finished at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

    end_time = datetime.now()
    print(f"Conversion finished at: {end_time.strftime('%Y-%m-%d %H:%M:%S')}")
    
    elapsed_time = end_time - start_time
    print(f"Total time elapsed: {elapsed_time}")
    logging.info(f"Total time elapsed: {elapsed_time}")
    logging.shutdown()


# Example usage
settings_file = 'config.json'
log_folder = 'logs'
config = load_settings(settings_file)
convert_mkv_to_mp4(config, log_folder)