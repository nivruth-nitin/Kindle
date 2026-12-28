#!/bin/sh
# Show the dashboard image on the Kindle screen

IMAGE="/mnt/us/extensions/dashboard/dashboard.png"

# Give KUAL time to close, so it doesn't draw over the image
sleep 6

# Clear the screen
eips -c

# Draw the image with a full refresh, or say what's wrong
if [ -f "$IMAGE" ]; then
    eips -f -g "$IMAGE"
else
    eips 2 2 "dashboard.png not found"
fi
