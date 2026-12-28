#!/bin/sh
# Turn the Kindle into a dashboard: show the calendar and keep it up to date.
# To get the normal Kindle back, restart it. Nothing here is permanent.

FOLDER="/mnt/us/extensions/dashboard"
URL="https://nivruth-nitin.github.io/Kindle/dashboard.png"
IMAGE="$FOLDER/dashboard.png"
NEW="$FOLDER/new.png"
LOG="$FOLDER/dashboard.log"
WAIT=3600   # seconds between checks (1 hour)

# Add one line to the log: time, battery level, message
log() {
    echo "$(date '+%Y-%m-%d %H:%M') battery $(gasgauge-info -c) - $1" >> "$LOG"
}

# Download the calendar. Only replace the old one if the download worked.
download() {
    "$FOLDER/bin/curl" -sS -f --cacert "$FOLDER/bin/cacert.pem" -m 60 -o "$NEW" "$URL" 2>> "$LOG"
}

# Let KUAL close, then pause the Kindle's own interface and stop it from sleeping
sleep 6
echo "Dashboard started" > "$LOG"
/etc/init.d/framework stop
lipc-set-prop com.lab126.powerd preventScreenSaver 1
sleep 2

# Show the calendar we already have
eips -c
eips -f -g "$IMAGE"

# Repeat forever: download, and redraw only if the calendar has changed
while true; do
    if download; then
        if cmp -s "$NEW" "$IMAGE"; then
            log "no change"
        else
            mv "$NEW" "$IMAGE"
            eips -f -g "$IMAGE"
            log "new calendar shown"
        fi
    else
        log "download failed, will try again"
    fi
    sleep "$WAIT"
done
