#!/bin/bash
# Script to robustly download the SMD_13cls_yolo dataset from Hugging Face
# It retries automatically if the API rate limit (429) is hit.

REPO_ID="ARG-NCTU/SMD_13cls_yolo"
LOCAL_DIR="/home/jetseaai/rtdetr_spscd_buoy/ARG-NCTU/SMD_13cls_yolo"

echo "Starting download of $REPO_ID to $LOCAL_DIR..."

while true; do
    echo "Attempting download..."
    # Use huggingface-cli to download. It skips already downloaded files.
    # We use --local-dir-use-symlinks False to get actual files.
    huggingface-cli download --repo-type dataset "$REPO_ID" --local-dir "$LOCAL_DIR" --local-dir-use-symlinks False
    
    EXIT_CODE=$?
    
    if [ $EXIT_CODE -eq 0 ]; then
        echo "Download completed successfully!"
        break
    else
        echo "Download failed (likely due to rate limit). Waiting 5 minutes before retrying..."
        sleep 300
    fi
done
