#!/bin/sh
# Test whether this Kindle can download the dashboard image over Wi-Fi.
# Uses the modern curl in the bin folder, because the Kindle's own is too old for HTTPS.
# The results are saved in log.txt, next to this script.

FOLDER="/mnt/us/extensions/dashboard"
URL="https://nivruth-nitin.github.io/Kindle/dashboard.png"
CURL="$FOLDER/bin/curl"
CERTS="$FOLDER/bin/cacert.pem"
IMAGE="$FOLDER/test.png"
LOG="$FOLDER/log.txt"

# From here on, write all output to the log file instead of the screen
exec > "$LOG" 2>&1

# Wait for KUAL to close, then show a message on the screen
sleep 6
eips -c
eips 2 2 "Testing download, please wait..."

echo "== Kindle clock and system"
date
uname -rm
grep /mnt/us /proc/mounts

echo "== Test 1: does the modern curl start?"
"$CURL" --version
echo "exit code $?"

echo "== Test 2: download over HTTPS"
rm -f "$IMAGE"
"$CURL" -sS --cacert "$CERTS" -m 60 -o "$IMAGE" -w "status %{http_code}, %{size_download} bytes\n" "$URL"
RESULT=$?
echo "exit code $RESULT"

echo "== Done"
sync

# Show the downloaded image if it worked, or a message if it didn't
if [ "$RESULT" -eq 0 ] && [ -s "$IMAGE" ]; then
    eips -f -g "$IMAGE"
else
    eips 2 4 "Download failed, see log.txt"
fi
